---
name: flexsim
description: Read, check, build and run Autodesk FlexSim models (.fsm) without a FlexSim window. Summarize a model (objects, ports, labels, global tables, changed code), dump any tree node, run a simulation, run seeded replications in parallel, build a model by script, and look up FlexScript commands. Use for FlexSim model inspection, simulation, model building or FlexScript triggers.
---

# FlexSim runner

Drives FlexSim with no window: it copies the model to a work folder, runs a FlexScript file inside FlexSim
(`flexsim.exe <model> /maintenance nogui_disablemsg_runscript /scriptpath <wrapper.fs>`) and reads back the
text file that the script writes. It never writes the user's model.

Run on Windows with Python and FlexSim installed. If you cannot run commands there, give the user the
PowerShell command and ask them to share its output. Use that output to explain the result.

The installer writes `config.json` next to `fs.py`. For repo copies, the runner also checks the repo root.
Set `FLEXSIM_CONFIG` to select a config file. `FLEXSIM_EXE`, `FLEXSIM_WORK` and `FLEXSIM_JOBS` override its values.
The work folder must use ASCII with no spaces or hyphens. The default is `~/fsharness/work` when that path fits.

**Two rules first:**
- **Extending a model keeps every existing object** (name, position). Only add. Ask the user before you delete,
  rename or move an object. Check with `fs.py diff <old.fsm> <new.fsm>`: exit 1 on removed or moved objects.
- **Run every model only through `fs.py`** (it works on a copy). Never start flexsim.exe on the user's .fsm
  yourself: a GUI run can save over the source. A missing feature becomes an `fs.py` option.

