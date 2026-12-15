#!/usr/bin/env python3
"""Retrieval of the nested-CV survey (protocol.md, sections 3 to 5, step 1).

Walks the frame in the protocol's random order, in chunks of repositories. For each chunk:
arXiv primary categories of the linked papers (from the snapshot table), GitHub data of the repositories in category,
a shallow sparse fetch of the kept file types of the candidates, and the scope decision.
It stops after the chunk in which the number of in-scope units reaches --until-in-scope.

Run from nested-cv-survey/ (pandas and pyarrow are needed to read the frame):

  uv run --with pandas --with pyarrow python -I survey/retrieve.py --until-in-scope 5000

Outputs in store/ (not in git): units/<uid>/ (kept files only), walk_log.csv (one row per
repository taken), units_in_scope.tsv (uid, folder, sha: the input of the triage), and caches
that let the walk stop and start again: a chunk is written only when it is complete.
Downloaded code is never run.
"""

import argparse
import csv
import importlib.util
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

SURVEY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("read", os.path.join(SURVEY, "reader", "read.py"))
rd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rd)

SEED = 20261126
CATEGORIES = ("stat", "econ", "q-bio")
LANGUAGES = ("Python", "R", "Jupyter Notebook")
SPARSE = ["*.py", "*.ipynb", "*.R", "*.r", "*.Rmd", "*.rmd", "*.qmd"]
FIELDS = ["order", "uid", "repo", "arxiv_ids", "primary_categories", "in_category", "gh_full_name", "gh_language",
          "gh_fork", "sha", "kept_files", "packed_chars", "decision", "reason", "note"]
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")


def norm(url):
    m = re.match(r"https?://(www\.)?github\.com/([^/\s]+)/([^/\s#?]+)", str(url), re.I)
    if not m:
        return None
    name = m.group(3)
    name = name[:-4] if name.lower().endswith(".git") else name
    return f"{m.group(2)}/{name}".lower()


def frame_order(path):
    import pandas as pd
    d = pd.read_parquet(path, columns=["repo_url", "paper_arxiv_id"])
    d["repo"] = d["repo_url"].map(norm)
    d = d[d["repo"].notna()]
    ids = d.groupby("repo")["paper_arxiv_id"].apply(lambda s: sorted({x for x in s if isinstance(x, str) and x}))
    order = sorted(ids.index)
    random.Random(SEED).shuffle(order)
    return order, ids.to_dict()


# ---------- arXiv ----------

def load_categories(path, wanted):
    """Primary category of each wanted arXiv identifier, from frame/arxiv_categories.parquet."""
    import pandas as pd
    t = pd.read_parquet(path, columns=["id", "primary"])
    t = t[t["id"].isin(wanted)]
    return dict(zip(t["id"], t["primary"]))


# ---------- GitHub ----------

def github_meta(repo):
    """Repository data, or {'missing': ...}. Raises after repeated non-404 failures."""
    for attempt in range(12):
        p = subprocess.run(["gh", "api", f"repos/{repo}", "--jq",
                            "{full_name, fork, private, language, default_branch, archived, size}"],
                           capture_output=True, text=True)
        if p.returncode == 0:
            return json.loads(p.stdout)
        err = (p.stderr or p.stdout).strip()
        if "Not Found" in err or "HTTP 404" in err or "HTTP 451" in err or "Repository access blocked" in err:
            return {"missing": err[:120]}
        time.sleep(300 if "rate limit" in err.lower() else 5 * 2 ** min(attempt, 4))
    raise RuntimeError(f"GitHub API failed for {repo}: {err[:200]}")


def wait_for_github(min_left=300):
    """Before a chunk: if few GitHub calls are left in this hour, wait for the reset."""
    p = subprocess.run(["gh", "api", "rate_limit", "--jq", ".resources.core | [.remaining, .reset] | @tsv"],
                       capture_output=True, text=True)
    try:
        left, reset = map(int, p.stdout.split())
    except ValueError:
        return
    if left < min_left:
        pause = max(0, reset - time.time()) + 30
        print(f"{time.strftime('%H:%M')} {left} GitHub calls left; waiting {pause / 60:.0f} min for the reset", flush=True)
        time.sleep(pause)


# ---------- fetch ----------

def fetch(full_name, dest):
    """Sparse shallow clone of the kept file types; returns (sha, note). Removes .git after."""
    sha_file = os.path.join(dest, ".unit_sha")
    if os.path.exists(sha_file):
        return open(sha_file).read().strip(), ""
    if os.path.exists(dest):
        shutil.rmtree(dest)
    note = ""
    for attempt in range(2):
        try:
            subprocess.run(["git", "clone", "--quiet", "--depth", "1", "--filter=blob:none", "--no-checkout",
                            f"https://github.com/{full_name}.git", dest], env=ENV, check=True, timeout=600,
                           capture_output=True)
            subprocess.run(["git", "-C", dest, "sparse-checkout", "set", "--no-cone"] + SPARSE, env=ENV, check=True,
                           timeout=120, capture_output=True)
            subprocess.run(["git", "-C", dest, "checkout", "--quiet"], env=ENV, check=True, timeout=1200,
                           capture_output=True)
            sha = subprocess.run(["git", "-C", dest, "rev-parse", "HEAD"], capture_output=True, text=True,
                                 check=True).stdout.strip()
            shutil.rmtree(os.path.join(dest, ".git"))
            with open(sha_file, "w") as f:
                f.write(sha)
            return sha, ""
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            msg = getattr(e, "stderr", b"") or b""
            note = (msg.decode(errors="replace") if isinstance(msg, bytes) else str(msg)).strip()[:160] or str(e)[:160]
            if os.path.exists(dest):
                shutil.rmtree(dest)
            time.sleep(5)
    return None, note


