# FlexSim traps (no GUI, FlexScript)

Each of these cost hours to find. The toolkit handles most of them; the rest you must know.

## Running FlexSim with no window

| Trap | What you see | What to do |
|---|---|---|
| FlexSim cuts `/scriptpath` at the first hyphen | the script does not run, no message | work folder in ASCII, no hyphen, no space (`fs.py` checks it) |
| Git Bash rewrites `/maintenance` into a file path | FlexSim opens and ignores the script | start FlexSim from Python `subprocess` (`fs.py` does) |
| A compile error is silent | "no output" | `flexsim-bisect` finds the line; or write progress lines to `{{OUT}}` |
| `pt()`/`pr()` print to the Output Console | nothing to see with no window | write to the `{{OUT}}` file |
| `taskkill /IM flexsim.exe` | your open FlexSim and unsaved work are gone | kill only the PID you started (`fs.py` does on a timeout) |
| A loop of `fs.py run` in parallel | runs overwrite each other | `fs.py reps` or `flexsim-experiment`: one work folder per run |
| Two sessions at once | they share `work/j1..jN` | give each its own `--work` |
| An output path with accents through `uv run` | files land somewhere else | write to an ASCII folder, then copy |
| A GUI run on the original model | FlexSim can save over it | always work on a copy (`fs.py` copies) |

## Time and statistics

| Trap | What to do |
|---|---|
| Model time unit is not always seconds | `convert(getmodelunit(START_TIME) + h * 3600, FS_DATETIME, MODEL_TIME)` for h hours; check `# UNITS` in the summary |
| The statement gives minutes, the model runs in seconds | multiply by 60, or set the model unit to minutes |
| `time()` after the run is less than the stop time | the model ran out of events: something is blocked, or all work is done |
| The line starts empty | run to the warm-up, `resetstats()`, run to the end (see `examples/workflow/measure.fs`) |
| Dashboard collectors keep making events | the run never runs out of events: add a stop (for example `stop()` in the last sink) |
| Same seed, different scenario | seed after `resetmodel()`: `randinit(stream, seed)` for streams 0-99, so every scenario sees the same random numbers |

## FlexScript

| Trap | What to do |
|---|---|
| `Model.find("M1").location` does not compile | cast first: `Object o = Model.find("M1"); o.location.x` |
| `library().find("?Sink")` returns the Process Flow Sink activity | use `library().find("fixedresources/Sink")`, or the class of an existing object |
| A trigger set with `subnodes.assert` + `enablecode` never fires | `assertvariable(obj, "entrytrigger", DATATYPE_STRING)`, `setnodestr`, `switch_flexscript(v, 1)`, `buildnodeflexscript(v)` |
| `t.addRow()` in a log table | `int r = t.numRows + 1; t.setSize(r, t.numCols);` |
| Global table row 0 | does not exist: rows and columns start at 1 |
| A text cell in a global table | set the cell's data type first: `treenode c = t.cell(i, j); c.dataType = DATATYPE_STRING; c.value = "x";` |
| `stats.content.max` | does not exist: `stats.content.maximum` |
| `isclasstype(o, "Processor")` is true for a Combiner | read the class name: `n.find(">classes").first.value.name` |
| Combiner lot size set when a component enters | too late: set it in On Entry when `port == 1` (Target Quantity + `targetcomponentsum`) |
| A trigger reads a label of an item it cannot reach | it stops at that line with no message: rows stay blank |

## Pictures

| Trap | What to do |
|---|---|
| `viewtofile` of a window behind others | black image: use `PrintWindow` (`dashboard_png.py`) |
| A GUI run of a long horizon | the window freezes: use a short stop time for pictures |
| A blank or white PNG reported as done | open every PNG before you call it done |
