# FlexSim Toolkit

- Run FlexSim commands on Windows with Python 3.10+ and a local FlexSim installation. Run Python as `python -I -X utf8`.
- Start with the skill for the task. Use the scripts in the same folder as that skill.
  - [Inspect, run or build a model](skills/flexsim/SKILL.md)
  - [Compare scenarios and replications](skills/flexsim-experiment/SKILL.md)
  - [Create charts](skills/flexsim-charts/SKILL.md)
  - [Find a FlexScript error](skills/flexsim-bisect/SKILL.md)
- Keep the source `.fsm` intact. Use the runner, which works on a copy. Ask before removing, renaming or moving objects in an extension.
- Use a separate work folder for concurrent runs. Read the actual command output before reporting a result.
- If there is no Windows terminal with FlexSim, use the commands in [the chat guide](docs/assistants.md#chatgpt-and-other-chats) and ask the user to run them locally.
- Check changes with `python -I -X utf8 tests/run_tests.py`. Run `python -I -X utf8 tests/leak_check.py` before publishing.
