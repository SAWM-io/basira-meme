#!/usr/bin/env python3
"""Recompute the per-task table from the judge files (no model call).
Usage: python3 aggregate.py <dir with the judge *.json files>     (untar answers/answers-and-verdicts.tar.gz first)
Per task: pass rate over the post-change questions. Deletion/Cascade/Absence count only 'real' passes (MEME's trivial-pass filter).
Overall = unweighted mean of the six task accuracies. MEME's repository has no aggregation script: this is our reconstruction."""
import collections, glob, json, sys
d = sys.argv[1]
tot, ok, kbf, nk, triv = (collections.Counter() for _ in range(5)); rc, rct = collections.Counter(), collections.Counter()
for f in glob.glob(f"{d}/*.json"):
    for a in json.load(open(f))["after_answers"]:
        t = a["task_type"]; tot[t] += 1
        if t in ("Cas", "Abs", "Del"):
            pt = a.get("pass_type"); ok[t] += pt == "real"; kbf[t] += pt == "knew_but_failed"; nk[t] += pt == "never_knew"; triv[t] += pt == "trivial"
        elif a.get("u_pass"): ok[t] += 1
        if not a.get("u_pass"):
            vals = []
            for v in (a.get("entity_values") or {}).values(): vals += v if isinstance(v, list) else [v]
            rct[t] += 1; ctx = (a.get("retrieved_context") or "").lower(); rc[t] += bool(vals) and all(str(v).lower() in ctx for v in vals)
names = {"ER": "Exact Recall", "Agg": "Aggregation", "Tr": "Tracking", "Del": "Deletion", "Cas": "Cascade", "Abs": "Absence"}
res = {}
for t in names: res[t] = {"name": names[t], "pass": int(ok[t]), "total": tot[t], "accuracy": round(ok[t] / tot[t], 3), "knew_but_failed": int(kbf[t]), "never_knew": int(nk[t]),
                          "trivial": int(triv[t]), "failures": int(rct[t]), "failures_with_all_gold_values_in_recalled_context": int(rc[t])}
res["overall"] = round(sum(v["accuracy"] for v in res.values()) / 6, 3)
print(json.dumps(res, indent=1)); open("results.json", "w").write(json.dumps(res, indent=1))
