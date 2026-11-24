"""Build the blinded gold items from the staged hosts, the real items and the synthetic routines.

Run with:  python -I build_gold.py
Inputs (all under gold/):
  spec_synthetic.csv
  src/<code>/plant/, src/<code>/meta.json                       arm "nocv_host"
  src/<code>/replace/files/, src/<code>/replace/meta_replace.json  arm "replace_cv_host"
  _staging/hosts_manifest.csv, _staging/hosts/<host_id>/          hosts with no CV
  _staging/cvhosts_manifest_{py,r}.csv, _staging/cvhosts/<id>/    hosts with CV
  _staging/real_manifest.csv, _staging/real_manifest_extra.csv,
  _staging/real/<real_id>/                                        real items
  labels_real_settled.csv, labels_raw/V*/ (blind checks), _staging/verify_map.csv
Outputs:
  items/<blind_id>/   one folder per item (what the reader sees)
  key.csv             answer key, with accepted alternative answers (*_alt)
  packing_check.csv   loose-filter result and packed size per item
The script copies files only. It never runs code from the items.
"""
import csv
import json
import os
import random
import re
import shutil
import sys

G = os.path.dirname(os.path.abspath(__file__))
SEED_HOSTS, SEED_IDS, SEED_SPLIT = 20261127, 20261128, 20261129
LOOSE = re.compile(r"fold|cv|cross|resampl|split", re.IGNORECASE)
KEEP_EXT = {".py", ".ipynb", ".R", ".r", ".Rmd", ".rmd", ".qmd"}
Q5_FROM_VARIANT = {"states_reuse": "states_reuse", "cost_only": "cost_only",
                   "two_folds_no": "no", "nothing_no": "no"}
Q5_REAL = {"RP1": ("no", "papers/RP1_bates_arxiv2104.00673.txt"),
           "RP2": ("no_paper", ""),
           "RP3": ("states_reuse", "papers/RP3_hines_arxiv2204.06030v4.txt"),
           "RP4": ("no_paper", "")}
# dev quota in item codes; both arms of a code go to the same split
DEV_CODES = {"reuse": 4, "aligned": 1, "partial": 1, "unaligned": 1, "hardneg": 2, "default_holdout": 1}
DEV_REAL = 7
FIELDS = ["blind_id", "split", "arm", "origin", "item_code", "category", "language", "host_id", "host_url",
          "host_sha", "source_url", "source_sha", "plant_files", "class", "q1", "q1_alt", "q2", "q2_alt",
          "q2a", "q2a_alt", "q2b", "q2b_alt", "q3", "q3_alt", "q4", "q4_alt",
          "q5", "paper_file", "evidence", "label_source", "notes"]


def summary_class(x):
    """Summary class A to F of rubric.md from the answers to Q1 to Q4."""
    if x["q1"] == "no":
        return "A"
    if x["q2"] == "no":
        return "B"
    if x["q2"] == "yes_default_holdout_only":
        return "C"
    if x["q4"] in ("explicit", "implicit"):
        return "F"
    if x["q3"] in ("yes", "partial"):
        return "E"
    return "D"


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def pack(folder):
    """Pack an item as the reader will see it (protocol section 4)."""
    parts = []
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for name in sorted(files):
            if os.path.splitext(name)[1] not in KEEP_EXT:
                continue
            path = os.path.join(root, name)
            parts.append(f"=== {os.path.relpath(path, folder)} ===")
            text = open(path, encoding="utf-8", errors="replace").read()
            if name.endswith(".ipynb"):
                try:
                    cells = [c for c in json.loads(text).get("cells", []) if c.get("cell_type") == "code"]
                    for k, cell in enumerate(cells, 1):
                        src = cell.get("source", "")
                        parts.append(f"# cell {k}\n" + ("".join(src) if isinstance(src, list) else src))
                    continue
                except Exception:
                    pass
            parts.append(text)
    return "\n".join(parts)


def labels_row(labels):
    def join(v):
        return ";".join(v) if isinstance(v, list) else (v or "")
    return {"q1": labels["q1"], "q2": labels["q2"], "q2a": join(labels.get("q2a")),
            "q2b": join(labels.get("q2b")), "q3": labels["q3"], "q4": labels["q4"]}


def copy_tree_into(src_root, dest, redirect_collisions):
    """Copy every file of src_root into dest. Returns {original rel path: new rel path} for moved files."""
    moved = {}
    for root, _, files in os.walk(src_root):
        for name in files:
            rel = os.path.relpath(os.path.join(root, name), src_root)
            target = rel
            if redirect_collisions and os.path.exists(os.path.join(dest, rel)):
                target = os.path.join("extra", rel)
                moved[rel] = target
            os.makedirs(os.path.dirname(os.path.join(dest, target)) or dest, exist_ok=True)
            shutil.copy2(os.path.join(src_root, rel), os.path.join(dest, target))
    return moved


