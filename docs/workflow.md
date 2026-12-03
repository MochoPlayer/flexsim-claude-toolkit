# The workflow: from the statement to the slides

Use this method with a [local assistant or PowerShell](assistants.md). All example scripts are in
[`examples/workflow/`](../examples/workflow) and run on the demo line (Source → Queue → Processor → Sink).

```mermaid
flowchart LR
  A[Statement PDF] --> B[Questions page<br/>gap → assumption]
  B --> C[build_model.py<br/>model from script,<br/>assumptions in a table]
  C --> D[validate_model.py]
  D -->|fails| C
  D --> E[experiment.py<br/>scenarios × seeds]
  E --> F[charts + results README]
  F --> G[slides]
  H[Professor / owner answers] --> B
  B -->|answer changes a row| C
```

## 0. Set up the project

`.\install.ps1 -Agent Codex,Copilot -NewProject <folder>` makes the project folders and adds `AGENTS.md`
with the rules. Put the statement PDF in `00-statement/`. Copy the scripts from `examples/workflow/` to
`_claude/` and adapt the object names. Set `FLEXSIM_SKILL` to the full path of the `flexsim` skill folder
before running copied scripts. Use the clone's `skills/flexsim` folder or the installed copy.

## 1. Statement → questions page

Ask the assistant to read the statement and list every number the model needs. For each number the statement does not give,
or gives twice with different values, write one question with:

- the question, short;
- where the statement says it (page, figure, quote);
- the assumption the model uses until the answer comes, and its row name in the `Assumptions` table;
- why it matters (a hand calculation that shows if the answer changes the result).

File: `00-statement/questions-for-professor.md`, and the same as a page with answer fields:
`questions-page.html`. Why and how: [assumptions-page.md](assumptions-page.md).

## 2. Build the model from an empty one

`build_model.py` writes FlexScript from Python and runs it on an empty model with `fs.py new`. The script makes the
global table `Assumptions` first (name, value, source, note), then the objects, ports and code fields. The code
fields read the table: `return Table("Assumptions")["CYCLE_TIME"][1];`. The script saves with `cmdsavetree`.

Why from a script and not by hand in the GUI:
- the model can be built again in seconds after an answer changes a number;
- every number has one place, with its source next to it;
- the diff of the script shows what changed between two versions.

If you must extend a model made in class, add objects only. `fs.py diff old.fsm new.fsm` fails when an object was
removed or moved. Never write over the class model.

## 3. Validate

`validate_model.py` runs the model and compares the results with a hand calculation from the same `ASSUMPTIONS`:

- **base checks**: arrivals per hour, machine busy %, throughput, queue wait (M/D/1 formula for the demo line);
- **a forced test with a known answer**: arrivals every 1 s, so the machine never waits: the line must give
  exactly 3600 / CYCLE_TIME items per hour;
- **plumbing checks**: the model reads the table (the queue capacity in the model equals the table value), the
  measured hours are the run minus the warm-up.

Each check prints OK or FAIL and goes to `validation.csv`. A failed check goes back to step 2. Do not run experiments
on a model that fails.

## 4. Experiment

`experiment.py` defines the scenarios as changes to rows of `Assumptions`, by name, and runs them with
`flexsim-experiment` (scenarios × seeds, in parallel, same seeds in every scenario). The KPIs come from
`measure.fs`: it runs to the end of the warm-up, resets the statistics, runs to the end and writes `KPI` lines.

Two kinds of scenarios:
- **improvements**: what the owner could change (a faster machine, more orders);
- **sensitivity**: an assumption that is still open, run with other values. If the result does not change, the
  question is not urgent. If it changes, ask it first.

## 5. Results README and charts

`summary.py` writes `README.md` next to the results: one table per KPI, mean ± 95 % confidence interval, and a `*`
where a scenario differs from the base for sure (the intervals do not overlap). `charts.py` makes the PNG charts
with `flexsim-charts`. Before charts for a delivery, list "chart → what it explains" and pick.
Open every PNG before you use it.

## 6. Slides

The slides take their numbers from the results README, never from memory. Show: the system, the assumptions
(with the open ones marked), the validation (hand calculation against model), the scenarios, the decision.

## When an answer arrives

Write it on the questions page (who, date). If it changes an assumption: change the row in `build_model.py`,
build, validate, run the experiment again. The scenarios and the checks read the same list, so nothing else changes.

Example prompts for each step: [prompts.md](prompts.md). Traps that cost hours: [traps.md](traps.md).
