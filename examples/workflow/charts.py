"""PNG charts of the experiment: one chart per KPI (mean and 95 % CI per scenario), box plots and machine states.

Run : python -I -X utf8 charts.py [<experiment dir>] [--out <dir>]
In  : the experiment folder of experiment.py (default <work>/../workflow_exp)
Out : <dir> (default <experiment dir>/charts): metric_<kpi>.png, box_<kpi>.png
Needs uv (https://docs.astral.sh/uv/): flexsim-charts/charts.py runs with `uv run --with matplotlib`.
Before you make charts for a delivery, list "chart -> what it explains" and let the owner pick.
"""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_model import SKILL, fs  # noqa: E402
from summary import KPIS  # noqa: E402

CHARTS = os.path.join(SKILL, "..", "flexsim-charts", "charts.py")


def main(argv):
    pos = [a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and argv[i - 1] != "--out"]
    d = pos[0] if pos else fs.WORK.rsplit("/", 1)[0] + "/workflow_exp"
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(d, "charts")
    cmd = ["uv", "run", "--quiet", "--with", "matplotlib", "python", "-I", "-X", "utf8", CHARTS, d, "--out", out]
    for kpi, _ in KPIS:
        cmd += ["--metric", kpi]
    r = subprocess.run(cmd)
    pngs = sorted(glob.glob(os.path.join(out, "*.png")))
    print(f"{len(pngs)} charts -> {out}")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
