# 通用适配：其他 agent

本技能只依赖下面几种能力，不依赖某个 agent 的专有工具名。接入新 agent 时逐项找到对应工具，写一份 `adapters/{agent}.md`。

| 能力 | 技能里的说法 | 找什么 |
|---|---|---|
| 读写本地文件、跑 Python | Read / Write / Bash | 文件工具、shell 工具 |
| 看图 | "逐张查看" | 能读取图片文件的多模态工具；没有就接视觉 MCP |
| 问用户选择题 | AskUserQuestion | 有选择题工具就用；没有就在对话里列编号选项，等用户回复 |

## 安装位置

- 技能目录必须是单层：`{skills根}/amazon-pics-copywriter-cliffe/SKILL.md`，不要再套分组文件夹。
- 跨 agent 共享时优先放 `.agents/skills/`（ZCode 等会读），再按需复制到各 agent 的原生目录。仓库根的 `install.sh` 负责复制。
- `SKILL.md` 里的 `${CLAUDE_SKILL_DIR}`：Claude Code、ZCode 会替换；其他 agent 换成技能目录的绝对路径。

## 模型差异

本技能的步骤是逐条清单，不依赖模型"自觉"。较弱或偏快的模型容易跳过第 4 步的停下等确认和第 7 步的验证，执行时要显式打勾。
