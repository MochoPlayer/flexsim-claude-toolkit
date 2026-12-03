"""Build a FlexSim model from an EMPTY model, with every assumption in one global table.

Run : python -I -X utf8 build_model.py [--out <model.fsm>]
Out : out/model.fsm (default). An older model at that path is copied to out/_archive/ first (never deleted).
Needs: FlexSim and the toolkit's skills/flexsim/fs.py (or set FLEXSIM_SKILL to the installed flexsim skill folder).

The model is the demo line of examples/demo.fsm, rebuilt the way a real project is built:
  Source1 -> Queue1 -> Processor1 -> Sink1
- Every number the model uses is a row of the global table "Assumptions" (column VALUE). The code fields read the
  table, so a scenario or a new answer from the professor changes ONE cell, not the code.
- Each row says where the number comes from: "statement" or the question number on the assumptions page
  (templates/questions-for-professor.md). When an answer arrives, change the row here and build again.
- Python writes the FlexScript; fs.py runs it on an empty model; the script saves the model with cmdsavetree.
  If the build stops, the last "step" line printed is the last step that worked.
"""
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.environ.get("FLEXSIM_SKILL") or os.path.join(HERE, "..", "..", "skills", "flexsim")
sys.path.insert(0, SKILL)
import fs  # noqa: E402

# ------------------------------------------------------------------ assumptions: (name, value, source, note)
# source: "statement" = a number given in the statement; "Qn" = question n of the assumptions page.
ASSUMPTIONS = [
    ("ARRIVAL_MEAN", 30, "statement", "s, mean time between arrivals (exponential)"),
    ("CYCLE_TIME", 25, "statement", "s, processing time per item (fixed)"),
    ("QUEUE_CAPACITY", 1000, "Q1", "items; the statement gives no buffer size: assume it never fills"),
    ("WARMUP_H", 1, "Q2", "h; the line starts empty, so measure after the warm-up"),
]
ROW = {name: i for i, (name, *_rest) in enumerate(ASSUMPTIONS, 1)}


def lit(s):
    """Python string -> FlexScript string literal."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t") + '"'


def a(name):
    """FlexScript that reads one assumption."""
    return f'Table("Assumptions")["{name}"][1]'


class Builder:
    """Collects FlexScript lines. Each helper is one model-building step."""

    def __init__(self):
        self.lines = ['fileopen("{{OUT}}", "w"); fpt("step start"); fpr(); fileclose();']

    def add(self, s):
        self.lines.append(s)

    def step(self, text):
        self.add(f'fileopen("{{{{OUT}}}}", "a"); fpt({lit("step " + text)}); fpr(); fileclose();')

    def create(self, cls, name, x, y):
        # "fixedresources/..." matters: library().find("?Sink") returns the Process Flow Sink activity
        self.add(f'{{ treenode o = createinstance(library().find({lit(cls)}), model()); setname(o, {lit(name)}); '
                 f'Object ob = o; ob.location = Vec3({x}, {y}, 0); }}')

    def connect(self, a_, b_):
        self.add(f'contextdragconnection(model().find({lit(a_)}), model().find({lit(b_)}), "A");')

    def code(self, obj, var, code):
        """Turn an object variable (trigger or number field) into FlexScript code."""
        self.add(f'{{ treenode v = assertvariable(model().find({lit(obj)}), {lit(var)}, DATATYPE_STRING); '
                 f'v.dataType = DATATYPE_STRING; setnodestr(v, {lit(code)}); switch_flexscript(v, 1); '
                 f'buildnodeflexscript(v); }}')

    def table(self, name, rowheads, colheads, data):
        self.add(f'{{ treenode g = Tools.create("GlobalTable"); setname(g, {lit(name)}); Table t = Table({lit(name)}); '
                 f't.setSize({len(rowheads)}, {len(colheads)});')
        for j, h in enumerate(colheads, 1):
            self.add(f't.setColHeader({j}, {lit(h)});')
        for i, h in enumerate(rowheads, 1):
            self.add(f't.setRowHeader({i}, {lit(h)});')
            for j, v in enumerate(data[i - 1], 1):
                if isinstance(v, str):  # a text cell needs the string data type first
                    self.add(f'{{ treenode cl = t.cell({i}, {j}); cl.dataType = DATATYPE_STRING; cl.value = {lit(v)}; }}')
                else:
                    self.add(f't[{i}][{j}] = {v};')
        self.add('}')


def build_script(saved):
    b = Builder()
    b.table("Assumptions", [n for n, *_ in ASSUMPTIONS], ["VALUE", "SOURCE", "NOTE"],
            [[v, src, note] for _, v, src, note in ASSUMPTIONS])
    b.step("table Assumptions")
    b.create("fixedresources/Source", "Source1", 0, 0)
    b.create("fixedresources/Queue", "Queue1", 4, 0)
    b.create("fixedresources/Processor", "Processor1", 8, 0)
    b.create("fixedresources/Sink", "Sink1", 12, 0)
    b.connect("Source1", "Queue1")
    b.connect("Queue1", "Processor1")
    b.connect("Processor1", "Sink1")
    b.step("objects and ports")
    # stream 1 = arrivals; the experiment seeds streams 0-99 from the seed
    b.code("Source1", "interarrivaltime", f"return exponential(0, {a('ARRIVAL_MEAN')}, 1);")
    b.code("Processor1", "cycletime", f"return {a('CYCLE_TIME')};")
    b.code("Queue1", "resettrigger", f"Object current = ownerobject(c);\nsetvarnum(current, \"maxcontent\", {a('QUEUE_CAPACITY')});")
    b.step("code fields read the table")
    b.add("resetmodel();")
    b.add(f"cmdsavetree(model(), {lit(saved)});")
    b.step("saved")
    return "\n".join(b.lines) + "\n"


def main(argv):
    out = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else os.path.join(HERE, "out", "model.fsm")
    work = fs.WORK.rsplit("/", 1)[0] + "/build"
    os.makedirs(work, exist_ok=True)
    saved = work + "/built.fsm"
    if os.path.exists(saved):
        os.remove(saved)
    script = work + "/build_model.fs"
    open(script, "w", encoding="utf-8").write(build_script(saved))
    res = fs.run(None, script, timeout=180, work=work + "/w")
    print((res or "").strip())
    if not res or "step saved" not in res or not os.path.exists(saved):
        print("build FAILED: the last 'step' line above is the last step that worked")
        return 1
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):  # never delete: archive the older model
        arch = os.path.join(os.path.dirname(out), "_archive")
        os.makedirs(arch, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(os.path.getmtime(out)))
        base, ext = os.path.splitext(os.path.basename(out))
        shutil.copyfile(out, os.path.join(arch, f"{base}-{stamp}{ext}"))
    shutil.copyfile(saved, out)
    print("model ->", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
