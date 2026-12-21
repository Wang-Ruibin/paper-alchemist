# 安装与调用

## 安装或升级

用户明确请求安装或升级时，按仓库[安装说明](../../../../docs/zh-CN/INSTALL.md)
准备独立运行环境，并安装用户选择的原生市场版本。保留研究文件、已选画像和无关设置。
私人版包含已审阅指导；公开版需要先蒸馏或导入指导才能写作。

## 调用实际安装副本

通过 Codex 找到实际插件根目录。Windows：

```powershell
& <plugin-root>/runtime/run.ps1 --version
```

macOS/Linux：

```bash
sh <plugin-root>/runtime/run.sh --version
```

将参考中的 `paper-alchemist` 替换为该入口，也可用准备好的 Python 执行
`skills/paper-alchemist/scripts/run.py`。本插件代码优先于其他已安装包。
运行环境在安装步骤准备，普通写作不下载。PDF/OCR 和 LaTeX 属于可选的独立任务。

## 核实可用状态

核对实际安装版本和 `validate-plugin`。内置、导入或自行蒸馏的指导需在研究工作区运行
`validate-profile`。公开版即使安装正确，仍可能需要先提供论文。
新建对话发现更新后的技能，不把运行检查当成当前会话技能发现已刷新。

## 便携 Agent Skills

将 `paper-alchemist.skill` 作为 ZIP 解压，把其中的 `paper-alchemist/` 放入目标宿主的技能目录。从仓库检出目录或已安装的 Python 包执行 `paper-alchemist install --agent <host> --scope project`，可将同一套文件复制到当前项目。

| 宿主 ID | 项目目录 | 用户目录 |
| --- | --- | --- |
| `claude` | `.claude/skills/` | `~/.claude/skills/` |
| `gemini` | `.gemini/skills/` | `~/.gemini/skills/` |
| `kimi` | `.kimi-code/skills/` | `~/.kimi-code/skills/` |
| `opencode` | `.opencode/skills/` | `~/.config/opencode/skills/` |

准备 Python 3.11 或更新版本，将 `runtime/requirements.txt` 安装到技能所用的解释器，优先用虚拟环境。在研究工作区用该解释器运行已安装技能的 `scripts/run.py --version`，再运行 `scripts/run.py writing-plan`。已有写作画像时运行 `scripts/run.py validate-profile`。打开能发现该技能的宿主会话，选择 Paper Alchemist。使用宿主的技能、终端与文件权限。

技能目录依据 [Claude Code](https://code.claude.com/docs/en/skills)、[Gemini CLI](https://geminicli.com/docs/cli/skills/) 和 [OpenCode](https://opencode.ai/docs/skills/) 的说明。逐个宿主核实技能发现并调用实际入口后，再报告宿主级验收。

Kimi Code 用户安装支持 `KIMI_CODE_HOME`。在 Kimi Code 中调用 `/skill:paper-alchemist`，即可进入默认全文流程或选择需要的章节。 [Kimi Code 技能说明](https://moonshotai.github.io/kimi-code/en/customization/skills)
