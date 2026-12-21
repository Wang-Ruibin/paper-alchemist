# Installation and invocation

## Install or upgrade

For an explicitly requested installation or upgrade, follow the repository's
[installation guide](../../../docs/INSTALL.md). Prepare the private runtime and
install the requested native marketplace edition. Keep research, selected
profiles and unrelated settings. The private edition includes reviewed guidance;
the public edition requires distillation or import before writing.

## Invoke the installed copy

Find the actual plugin root through Codex. Windows:

```powershell
& <plugin-root>/runtime/run.ps1 --version
```

macOS/Linux:

```bash
sh <plugin-root>/runtime/run.sh --version
```

Replace `paper-alchemist` in reference examples with that launcher, or use the
prepared Python with `skills/paper-alchemist/scripts/run.py`. The plugin's own
engine takes priority over unrelated installed packages. Runtime preparation
belongs to installation; ordinary writing does not download it. PDF/OCR and
LaTeX tools are separate optional tasks.

## Verify readiness

Check the actual version and `validate-plugin`. For included, imported or
user-distilled guidance, run `validate-profile` in the research workspace.
The public edition can be correctly installed while still needing papers.
Start a new conversation to discover the updated skill; do not confuse runtime
checks with refreshed session discovery.

## Portable Agent Skills

Extract `paper-alchemist.skill` as a ZIP archive and place the
`paper-alchemist/` folder in the selected host's skill directory. With a
repository checkout or installed Python package, `paper-alchemist install
--agent <host> --scope project` copies the same files into the current project.

| Host ID | Project directory | User directory |
| --- | --- | --- |
| `claude` | `.claude/skills/` | `~/.claude/skills/` |
| `gemini` | `.gemini/skills/` | `~/.gemini/skills/` |
| `kimi` | `.kimi-code/skills/` | `~/.kimi-code/skills/` |
| `opencode` | `.opencode/skills/` | `~/.config/opencode/skills/` |

Prepare Python 3.11 or newer and install `runtime/requirements.txt` into the
interpreter used by the skill, preferably in a virtual environment. From the
research workspace, use that interpreter with the installed skill's
`scripts/run.py --version`, then `scripts/run.py writing-plan` and
`scripts/run.py validate-profile` when a writing profile is available. Open a
host session that can see the installed skill and select Paper Alchemist.
Use the host's normal skill, shell and file permissions.

Host discovery directories follow [Claude Code](https://code.claude.com/docs/en/skills),
[Gemini CLI](https://geminicli.com/docs/cli/skills/) and
[OpenCode](https://opencode.ai/docs/skills/). Kimi Code respects `KIMI_CODE_HOME`
for user installs. Invoke `/skill:paper-alchemist` in Kimi Code to start the
default full-paper workflow or select the sections you need. [Kimi Code Skills](https://moonshotai.github.io/kimi-code/en/customization/skills)

Check the loaded skill and run its
entrypoint in each target host before reporting host-level verification.