The installer copies the project templates next to this file. Find the examples and the full workflow in the
[toolkit repository](https://github.com/MochoPlayer/flexsim-claude-toolkit).

## Commands

Resolve commands relative to this `SKILL.md`. When running from the user's project, quote the full script path
and keep model and output paths relative to that project. Model paths with spaces and accents work.

| Need | Command |
|---|---|
| What is in the model | `python -I -X utf8 fs.py summary "<model.fsm>"` |
| Raw tree below one node | `python -I -X utf8 fs.py dump "<model.fsm>" "Processor1"` (or `Tools/GlobalTables`) |
| Run N hours, stats per object | `python -I -X utf8 fs.py sim "<model.fsm>" 40` |
| N seeded replications in parallel | `python -I -X utf8 fs.py reps "<model.fsm>" [my.fs] --seeds 1-20 --hours 40 [--jobs 6] [--outdir D] [--work W]` |
| Layout check after extending a model | `python -I -X utf8 fs.py diff "<old.fsm>" "<new.fsm>"` (REMOVED/MOVED/ADDED lines; exit 1 on removed or moved) |
| Own FlexScript on a model | `python -I -X utf8 fs.py run "<model.fsm>" my.fs` (write `{{OUT}}` where the output file goes) |
| Build a model from nothing | `python -I -X utf8 fs.py new build.fs` (empty model; the script saves with `cmdsavetree`) |
| FlexScript command docs | `python -I -X utf8 cmdref.py stoptime runfunction` or `cmdref.py --grep "table"` |
| Class API docs (Object, Table...) | grep `<FlexSim folder>/help/FlexScriptAPIReference/<Group>/<Class>.xml` |

Add `--gui` to watch FlexSim do it, `--timeout 600` for long runs. Each call takes about 5-10 s.
Related skills: `flexsim-experiment` (scenarios x seeds to CSV/Excel), `flexsim-charts` (PNG charts),
`flexsim-bisect` (find the line that does not compile).

## Script placeholders

`{{OUT}}` output file, `{{WORK}}` work folder; `reps` adds `{{SEED}}` and `{{HOURS}}`. Model hours to model time,
for any time unit: `double STOP = convert(getmodelunit(START_TIME) + H * 3600, FS_DATETIME, MODEL_TIME);`

## Rules (learned the hard way)

1. **Never start flexsim.exe from Git Bash with `/maintenance` args.** Git Bash turns `/maintenance` into a file
   path and FlexSim ignores the script. fs.py uses Python `subprocess`, which is safe.
2. **No hyphens in the script path.** FlexSim cuts `/scriptpath` at the first `-`. Hence the work folder rule.
3. **A compile error gives no message.** The wrapper runs the script with `executefsfile`; if it does not compile,
   it is skipped and fs.py says "no output". Use `flexsim-bisect`, or write progress lines:
   `fileopen("{{OUT}}","a"); fpt("step 3"); fpr(); fileclose();`.
4. **Run synchronously**: `resetmodel(); stoptime(T); runfunction(1);`. If `time()` after the run is less than `T`,
   the model ran out of events: something is blocked or all work is done.
5. **Do not edit the user's .fsm.** Give exact GUI steps (object, tab, field, code), or build a copy by script.
6. **Kill only your own FlexSim**: `taskkill /PID <pid> /T /F` (fs.py does this on timeout). Never
   `taskkill /IM flexsim.exe`: it closes the user's FlexSim and unsaved work.
7. **Parallel runs**: one work folder per run (`fs.py reps` does this). A loop of `fs.py run` shares one folder and
   the runs overwrite each other. Two sessions at once: give each its own `--work`.
   Measured with an Education licence: 20 FlexSim at once work. 20 seeds x 900 h: 6 jobs 96 s, 12 jobs 78 s,
   20 jobs 72 s; one after another about 8 min. Keep the total of parallel FlexSim at or below about 12.
7b. **Timeouts and progress**: set `--timeout` to about 2 x the expected time. Print with `flush=True`, and do not
   pipe a long run through `grep`/`head` (the output comes only at the end).
7c. **Output paths in ASCII.** An output path with accents passed through `uv run` can end up somewhere else.
   Write to an ASCII folder first, then copy the files to the folder with accents.
7d. **Units.** Check `# UNITS` in the summary. If the statement gives minutes and the model runs in seconds,
   multiply by 60 (or set the model time unit to minutes).
8. **Code fields and triggers by script**: `treenode v = assertvariable(obj, "entrytrigger", DATATYPE_STRING);
   v.dataType = DATATYPE_STRING; setnodestr(v, code); switch_flexscript(v, 1); buildnodeflexscript(v);`.
   Works for Processor/Queue/Sink triggers and for number fields turned into code (cycletime, setuptime,
   interarrivaltime). `subnodes.assert(...)` + `enablecode` does NOT work: the trigger never fires.
9. **Building a model by script**: `createinstance(library().find("fixedresources/Queue"), model())` (the path matters:
   `library().find("?Sink")` returns the Process Flow Sink activity), `contextdragconnection(a, b, "A")` (port) or
   `"S"` (center), `assertlabel(obj, "Type", DATATYPE_NUMBER).value = 1`, then `resetmodel(); cmdsavetree(model(), "{{WORK}}/x.fsm");`.
   Example: `examples/build_demo.fs`; a Python generator with an assumptions table: `examples/workflow/build_model.py`.
9b. **New objects from the class of an existing one**: `createinstance(Model.find("Sink1").find(">classes").first.value, model())`
   gives exactly the same class as the object already in the model.
10. **`Model.find()` returns a treenode**: cast first: `Object o = Model.find("M1"); o.location.x`.
    `Model.find("M1").location` is a compile error (and compile errors are silent).
11. **Global tables**: `Table("X")[row][col]`, `.numRows`, `.getColHeader(c)`; row 0 does not exist. For logs use
    `int r = t.numRows + 1; t.setSize(r, t.numCols);` (not `addRow`).
12. **Random streams**: `exponential(0, mean, stream)`, `normal(mean, sd, stream)`. Seed with
    `randinit(stream, seed)` after `resetmodel()` (see `scripts/rep.fs`).

## FlexScript notes

- Object API: `o.inObjects[k]`, `o.outObjects[k]`, `o.centerObjects[k]`, `o.location.x`, `o.stats.input.value`,
  `o.stats.output.value`, `o.stats.staytime.average`, `o.stats.content.average`, `o.stats.state().profile` (Table: name, time).
- Class of an object: `n.find(">classes").first.value.name` (`isclasstype(o, "Processor")` is also true for a Combiner).
- Attributes: `getvarnode(o, "cycletime")`, `n.find(">labels")`. Labels on items: `item.Type`.
- Combiner: On Entry runs BEFORE the item is packed. Set the lot size in On Entry when `port == 1`: the quantity is
  in `current.find(">variables/componentlist/From Input Port 2/Target Quantity")`, and also
  `setvarnum(current, "targetcomponentsum", n)`. Changes made when a component enters (port 2) come too late.
- A trigger that reads a label of an item it cannot reach stops at that line with no message.
- `pt("text"); pr();` goes to the Output Console, which you cannot see with no GUI: write to `{{OUT}}` instead.

## Charts and dashboards

Before you make charts, propose a list "chart -> what it helps explain" and let the user pick. Make no chart they
did not pick. matplotlib charts from replications: `flexsim-charts/charts.py`. FlexSim's own dashboard charts to PNG:
`flexsim-charts/dashboard_png.py` (one FlexSim session, all charts on one dashboard, captured with `PrintWindow`).
Dashboard recipe by script (needs the GUI: charts are HTML in an embedded browser):
- `treenode win = applicationcommand("adddashboard");` then
  `treenode ch = function_s(win, "createGraphWindow", maintree().find("project/exec/globals/ChartTemplateDefinitions/State/StateBar"), 1, w, h);`
  `setname(ch, "Title")`; objects: `Group g = getvarnode(ch, "replacements").subnodes["Objects"].value; g.addMember(obj);`
  then `function_s(ch, "onApply")`. StateBar needs `StateTable` = `Tools.create("StateTable", "Default")`.
- Bar charts hide rows with value 0: `getvarnode(function_s(ch, "getChart"), "barSettings").find("showZeroColumns").value = 1`.
- Dashboard collectors keep making events: the run never runs out of events. Add a stop (for example `stop()` in the
  last sink's On Entry).
- Test a capture or layout change with a short run (`--hours 5`). Use the full horizon only for the final export.

## Screenshots of the 3D view (GUI)

What failed: a GUI run of a long horizon froze the window; `PrintWindow` captures of dashboards came out white; a
script-saved `.fsm` opened as `flexsim.exe model.fsm` showed empty panels that did not repaint.
What works:
1. Work on a copy. Start `flexsim.exe` with no file (Start Page, normal layout), click "Open...", type the copy's path
   and press Enter. The model then has its 3D view, Library and one tab per dashboard.
2. Set a short stop time (Run Time arrow -> Stop Times), Reset, Fast Forward. Never the full horizon with the GUI.
3. Click with user32 (`SetProcessDPIAware`, `SetCursorPos`, `mouse_event`); wheel = zoom at the cursor; drag the
   floor = pan. No Alt or `SetForegroundWindow` between the clicks of a drop-down (it closes).
4. Capture the whole screen (`CopyFromScreen`), then crop. Ask the user to stay away from the PC and say for how long.
5. **Open every PNG before you call it done.** A blank image is a failure, not a result.
