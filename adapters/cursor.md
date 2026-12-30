# Cursor 适配（本地编辑器、Cloud Agent；任意模型，含 Grok）

## 安装

在项目根目录运行（`{技能目录}` 是本技能所在路径）：

```bash
bash {技能目录}/install.sh cursor            # 复制到 .cursor/skills/amazon-pics-copywriter-cliffe/
bash {技能目录}/install.sh cursor --user     # 复制到 ~/.cursor/skills/amazon-pics-copywriter-cliffe/
```

Cursor 不替换 `${CLAUDE_SKILL_DIR}`：执行脚本时换成技能目录的绝对路径，如 `python3 .cursor/skills/amazon-pics-copywriter-cliffe/scripts/build_md.py …`。

## 其他

- 选择题：有 `AskQuestion` 类工具就用；没有就在对话里列编号选项。
- 图片：Read 工具可直接查看 PNG/JPG。
- 工作区约定见技能目录下的 `AGENTS.md`（Cursor 会读取项目根的 `AGENTS.md`，把内容合并过去）。
- 模型无关：Grok 等模型一样按 SKILL.md 的清单执行；对执行偏快的模型，在第 4 步明确要求"先停下汇报再继续"。
