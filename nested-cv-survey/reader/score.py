#!/usr/bin/env python3
"""Score reader answers on the gold set (gold/README.md, "How to score a reader").

  python3 -I reader/score.py --out gold/reads/dev1 [--key gold/key.csv]

Writes <out>/score.md (summary for each effort level) and <out>/score_items.csv
(one row per item, effort and read). Standard library only.
"""

import argparse
import csv
import glob
import itertools
import json
import os
from collections import defaultdict

QS = ["q1", "q2", "q3", "q4"]
ANS = {"q1": "q1_cv", "q2": "q2_nested", "q2a": "q2a_outer", "q2b": "q2b_inner", "q3": "q3_aligned", "q4": "q4_reuse"}
REUSE = ("explicit", "implicit")


def split(v):
    return [x for x in v.split(";") if x]


def read_class(x):
    """Summary class of rubric.md; '?' where an 'unclear' (or an inconsistent 'na') decides the class."""
    if x["q1"] != "yes":
        return "A" if x["q1"] == "no" else "?"
    if x["q2"] == "no":
        return "B"
    if x["q2"] == "yes_default_holdout_only":
        return "C"
    if x["q2"] != "yes":
        return "?"
    if x["q4"] in REUSE:
        return "F"
    if x["q4"] == "unclear":
        return "?"
    if x["q3"] in ("yes", "partial"):
        return "E"
    return "?" if x["q3"] == "unclear" else "D"


def accepted(row, q):
    return {row[q]} | set(split(row[q + "_alt"]))


def accepted_classes(row):
    out = set()
    for combo in itertools.product(*(sorted(accepted(row, q)) for q in QS)):
        c = read_class(dict(zip(QS, combo)))
        if c != "?":
            out.add(c)
    return out


def purposes_ok(row, q, given):
    need, allowed = set(split(row[q])), set(split(row[q])) | set(split(row[q + "_alt"]))
    return need <= set(given) <= allowed


def flagged(ans):
    """Would this read send the unit to the lead check (protocol section 6, step 5)?"""
    return ans["q3_aligned"] in ("yes", "partial") or ans["q4_reuse"] in REUSE