def main():
    spec = read_csv(os.path.join(G, "spec_synthetic.csv"))
    hosts = [h for h in read_csv(os.path.join(G, "_staging/hosts_manifest.csv")) if h["role"] == "host"]
    cvhosts = {}
    for lang in ("py", "r"):
        path = os.path.join(G, f"_staging/cvhosts_manifest_{lang}.csv")
        if os.path.exists(path):
            cvhosts.update({h["host_id"]: h for h in read_csv(path)})
    reals = read_csv(os.path.join(G, "_staging/real_manifest.csv"))
    extra = os.path.join(G, "_staging/real_manifest_extra.csv")
    if os.path.exists(extra):
        reals += read_csv(extra)
    items_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(G, "items")  # a test folder may be given
    os.makedirs(items_dir, exist_ok=True)
    if os.listdir(items_dir):
        sys.exit("items/ is not empty; remove its contents first")

    rng_h = random.Random(SEED_HOSTS)
    pools = {"py": sorted((h for h in hosts if h["language"] == "Python"), key=lambda h: h["host_id"]),
             "r": sorted((h for h in hosts if h["language"] == "R"), key=lambda h: h["host_id"])}
    for pool in pools.values():
        rng_h.shuffle(pool)

    rng_id = random.Random(SEED_IDS)
    used = set()

    def new_id():
        while True:
            b = "u%08x" % rng_id.getrandbits(32)
            if b not in used:
                used.add(b)
                return b

    rows = []
    for s in spec:
        code = s["item_code"]
        meta = json.load(open(os.path.join(G, "src", code, "meta.json")))
        if meta.get("harness", {}).get("passed") is not True:
            sys.exit(f"{code}: harness did not pass")
        q5 = (Q5_FROM_VARIANT.get(s["q5_variant"], "no_paper")
              if meta["labels"]["q4"] in ("explicit", "implicit") else "")
        paper = f"papers/{code}_methods.txt" if s["q5_variant"] else ""
        common = {"origin": "synthetic", "item_code": code, "category": s["category"],
                  "language": s["language"], "source_url": "", "source_sha": "",
                  "q5": q5, "paper_file": paper, "label_source": "spec+harness"}

        # arm 1: the routine is added to a repository with no CV
        host = pools[s["language"]].pop(0)
        bid = new_id()
        dest = os.path.join(items_dir, bid)
        shutil.copytree(os.path.join(G, "_staging/hosts", host["host_id"]), dest)
        moved = copy_tree_into(os.path.join(G, "src", code, "plant"), dest, redirect_collisions=True)
        evidence = {q: [next((moved[k] + r[len(k):] for k in moved if r.startswith(k + ":")), r) for r in refs]
                    for q, refs in meta.get("evidence", {}).items()}
        rows.append({**common, "blind_id": bid, "arm": "nocv_host", "host_id": host["host_id"],
                     "host_url": host["url"], "host_sha": host["sha"],
                     "plant_files": ";".join(moved.get(p, p) for p in meta["plant_files"]),
                     **labels_row(meta["labels"]), "evidence": json.dumps(evidence),
                     "notes": meta.get("notes", "")})

        # arm 2: the routine replaces the CV routine of a repository that does CV
        rpath = os.path.join(G, "src", code, "replace", "meta_replace.json")
        if not os.path.exists(rpath):
            print(f"{code}: no replacement version")
            continue
        rmeta = json.load(open(rpath))
        if rmeta.get("harness", {}).get("passed") is not True:
            sys.exit(f"{code}: replacement harness did not pass")
        ch = cvhosts[rmeta["host_id"]]
        bid = new_id()
        dest = os.path.join(items_dir, bid)
        shutil.copytree(os.path.join(G, "_staging/cvhosts", ch["host_id"]), dest)
        copy_tree_into(os.path.join(G, "src", code, "replace", "files"), dest, redirect_collisions=False)
        rows.append({**common, "blind_id": bid, "arm": "replace_cv_host", "host_id": ch["host_id"],
                     "host_url": ch["url"], "host_sha": ch["sha"],
                     "plant_files": ";".join(rmeta.get("modified_files", []) + rmeta.get("added_files", [])),
                     **labels_row(rmeta["labels"]), "evidence": json.dumps(rmeta.get("evidence", {})),
                     "notes": rmeta.get("notes", "")})

    for r in reals:
        rid = r["real_id"]
        bid = new_id()
        shutil.copytree(os.path.join(G, "_staging/real", rid), os.path.join(items_dir, bid))
        q5, paper = Q5_REAL.get(rid, ("", ""))
        rows.append({"blind_id": bid, "arm": "real", "origin": "real", "item_code": rid, "category": "real",
                     "language": "", "host_id": "", "host_url": "", "host_sha": "",
                     "source_url": r["url"], "source_sha": r["sha"], "plant_files": "",
                     "q1": "", "q2": "", "q2a": "", "q2b": "", "q3": "", "q4": "",
                     "q5": q5, "paper_file": paper, "evidence": "", "label_source": "pending",
                     "notes": r.get("notes", "")})

    # dev/test split (protocol section 8): by item code, so both arms share a split
    rng_s = random.Random(SEED_SPLIT)
    dev_codes = set()
    for cat, n in DEV_CODES.items():
        dev_codes.update(rng_s.sample(sorted(s["item_code"] for s in spec if s["category"] == cat), n))
    real_pool = sorted(r["real_id"] for r in reals if not r["real_id"].startswith("RP"))
    dev_codes.update(rng_s.sample(real_pool, DEV_REAL))
    for x in rows:
        x["split"] = "dev" if x["item_code"] in dev_codes else "test"

    # settled labels of the real items (two labellers, lead decisions in labels_real_settled.csv)
    settled = {r["real_id"]: r for r in read_csv(os.path.join(G, "labels_real_settled.csv"))}
    # blind checks of the replacement items: their extra purposes become accepted alternatives
    vmap = {}
    vpath = os.path.join(G, "_staging/verify_map.csv")
    if os.path.exists(vpath):
        vmap = {r["item_code"]: r["verify_id"] for r in read_csv(vpath)}
    vlabels = {}
    for lab in sorted(os.listdir(os.path.join(G, "labels_raw"))):
        if lab.startswith("V"):
            for f in os.listdir(os.path.join(G, "labels_raw", lab)):
                vlabels[f[:-5]] = json.load(open(os.path.join(G, "labels_raw", lab, f)))
    for x in rows:
        for q in ("q1", "q2", "q2a", "q2b", "q3", "q4"):
            x.setdefault(q + "_alt", "")
        if x["origin"] == "real":
            s = settled.get(x["item_code"])
            if s is None:
                sys.exit(f"{x['item_code']}: no settled labels")
            for q in ("q1", "q2", "q2a", "q2b", "q3", "q4"):
                x[q], x[q + "_alt"] = s[q], s[q + "_alt"]
            x["label_source"] = s["decided_by"]
            x["notes"] = "; ".join(t for t in (x["notes"], s["note"]) if t)
        elif x["arm"] == "replace_cv_host" and vmap.get(x["item_code"]) in vlabels:
            v = vlabels[vmap[x["item_code"]]]
            for q, k in (("q2a", "q2a_outer"), ("q2b", "q2b_inner")):
                extra = sorted(set(v.get(k) or []) - set(x[q].split(";")) - {""})
                x[q + "_alt"] = ";".join(extra)
            same = all(x[q] == v.get(k) for q, k in (("q1", "q1_cv"), ("q2", "q2_nested"),
                                                     ("q3", "q3_aligned"), ("q4", "q4_reuse")))
            x["label_source"] += "; blind check " + ("agrees" if same else "DISAGREES")
        if x["q2"] == "yes_default_holdout_only":  # Q3 and Q4 may be read as not applicable here
            for q in ("q3", "q4"):
                x[q + "_alt"] = ";".join(t for t in (x[q + "_alt"], "na") if t)
        x["class"] = summary_class(x)

    check = []
    for x in rows:
        text = pack(os.path.join(items_dir, x["blind_id"]))
        check.append({"blind_id": x["blind_id"], "arm": x["arm"], "item_code": x["item_code"],
                      "passes_loose_filter": bool(LOOSE.search(text)),
                      "packed_chars": len(text), "approx_tokens": len(text) // 4})

    with open(os.path.join(G, "key.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(sorted(rows, key=lambda x: (x["split"], x["blind_id"])))
    with open(os.path.join(G, "packing_check.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(check[0]))
        w.writeheader()
        w.writerows(check)
    n_dev = sum(x["split"] == "dev" for x in rows)
    print(f"{len(rows)} items; {n_dev} dev; {len(rows) - n_dev} test")


if __name__ == "__main__":
    main()
