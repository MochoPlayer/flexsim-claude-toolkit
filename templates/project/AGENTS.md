# FlexSim project

Use the FlexSim skills (`flexsim`, `flexsim-experiment`, `flexsim-charts`, `flexsim-bisect`). Read the
relevant `SKILL.md` before using its scripts. If you have no Windows terminal with FlexSim, give the user
the commands to run locally and ask for the output. Report results from that output.

## Folders

| Folder | What goes in it | Who writes it |
|---|---|---|
| `00-statement/` | statement, `questions-for-professor.md`, `questions-page.html` | You and the assistant |
| `01-models/class/` | Reference model made in class or by hand | You |
| `01-models/claude/` | Models built by script | The assistant |
| `02-results/` | CSV, Excel and a `README.md` with key results | The assistant |
| `03-presentation/` | charts, screenshots, slides, video script | both |
| `_claude/` | Scripts and plans (`build_model.py`, `validate_model.py`, `measure.fs`...) | The assistant |
| `_archive/` | old versions, autosaves, duplicates | both |

## Rules

1. **Never write over the class model.** Read it, copy it, build next to it.
2. **Never delete.** Old versions, autosaves and duplicates go to `_archive/` (with a date in the name).
3. **Never edit what was delivered** (the zip or folder of each delivery).
4. **The good model is always in sight.** `01-models/README.md` starts with
   "**Good model (latest): <file>.fsm**" and has a table of all `.fsm` files (date, what it is, replaced by).
   The same line goes at the top of this folder's `README.md`. Update both lines every time a model is saved.
5. **Before you build on a model, compare its date with the others.** People save changes by hand in FlexSim.
   If two models have different changes, merge them into a new version. Do not pick one in silence.
6. **Every gap in the statement is a question.** Write it on the assumptions page (`00-statement/questions-for-professor.md`)
   with the assumption the model uses. The model uses the assumption until an answer arrives.
7. **Every assumption is a row of the global table `Assumptions`** in the model (name, value, source, note).
   Code fields read the table. A new answer changes one row, then you build and validate again.
8. **Extending a model only adds objects.** Ask before you delete, rename or move one. Check with
   `fs.py diff <old.fsm> <new.fsm>` (exit 1 on removed or moved objects).
9. **Validate before you experiment.** `validate_model.py` compares the model with a hand calculation and with a
   forced test that has a known answer. A failed check stops the work until it is understood.
10. **Scripts use paths relative to their own folder** (`HERE`) and the skills' `config.json`. No personal absolute paths.
    If you move a file, update the paths and run `validate_model.py`.
11. **Numbers in slides come from `02-results/README.md`**, never from memory.
12. READMEs are short (about 30 lines at most). If the folder layout changes, update the README.

## How to start

1. Put the statement in `00-statement/`. Ask the assistant to read it and write the questions page.
2. Answer what you can. Ask the professor the rest (`questions-page.html` has an answer field per question).
3. Ask for a model built from an empty one with every assumption in a table, then validate it.
4. Ask for 10 seeds per scenario, a results README and charts.
See the toolkit's `docs/workflow.md` and `docs/prompts.md`.
