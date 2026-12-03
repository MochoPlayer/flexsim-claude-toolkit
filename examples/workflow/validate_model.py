"""Check the built model against a hand calculation from the statement numbers.

Run : python -I -X utf8 validate_model.py [--model out/model.fsm] [--hours 200] [--seeds 1-3]
Out : out/validation.csv (one row per check: measured, expected, tolerance, OK/FAIL). Exit 1 when a check fails.

Two kinds of runs, on copies of the model (nothing is saved):
  base   : the model as built, --seeds replications in parallel (mean over the seeds).
  forced : a test with a known answer. Arrivals every 1 s, so the machine never waits:
           the line must give exactly 3600 / CYCLE_TIME items per hour and the machine is busy about 100 %.
The expected values come from the same ASSUMPTIONS list that build_model.py writes into the model, so a changed
assumption changes the model and the check together.

Hand calculation (one machine, exponential arrivals, fixed processing time = M/D/1 queue):
  utilisation rho = CYCLE_TIME / ARRIVAL_MEAN; throughput = 3600 / ARRIVAL_MEAN per hour;
  mean wait in the queue Wq = rho * CYCLE_TIME / (2 * (1 - rho)).
"""
import csv
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_model import ASSUMPTIONS, ROW, fs  # noqa: E402

A = {name: v for name, v, *_ in ASSUMPTIONS}


def kpis(text):
    out = {}
    for line in (text or "").splitlines():
        p = line.split("\t")
        if p[0] == "KPI" and len(p) == 3:
            out[p[1]] = float(p[2])
    return out


def runs(model, hours, seeds, prelude, tag):
    """One FlexSim per seed, in parallel. Returns {kpi: mean over the seeds}."""
    work = fs.WORK.rsplit("/", 1)[0] + "/validate_" + tag
    os.makedirs(work, exist_ok=True)
    script = work + "/measure.fs"
    open(script, "w", encoding="utf-8").write(prelude + open(os.path.join(HERE, "measure.fs"), encoding="utf-8").read())
    res = fs.run_jobs(model, script, [{"SEED": s, "HOURS": hours} for s in seeds], min(len(seeds), fs.DEFAULT_JOBS),
                      timeout=600, work=work)
    got = [kpis(r) for r in res]
    if not all(got):
        sys.exit(f"{tag}: a run gave no KPI lines (see the [fs.py] messages above)")
    return {k: statistics.fmean(g[k] for g in got) for k in got[0]}


def main(argv):
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    model = os.path.abspath(arg("--model", os.path.join(HERE, "out", "model.fsm")))
    hours = float(arg("--hours", 200))
    seeds = fs.seed_list(arg("--seeds", "1-3"))
    if not os.path.exists(model):
        sys.exit(f"no model {model}: run build_model.py first")
    rows = []

    def check(name, measured, expected, tol, unit):
        ok = abs(measured - expected) <= tol
        rows.append([name, round(measured, 3), round(expected, 3), tol, unit, "OK" if ok else "FAIL"])
        print(f"{'OK  ' if ok else 'FAIL'} {name}: {measured:.3f} (expected {expected:.3f} +- {tol:g}) {unit}", flush=True)

    rho = A["CYCLE_TIME"] / A["ARRIVAL_MEAN"]
    wq = rho * A["CYCLE_TIME"] / (2 * (1 - rho))
    rate = 3600 / A["ARRIVAL_MEAN"]

    b = runs(model, hours, seeds, "", "base")
    check("measured hours = run - warm-up", b["measured_h"], hours - A["WARMUP_H"], 0.01, "h")
    check("the model reads QUEUE_CAPACITY from the table", b["queue_capacity"], A["QUEUE_CAPACITY"], 0, "items")
    check("arrivals = 3600 / ARRIVAL_MEAN", b["arrivals_h"], rate, 0.03 * rate, "items/h")
    check("throughput = arrivals (the line keeps up)", b["throughput_h"], b["arrivals_h"], 0.01 * rate, "items/h")
    check("machine busy = CYCLE_TIME / ARRIVAL_MEAN", b["processor_busy_pct"], 100 * rho, 2.5, "%")
    check("queue wait = M/D/1 formula", b["queue_wait_s"], wq, 0.2 * wq, "s")
    check("the queue never fills", b["queue_content_max"], min(b["queue_content_max"], A["QUEUE_CAPACITY"] - 1), 0, "items")

    forced = f'Table("Assumptions")[{ROW["ARRIVAL_MEAN"]}][1] = 1;\n'
    f = runs(model, min(hours, 50), seeds[:1], forced, "forced")
    cap = 3600 / A["CYCLE_TIME"]
    check("forced test: throughput = 3600 / CYCLE_TIME", f["throughput_h"], cap, 0.01 * cap, "items/h")
    check("forced test: machine busy about 100 %", f["processor_busy_pct"], 100, 1, "%")

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "validation.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["check", "measured", "expected", "tolerance", "unit", "result"])
        w.writerows(rows)
    bad = sum(r[-1] != "OK" for r in rows)
    print(f"\n{len(rows) - bad}/{len(rows)} checks OK -> out/validation.csv")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
