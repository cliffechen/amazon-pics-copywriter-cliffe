# Claude Code 适配

## 安装

在项目根目录运行（`{技能目录}` 是本技能所在路径）：

```bash
# 项目级（随仓库走）
bash {技能目录}/install.sh claude            # 复制到 .claude/skills/amazon-pics-copywriter-cliffe/
# 用户级（所有项目可用）
bash {技能目录}/install.sh claude --user     # 复制到 ~/.claude/skills/amazon-pics-copywriter-cliffe/
```

`${CLAUDE_SKILL_DIR}` 会被替换成技能目录，SKILL.md 里的命令可以原样执行。

## Windows（实测，Git Bash）

- `python` 和 `python3` 可能是两个不同的解释器（实测机器上分别是 3.12 和 WindowsApps 下的 3.14）。`openpyxl` 装在哪个就用哪个，SKILL.md 里的 `python3` 相应替换。
- 脚本在控制台打印中文报 `UnicodeEncodeError` 时，命令前加 `PYTHONUTF8=1`。
- Excel 的公式重算（SKILL.md 第 7 步的 `recalc.py`）没有在 Windows 上验证过；Excel 打开时会自己算。

## 使用提示

- 选择题用 `AskUserQuestion`；图片用 Read 工具直接查看（PNG/JPG）。
- `scan_copy.py --forbid` 的词按词首匹配：`softgel` 能拦住 `softgels`；想拦 `GMP` 又放过 `cGMP` 可以直接填 `GMP Certified`。别把自己新文案里要用的词填进去。
- `scan_copy.py --listing` 的标题长度检查靠文字位名称：只查名称里带“标题”、`H1` 或 `headline` 的（≤45 字符、≤2 行）。
- 工作区约定见技能目录下的 `CLAUDE.md`；把它的内容合并进项目根的 `CLAUDE.md`，Claude Code 才会自动加载。
