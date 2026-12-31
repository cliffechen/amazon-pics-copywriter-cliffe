# amazon-pics-copywriter-cliffe

亚马逊图片文案编写 Skill——A+ 模块图、From the brand 品牌故事、Listing 主图/副图。

**定事实（标签）→ 市场调研 → 读图片方向表和构图 → 出逐图方案 → 用户确认 → 写图片文案和产品 QA → 扫描验证 → 交付两份 Markdown**

## 目录结构

```
amazon-pics-copywriter-cliffe/
├── SKILL.md                        # 主文件（铁律 + 8 步流程）
├── README.md                       # 本文件
├── CLAUDE.md / AGENTS.md           # 工作区约定（同一内容，分别给 Claude Code 和 Cursor/ZCode 读）
├── install.sh                      # 安装到 Claude Code / Cursor / ZCode / .agents 的技能目录
├── adapters/                       # 各 agent 的安装方式与差异
│   ├── claude-code.md
│   ├── cursor.md
│   ├── zcode.md
│   └── generic.md                  # 接入其他 agent 的检查表
├── references/
│   ├── conflict-checklist.md       # 冲突检查 17 项
│   ├── compliance-supplements.md   # 补剂合规包（新增：%DV 与糖醇的标签检查提醒）
│   ├── benefit-mechanism-copy.md   # 2026-12-29 新：功效、作用过程、月份图的写法（大牌详情页式）
│   ├── aplus-qa.md                 # 2026-12-31 新：产品 QA 的选题、关键词、GEO 写法（每次必交）
│   ├── market-research.md          # 2026-12-28 新：写方案前的市场调研，结论存档、下次复用
│   ├── product-context.md          # 2026-10-13 新：产品上下文模板（每个产品一份，放本地工作区）
│   ├── reader-stages-and-hooks.md  # 2026-10-13 新：读者认知阶段、画面与标题分工、钩子矩阵、两个维度的版本
│   ├── edit-sweeps.md              # 2026-10-13 新：逐句七关、换牌测试（含 lockup 规则）、去 AI 腔
│   └── …                           # baseline-rules、listing-images、dosage-form-excipients、brand-profiles/（`_disabled/` 内为停用档案）等
├── scripts/
│   ├── build_md.py                 # 2026-12-28 新：JSON → Markdown（默认交付），并逐张核对 * 与 FDA 声明
│   ├── build_qa.py                 # 2026-12-31 新：QA 的 JSON → Markdown，并查条数、字符数、FDA 声明
│   ├── build_xlsx.py               # 原脚本：JSON → Excel（用户要时才用）
│   └── scan_copy.py                # 原脚本：合规与冲突扫描
└── examples/
    └── 04-示例产出/                 # 两份成品 Excel
```

## 输入

| 输入 | 形态 |
|---|---|
| 产品事实 | A. 标签图；B. 给 ASIN（自动抓 listing）；C. 手动填写；可混用，标签优先 |
| 图片方向表 | `工作区/设计图/图片信息.xlsx`，每张图一行；可缺省，有就优先于通用写法 |
| 对标品牌库 | 文件夹里任意品牌的 markdown 集，可随时更换；可缺省（缺省时用 baseline-rules） |
| 构图 | 设计稿导出的 PNG/JPG；文件名或 1:1 比例用于判断是 A+、品牌故事还是 Listing 副图 |

## 输出

- Markdown（默认）：每张图一个表（位置｜英文文案｜备选｜中文），下面列 FDA 声明、Alt 文本和改图要点；末尾是上传前要确认的
- 产品 QA（默认）：不少于 12 条，每条英文、中文、关键词和字符数；附关键词分布和上传前要确认的
- Excel（用户要时才出，原格式不变）：说明 / 文案总表 / 设计修改清单 / 事实依据，以及用户点名要的附表

## 安装

在项目根目录运行（`{技能目录}` 是本仓库克隆到本地的路径）。不管源文件夹叫什么，装好后的目录名统一是 `amazon-pics-copywriter-cliffe`，与 SKILL.md 的 `name` 一致：

```bash
git clone https://github.com/cliffechen/amazon-pics-copywriter-cliffe.git
bash {技能目录}/install.sh all      # .claude/.cursor/.zcode/.agents 四处都装
bash {技能目录}/install.sh cursor   # 只装 Cursor
bash {技能目录}/install.sh claude --user   # 装到 ~/.claude/skills
pip install openpyxl
```

各 agent 的差异见 `adapters/`。

## 用法

```bash
S={技能目录}/scripts
python3 $S/build_xlsx.py --stamp-only                                   # 时间戳
python3 $S/build_md.py copy.json "工作区/文案输出/{产品}_图片文案_v1.md"    # Markdown（默认交付）
python3 $S/build_qa.py qa_copy.json "工作区/文案输出/{产品}_A+QA文案_v1.md"  # 产品 QA（默认交付）
python3 $S/build_xlsx.py copy.json "B0XXXXXXXX_副图文案_v1.xlsx"         # Excel（用户要时）
python3 $S/scan_copy.py copy.json --forbid "softgel,700 mg" --supplement --listing
```

## 方法来源

`product-context.md`、`reader-stages-and-hooks.md`、`edit-sweeps.md` 三份参考文件的方法改写自 [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills)（MIT）的 `product-marketing`、`ad-creative`、`copy-editing`、`copywriting`，按亚马逊补剂图片文案的规则删改：去掉了 CTA、保证、紧迫感这些在 A+ 里违规的部分，把“降低风险”改成用事实回答买家疑问。未照搬原文。

## 合规边界

本 skill 用于图片文案编写与风险初筛，不构成法律意见。补剂的功效声明、认证徽章、原产地措辞，仍需按 Amazon 类目政策与 FDA/FTC 规定，结合检测报告和实物标签最终确认。