# ---------- walk ----------

def process_chunk(chunk, ids, cat_cache, gh_cache, seen, store, workers):
    rows = []
    for order, repo in chunk:
        arx = ids.get(repo, [])
        cats = [cat_cache.get(a) for a in arx]
        incat = any(c and c.split(".")[0] in CATEGORIES for c in cats)
        rows.append({"order": order, "uid": f"s{order:06d}", "repo": repo, "arxiv_ids": ";".join(arx),
                     "primary_categories": ";".join(c or "?" for c in cats), "in_category": incat,
                     "gh_full_name": "", "gh_language": "", "gh_fork": "", "sha": "", "kept_files": "",
                     "packed_chars": "", "decision": "excluded", "reason": "" if incat else "E-category",
                     "note": "" if arx else "no arXiv identifier"})
        if arx and any(c is None for c in cats):
            rows[-1]["note"] = "arXiv identifier not in the snapshot: " + ";".join(x for x, c in zip(arx, cats) if c is None)
    cand = [r for r in rows if r["in_category"]]
    with ThreadPoolExecutor(workers) as ex:
        for r, meta in zip(cand, ex.map(lambda r: gh_cache.get(r["repo"]) or github_meta(r["repo"]), cand)):
            gh_cache[r["repo"]] = meta
    fetch_rows = []
    for r in cand:
        meta = gh_cache[r["repo"]]
        if "missing" in meta or meta.get("private"):
            r["reason"] = "E-missing"
            continue
        full = meta["full_name"].lower()
        r.update(gh_full_name=meta["full_name"], gh_language=meta.get("language") or "", gh_fork=meta.get("fork"))
        if full in seen:
            r["reason"], r["note"] = "E-duplicate", f"same repository as {seen[full]}"
        elif meta.get("fork"):
            r["reason"] = "E-fork"
        elif meta.get("language") not in LANGUAGES:
            r["reason"] = "E-lang"
        else:
            fetch_rows.append(r)
        seen.setdefault(full, r["uid"])

    def do_fetch(r):
        dest = os.path.join(store, "units", r["uid"])
        sha, note = fetch(r["gh_full_name"], dest)
        if sha is None:
            return r, None, note, 0, 0
        files = rd.kept_files(dest)
        if not files:
            shutil.rmtree(dest)
            return r, sha, "", 0, 0
        packed, _ = rd.pack(dest)
        return r, sha, "", len(files), len(packed)

    with ThreadPoolExecutor(workers) as ex:
        for r, sha, note, nfiles, nchars in ex.map(do_fetch, fetch_rows):
            if sha is None:
                r["reason"], r["note"] = "E-fetch", note
            elif nfiles == 0:
                r["sha"], r["reason"] = sha, "E-nofiles"
            else:
                r.update(sha=sha, kept_files=nfiles, packed_chars=nchars, decision="in_scope")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--frame", default=os.path.join(SURVEY, "frame", "pwc_links.parquet"))
    p.add_argument("--store", default=os.path.join(SURVEY, "store"))
    p.add_argument("--categories", default=os.path.join(SURVEY, "frame", "arxiv_categories.parquet"))
    p.add_argument("--until-in-scope", type=int, required=True)
    p.add_argument("--chunk", type=int, default=1000)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--max-chunks", type=int, default=10**9, help="stop after this many new chunks (for tests)")
    a = p.parse_args()
    sys.stdout.reconfigure(line_buffering=True)
    os.makedirs(os.path.join(a.store, "units"), exist_ok=True)
    log_path = os.path.join(a.store, "walk_log.csv")
    units_path = os.path.join(a.store, "units_in_scope.tsv")
    gh_path = os.path.join(a.store, "github_meta.json")
    gh_cache = json.load(open(gh_path)) if os.path.exists(gh_path) else {}

    order, ids = frame_order(a.frame)
    cat_cache = load_categories(a.categories, {x for v in ids.values() for x in v})
    done, seen, in_scope = 0, {}, 0
    if os.path.exists(log_path):
        for r in csv.DictReader(open(log_path, newline="")):
            done = max(done, int(r["order"]) + 1)
            if r["gh_full_name"] and r["reason"] != "E-duplicate":
                seen.setdefault(r["gh_full_name"].lower(), r["uid"])
            in_scope += r["decision"] == "in_scope"
    else:
        with open(log_path, "w", newline="") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()
    print(f"{len(order)} repositories in the order; resuming at {done} with {in_scope} in scope")

    new = 0
    while in_scope < a.until_in_scope and done < len(order) and new < a.max_chunks:
        wait_for_github()
        t0 = time.time()
        chunk = list(enumerate(order))[done:done + a.chunk]
        rows = process_chunk(chunk, ids, cat_cache, gh_cache, seen, a.store, a.workers)
        with open(gh_path, "w") as f:
            json.dump(gh_cache, f)
        with open(log_path, "a", newline="") as f:  # the chunk is complete: write it
            csv.DictWriter(f, fieldnames=FIELDS).writerows(rows)
        with open(units_path, "a") as f:
            for r in rows:
                if r["decision"] == "in_scope":
                    f.write(f"{r['uid']}\t{os.path.join(a.store, 'units', r['uid'])}\t{r['sha']}\n")
        k = sum(r["decision"] == "in_scope" for r in rows)
        in_scope += k
        done += len(chunk)
        new += 1
        reasons = {}
        for r in rows:
            reasons[r["reason"] or "in_scope"] = reasons.get(r["reason"] or "in_scope", 0) + 1
        print(f"{time.strftime('%H:%M')} walked {done}, in scope {in_scope} (+{k}); chunk {time.time() - t0:.0f}s; {reasons}")
    print(f"stopped: walked {done}, in scope {in_scope}")


if __name__ == "__main__":
    main()
