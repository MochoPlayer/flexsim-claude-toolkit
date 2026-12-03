# Prompts that worked

Plain requests to Claude Code, in the order of the [workflow](workflow.md). Change the file names to yours.
Claude finds the FlexSim skills by itself when you say "FlexSim", "model", "run", "scenarios".

## Understand

- "What does `examples/demo.fsm` do? List the objects, the ports, the changed settings and the code."
- "Run the model for 8 hours and tell me where the items wait."
- "Compare `class/model.fsm` with `claude/model.fsm`: what was added, removed or moved?"

## Statement → questions

- "Read the statement in `00-statement/`. List every number the model needs and where the statement gives it.
  For each missing or contradicting number, write a question with the source, the assumption we use and its row
  name, in `questions-for-professor.md`."
- "Put a hand calculation at the top: which questions can change the main result?"
- "Make `questions-page.html` from the questions file."
- "The professor answered question 3: <answer>. Update the page, the assumption row, build and validate again."

## Build

- "Build the model from an empty one with `build_model.py`. Every number goes in the `Assumptions` table, and the
  code fields read the table. Save it in `01-models/claude/`."
- "Extend the class model with <a second machine>. Keep every existing object; check with `fs.py diff`."
- "The script gives no output. Find the line that does not compile."

## Validate

- "Write `validate_model.py`: compare the model with a hand calculation, and add a forced test with a known answer
  (for example: arrivals every second, so the throughput equals the machine capacity)."
- "A check fails: find out why before you change the tolerance."

## Experiment

- "Run the scenarios in `experiment.py` with 10 seeds, 40 hours each, 8 at the same time."
- "Add a sensitivity scenario for every open question and tell me which ones change the result."
- "Run 79 scenarios over the night; skip the runs that are done already." (the experiment resumes from `raw/`)

## Results

- "Write the results README with mean and 95 % confidence interval per scenario, and mark what is a sure difference."
- "Propose charts: one line per chart with what it explains. I pick, then you make them."
- "Export the FlexSim dashboard charts to PNG and open each one to check it is not blank."

## Slides

- "Make 12 slides from the results README: system, assumptions (open ones marked), validation, scenarios,
  decision. Every number comes from the README."
