"""Write the results README of an experiment: one table per KPI, mean and 95 % confidence interval per scenario.

Run : python -I -X utf8 summary.py [<experiment dir>] [--out <README.md>]
In  : <experiment dir>/summary.csv and scenarios.json (from experiment.py; default <work>/../workflow_exp)
Out : <experiment dir>/README.md (default). Put it next to the results in 02-results/ of your project.

Each table says how many seeds, and marks a scenario whose interval does not overlap the base interval with "*":
that difference is not luck. Copy the numbers into the slides from this file, not from memory.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_model import ASSUMPTIONS, fs  # noqa: E402

KPIS = [("throughput_h", "Throughput (items/h)"), ("queue_wait_s", "Mean wait in Queue1 (s)"),
        ("processor_busy_pct", "Processor1 busy (%)"), ("queue_content_avg", "Mean items in Queue1")]
ROWNAME = {f"table:Assumptions[{i}][1]": n for i, (n, *_r) in enumerate(ASSUMPTIONS, 1)}


def main(argv):
    pos = [a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and argv[i - 1] != "--out"]
    d = pos[0] if pos else fs.WORK.rsplit("/", 1)[0] + "/workflow_exp"
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(d, "README.md")
    summ = {}
    for r in csv.DictReader(open(os.path.join(d, "summary.csv"), encoding="utf-8")):
        summ[(r["scenario"], r["metric"])] = (float(r["mean"]), float(r["ci95_half"]), int(r["n"]))
    spec = json.load(open(os.path.join(d, "scenarios.json"), encoding="utf-8"))
    scen = list(spec["scenarios"])
    lines = ["# Experiment results", "",
             f"{len(scen)} scenarios, seeds {spec['seeds']}, {spec['hours']:g} h per run (KPIs after the warm-up).",
             "Mean ± half-width of the 95 % confidence interval. `*` = the interval does not overlap the base one.", "",
             "| scenario | changes |", "|---|---|"]
    for s in scen:
        ch = ", ".join(f"{ROWNAME.get(k, k)} = {v:g}" for k, v in spec["scenarios"][s].items()) or "none (the model as built)"
        lines.append(f"| {s} | {ch} |")
    for kpi, title in KPIS:
        lines += ["", f"## {title}", "", "| scenario | mean | 95 % CI | n |", "|---|---:|---:|---:|"]
        base = summ.get(("base", kpi))
        for s in scen:
            if (s, kpi) not in summ:
                continue
            m, h, n = summ[(s, kpi)]
            star = " *" if base and s != "base" and (m - h > base[0] + base[1] or m + h < base[0] - base[1]) else ""
            lines.append(f"| {s} | {m:.2f}{star} | ± {h:.2f} | {n} |")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\n-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
