"""Run what-if scenarios x seeds on the built model, with flexsim-experiment and measure.fs.

Run : python -I -X utf8 experiment.py [--model out/model.fsm] [--out <dir>] [--hours 24] [--seeds 1-5] [--jobs 6]
Out : <dir> (default <work>/../workflow_exp, an ASCII folder): scenarios.json, raw/, runs.csv, summary.csv, results.xlsx.
      Runs that already have a file in raw/ are skipped, so a stopped experiment goes on where it stopped.

A scenario is a list of changes to rows of the "Assumptions" table, by name. The names come from build_model.py,
so the scenarios cannot point at a row that does not exist. Two kinds:
  improvements  what the owner could change (a faster machine, more orders)
  sensitivity   an assumption that is still open on the assumptions page: run it with other values to see if the
                answer matters. If the result does not change, the open question is not urgent.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_model import ASSUMPTIONS, ROW, SKILL, fs  # noqa: E402

EXP = os.path.join(SKILL, "..", "flexsim-experiment", "experiment.py")

SCENARIOS = {
    # improvements
    "base": {},
    "faster_machine": {"CYCLE_TIME": 20},
    "more_orders": {"ARRIVAL_MEAN": 26},
    "more_orders_faster": {"ARRIVAL_MEAN": 26, "CYCLE_TIME": 20},
    # sensitivity: question Q1 (buffer size) is still open
    "small_buffer": {"QUEUE_CAPACITY": 5},
}


def cell(name):
    if name not in ROW:
        sys.exit(f"scenario uses {name!r}, which is not a row of ASSUMPTIONS in build_model.py")
    return f"table:Assumptions[{ROW[name]}][1]"


def main(argv):
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    model = os.path.abspath(arg("--model", os.path.join(HERE, "out", "model.fsm")))
    out = arg("--out", fs.WORK.rsplit("/", 1)[0] + "/workflow_exp")
    if not os.path.exists(model):
        sys.exit(f"no model {model}: run build_model.py first")
    spec = {"hours": float(arg("--hours", 24)), "seeds": arg("--seeds", "1-5"),
            "scenarios": {n: {cell(k): v for k, v in ch.items()} for n, ch in SCENARIOS.items()}}
    os.makedirs(out, exist_ok=True)
    js = os.path.join(out, "scenarios.json")
    json.dump(spec, open(js, "w", encoding="utf-8"), indent=1)
    cmd = [sys.executable, "-I", "-X", "utf8", EXP, model, js, "--out", out, "--script", os.path.join(HERE, "measure.fs"),
           "--jobs", arg("--jobs", str(fs.DEFAULT_JOBS)), "--timeout", "600",
           "--work", fs.WORK.rsplit("/", 1)[0] + "/workflow_expwork"]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
