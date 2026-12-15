#!/usr/bin/env python3
"""Sample selection of the nested-CV survey (protocol.md, section 5, steps 3 and 4).

Applies the triage rule to the in-scope units in the protocol's order and takes the first N
units that pass. Writes search_log.csv (one row per repository taken) and the unit list for
the reads. Standard library only. Run from nested-cv-survey/:

  python3 -I survey/select_sample.py --triage reads/triage --n 1000
"""

import argparse
import csv
import json
import os

ONLY_SPLIT = {"holdout_split", "early_stopping"}


def passes(answer):
    return answer["evidence"] == "yes" and not set(answer["kinds"]) <= ONLY_SPLIT


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--walk", default="store/walk_log.csv")
    p.add_argument("--triage", required=True, help="run folder of the triage (with answers/ and inputs.tsv)")
    p.add_argument("--n", type=int, default=1000)
    p.add_argument("--log-out", default="search_log.csv")
    p.add_argument("--units-out", default="reads/sample_units.tsv")
    p.add_argument("--store", default="store")
    a = p.parse_args()

    rows = sorted(csv.DictReader(open(a.walk, newline="")), key=lambda r: int(r["order"]))
    inputs = {}
    ipath = os.path.join(a.triage, "inputs.tsv")
    if os.path.exists(ipath):
        inputs = {r["unit"]: r["input"] for r in csv.DictReader(open(ipath), delimiter="\t")}
    taken, missing, last_order = 0, [], None
    for r in rows:
        r.update(triage_input="", triage_evidence="", triage_kinds="", triage_reason="", in_sample=False)
        if r["decision"] != "in_scope":
            continue
        if taken >= a.n:
            r["decision"] = "beyond_sample"
            continue
        path = os.path.join(a.triage, "answers", f"{r['uid']}__T__high.json")
        rec = json.load(open(path)) if os.path.exists(path) else None
        ans = rec and rec["answer"]
        if not ans:
            missing.append(r["uid"])
            r["decision"] = "triage_missing"
            continue
        r.update(triage_input=inputs.get(r["uid"], ""), triage_evidence=ans["evidence"],
                 triage_kinds=";".join(ans["kinds"]), triage_reason=ans["reason"][:300])
        if passes(ans):
            r["decision"], r["in_sample"] = "sample", True
            taken += 1
            last_order = r["order"]
        else:
            r["decision"], r["reason"] = "excluded", "E-triage"
    if missing:
        raise SystemExit(f"{len(missing)} in-scope units before the end of the sample have no triage answer "
                         f"(first: {missing[:5]}); triage them first")
    fields = list(rows[0].keys())
    with open(a.log_out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    os.makedirs(os.path.dirname(a.units_out) or ".", exist_ok=True)
    with open(a.units_out, "w") as f:
        for r in rows:
            if r["in_sample"]:
                f.write(f"{r['uid']}\t{os.path.abspath(os.path.join(a.store, 'units', r['uid']))}\t{r['sha']}\n")
    counts = {}
    for r in rows:
        k = r["reason"] or r["decision"]
        counts[k] = counts.get(k, 0) + 1
    print(f"repositories in the walk: {len(rows)}; sample: {taken} of {a.n} (last at order {last_order}); counts: {counts}")
    if taken < a.n:
        print(f"the sample is short by {a.n - taken}: walk further, triage the new units, and run this again")


if __name__ == "__main__":
    main()