def pct(k, n):
    return f"{k}/{n} ({100 * k / n:.0f}%)" if n else "-"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--key", default="gold/key.csv")
    a = p.parse_args()
    key = {r["blind_id"]: r for r in csv.DictReader(open(a.key, newline=""))}
    answers = defaultdict(dict)  # (unit, effort) -> read -> record
    for path in glob.glob(os.path.join(a.out, "answers", "*.json")):
        rec = json.load(open(path))
        answers[(rec["unit"], rec["effort"])][rec["read"]] = rec
    efforts = sorted({e for _, e in answers}, key=["low", "medium", "high", "xhigh", "max"].index)
    units = sorted({u for u, _ in answers})
    missing_key = [u for u in units if u not in key]
    if missing_key:
        raise SystemExit(f"answers for units not in the key: {missing_key[:5]}")

    rows, lines = [], [f"# Reader scores: `{a.out}`", ""]
    lines += ["Per-read scores pool reads A and B. Q2a and Q2b are scored only where the key's Q2 is nested. "
              "A read's class is `?` when an `unclear` answer decides it (adjudication). "
              "\"Flagged\" means the read says Q3 `yes` or `partial`, or Q4 `explicit` or `implicit`, "
              "so the unit reaches the lead check; an item is flagged if either read flags it. "
              "Class E items should be flagged too (the lead checks every aligned unit); `flag_rate_ABCD` is the false-alarm rate. "
              "`main` is the `replace_cv_host` and `real` arms together (the main recall set of the protocol).", ""]
    for effort in efforts:
        per_read = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # arm -> metric -> [ok, n]
        per_item = defaultdict(lambda: defaultdict(lambda: [0, 0]))
        cost = out_tok = 0.0
        errors, problems = [], []
        for u in units:
            k, recs = key[u], answers.get((u, effort), {})
            arm = k["arm"]
            groups = (arm, "all") + (("main",) if arm in ("replace_cv_host", "real") else ())
            acc_cls = accepted_classes(k)
            classes, flags, unclear = {}, [], False
            for read in ("A", "B"):
                rec = recs.get(read)
                if rec is None or rec["answer"] is None:
                    problems.append(f"{u} read {read}: " + ("missing" if rec is None else f"no answer ({rec['stop_reason']})"))
                    classes[read] = "!"
                    continue
                usage = rec["usage"] or {}
                n_in = sum(usage.get(f) or 0 for f in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                long = n_in > 100_000
                cost += n_in * (0.25 if long else 0.05) / 1e6 + (usage.get("output_tokens") or 0) * (1.25 if long else 0.25) / 1e6
                out_tok += usage.get("output_tokens") or 0
                ans = rec["answer"]
                x = {q: ans[ANS[q]] for q in QS}
                c = read_class(x)
                classes[read] = c
                flags.append(flagged(ans))
                unclear |= "unclear" in x.values()
                res = {q: x[q] in accepted(k, q) for q in QS}
                nested_key = k["q2"] in ("yes", "yes_default_holdout_only")
                if nested_key:
                    res["q2a"] = purposes_ok(k, "q2a", ans["q2a_outer"])
                    res["q2b"] = purposes_ok(k, "q2b", ans["q2b_inner"])
                res["class"] = c in acc_cls
                for m, ok in res.items():
                    for grp in groups:
                        per_read[grp][m][0] += ok
                        per_read[grp][m][1] += 1
                rows.append({"effort": effort, "blind_id": u, "arm": arm, "item_code": k["item_code"], "read": read,
                             "key_class": k["class"], "read_class": c, "class_ok": res["class"],
                             **{f"{q}_read": x[q] for q in QS}, **{f"{q}_ok": res[q] for q in QS},
                             "q2a_read": ";".join(ans["q2a_outer"]), "q2b_read": ";".join(ans["q2b_inner"]),
                             "flagged": flagged(ans), "output_tokens": usage.get("output_tokens"),
                             "notes": ans["notes"]})
                if not res["class"]:
                    errors.append(f"| {u} | {arm} | {k['item_code']} | {k['class']} | {read} | {c} | "
                                  f"{x['q1']}, {x['q2']}, {x['q3']}, {x['q4']} | {ans['notes'][:160].replace('|', '/')} |")
            adjud = unclear or len(set(classes.values())) > 1
            for grp in groups:
                item = per_item[grp]
                m = {"F": "flag_recall_F", "E": "flag_recall_E"}.get(k["class"], "flag_rate_ABCD")
                item[m][0] += any(flags)
                item[m][1] += 1
                item["adjudication"][0] += adjud
                item["adjudication"][1] += 1
                item["both_reads_class_ok"][0] += all(c in acc_cls for c in classes.values())
                item["both_reads_class_ok"][1] += 1
        arms = ["replace_cv_host", "real", "main", "nocv_host", "all"]
        lines += [f"## Effort `{effort}`", "",
                  f"Cost ${cost:.3f} (batch prices); {out_tok / 1e3:.0f}K output tokens (thinking included).", "",
                  "| Per read | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
        for m in ["class", "q1", "q2", "q2a", "q2b", "q3", "q4"]:
            lines.append(f"| {m} | " + " | ".join(pct(*per_read[g][m]) for g in arms) + " |")
        lines += ["", "| Per item | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
        for m in ["flag_recall_F", "flag_recall_E", "flag_rate_ABCD", "adjudication", "both_reads_class_ok"]:
            lines.append(f"| {m} | " + " | ".join(pct(*per_item[g][m]) for g in arms) + " |")
        if errors:
            lines += ["", "Reads with a wrong class:", "",
                      "| Item | Arm | Code | Key | Read | Read class | Q1, Q2, Q3, Q4 | Notes (start) |",
                      "|---|---|---|---|---|---|---|---|"] + sorted(errors)
        splits = {key[u]["split"] for u in units}
        not_read = sorted(u for u in key if key[u]["split"] in splits and (u, effort) not in answers)
        if not_read:
            lines += ["", "Not read (no answer file; for example units for the agent read): " + ", ".join(
                f"{u} ({key[u]['item_code']}, class {key[u]['class']})" for u in not_read)]
        if problems:
            lines += ["", "Problems: " + "; ".join(problems)]
        lines.append("")
    with open(os.path.join(a.out, "score.md"), "w") as f:
        f.write("\n".join(lines))
    if rows:
        with open(os.path.join(a.out, "score_items.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
