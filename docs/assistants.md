# Use the toolkit with an assistant

FlexSim runs on Windows. The assistant can start the toolkit when its terminal runs on the same Windows
machine and can reach your model. Choose any model your agent client offers for local tool use. The toolkit
uses the same Python commands for each client.

## Codex, GitHub Copilot and Claude Code

Run the matching command from the toolkit clone in PowerShell.

| Client | Install command | Personal skills folder |
|---|---|---|
| Codex CLI, desktop or IDE | `.\install.ps1 -Agent Codex -Yes` | `~/.agents/skills` |
| GitHub Copilot CLI or Agent mode in VS Code | `.\install.ps1 -Agent Copilot -Yes` | `~/.copilot/skills` |
| Claude Code | `.\install.ps1 -Agent Claude -Yes` | `~/.claude/skills` |

Use `-Agent Codex,Copilot` for both or `-Agent All` for all three. Start a new local agent session after
installation. Open the clone or your model project and ask the agent to use the `flexsim` skill to summarize
the model. If the agent cannot find an installed skill, point it to the relevant `skills/<name>/SKILL.md`
in the clone. The Python scripts also run directly from the clone.

See the client documentation for skill discovery in [Codex](https://learn.chatgpt.com/docs/build-skills),
[Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) and
[VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference).

### Set up a new project

```powershell
.\install.ps1 -Agent Codex,Copilot -NewProject "C:\Projects\MyAssignment" -Yes
```

Open the new folder in your assistant. Start with `00-statement/` and [the workflow](workflow.md).
The template includes `AGENTS.md` and instructions for Copilot and Claude. Files already in the project
stay in place. The template uses the existing names `_claude/` for scripts and `01-models/claude/` for generated models.

To keep skills inside a project, pass its skill folder with `-Target`. For example, use
`-Target "C:\Projects\MyAssignment\.agents\skills"` for Codex or
`-Target "C:\Projects\MyAssignment\.github\skills"` for Copilot.
Keep all four folders together. Ignore any machine-specific `config.json` in your project's version control.

## ChatGPT and other chats

For ChatGPT, browser-based Copilot or any chat without your Windows terminal, run the commands locally.
Paste the output into the chat so the model can explain it. From the toolkit clone, try either of these.

```powershell
python -I -X utf8 skills/flexsim/fs.py summary examples/demo.fsm
python -I -X utf8 skills/flexsim-experiment/experiment.py examples/demo.fsm examples/scenarios.json --seeds 1-3 --out results
```

For an experiment, share the relevant rows of `results/summary.csv` and include the metric, units and run
length. For FlexScript help, share the script, the output or error and the relevant
[`SKILL.md`](../skills/flexsim/SKILL.md) as context.

Example request you can paste with a result.

> I ran the FlexSim Toolkit on Windows. Use the attached command output to answer my question.
> If you need another measurement, give me the exact PowerShell command to run.
> Explain which scenario has the shortest mean queue wait and report its 95% confidence interval.

## OpenAI API

For a text model, send the same prompt and the toolkit's text or CSV output as input. For automatic execution
with a model that supports function calling, expose the commands as functions in your application.
For example, define `summarize_flexsim_model` with a `model_id` string. On your Windows host, resolve the ID
to a model path your application controls and run the fixed command below as an argument list. Return stdout,
stderr and the exit code as the function result. The application executes the command when the model asks.
See the [OpenAI function-calling guide](https://developers.openai.com/api/docs/guides/function-calling).

```text
python -I -X utf8 skills/flexsim/fs.py summary <resolved-model-path>
```

## Settings

The installer detects FlexSim under Program Files. Remove `-Yes` to confirm or enter its path. To set a path
and other options explicitly, run this.

```powershell
.\install.ps1 -Agent Codex,Copilot -FlexSimExe "C:\FlexSim\program\flexsim.exe" -WorkDir "C:/fswork" -Jobs 4 -Yes
```

The installer writes `config.json` next to the installed `fs.py`. On reinstall it keeps existing settings
and updates any values you pass explicitly. The work folder must use ASCII with no spaces or hyphens.
To run from the clone with custom settings, copy [config.example.json](../config.example.json) to
`config.json` at the clone root and edit it. Set `FLEXSIM_CONFIG` to use one file across clients.
`FLEXSIM_EXE`, `FLEXSIM_WORK` and `FLEXSIM_JOBS` take precedence over the file.
