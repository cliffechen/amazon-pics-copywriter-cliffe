---
name: amazon-pics-copywriter-cliffe
description: 亚马逊图片文案编写（A+、品牌故事、listing主副图）：当用户给出设计稿构图（PNG/JPG，图中文字为占位符），并给出标签图、ASIN 或手动产品信息、可选《图片信息.xlsx》方向表和对标品牌文案库，要求逐个文字位写英文文案、写 A+ QA 或审图时使用。链路：定事实 → 市场调研 → 看图列文字位 → 出逐图方案 → 用户确认 → 写 → 验证 → 交付图片文案和产品 QA 两份 Markdown（要 Excel 时才出，可多版）。适配 Claude Code、Cursor、ZCode 及其他能读写文件、看图、跑 Python 的 agent。
---

# 亚马逊图片文案（A+ / Brand Story / Listing 主副图）

把设计稿里的**每一个文字位**替换成以产品事实为依据的英文文案，交出一份美工能直接复制的 Markdown。支持三类图：A+ 模块图、品牌故事图、listing 图库的主图/副图。默认：美国站、英文文案＋中文释义、**每次交付两份 Markdown：图片文案＋产品 QA**（用户 2026-12-28、2026-12-31；要 Excel 或 Word 时才出）。

不同 agent 的工具名不同，先读 `adapters/` 里对应的一份。

## 铁律

1. **先读 → 出 plan → 停下等用户确认 → 才写。** plan 回合只交《逐图方案》和对话摘要，不写正式文案。用户在选择题里做完决定即视为确认；若 plan 被要求修改，改完再确认一次。
2. **构图里的所有文字都是占位符**，包括品牌名、Logo、数字、徽章、Supplement Facts。不能把占位符当事实。
3. **事实只来自两处：** 产品事实底座（标签图、ASIN抓取或用户手动提供）＋用户在对话中确认的补充。通用科普若被采用，必须标注"非listing"并限定措辞。
4. **对标库只借结构与方法，不照抄原句。**
5. **上图的字和改图要求分开写。** 指令、提醒、页面角色标签一律不得写进文案——"KEEP Muscle & Immune" 被当成标题上图，就是混写的后果。

## 输入

检查当前文件夹和对话，识别四类输入；缺哪类就问哪类。文件夹约定见 `CLAUDE.md`：`工作区/产品事实/` 放标签图，`工作区/设计图/` 放构图和方向表，交付放 `工作区/文案输出/`。

| 输入 | 形态 | 处理 |
|---|---|---|
| 产品事实 | A. 标签图（`工作区/产品事实/` 或贴在对话里）；B. ASIN；C. 用户手动粘贴；可混用，标签优先 | 见「第1步」 |
| **图片方向表** | `工作区/设计图/图片信息.xlsx`：每张图一行，写着用户想让这张图讲什么、什么风格、A+ 用什么模块 | **有就必读**，见「第3步」。没有就在 plan 里说明，按通用写法定方向 |
| 对标品牌库 | 文件夹里一组 markdown（任意品牌，可随时更换）；可缺省 | 读 `references/library-digest-guide.md` 提炼"规则卡"；没有库时用 `references/baseline-rules.md` |
| 构图 | 设计稿导出的 PNG/JPG | 先按第0步判断图片类型，再逐张查看，列出每个文字位 |

用户只给设计链接、没有图片时，请用户导出 PNG/JPG 放进 `工作区/设计图/`。

## 流程

### 第0步：判断图片类型

用文件名和像素比例判断，在 plan 里写明：

| 类型 | 线索 | 规则来源 |
|---|---|---|
| A+ 模块图 | 4:3、1464×600 等横图；文件名含 A+/连图 | 基线规则＋`references/aplus-specs.md` |
| 品牌故事 | 1464×625 背景、362×453 卡片；文件名含品牌故事/轮播 | 同上 |
| Listing 副图 | 1:1 正方形（1600×1600、2000×2000）；文件名含副图/主图/listing | `references/listing-images.md`（写法与 A+ 不同：每张独立、字更少、数字前置、标签放最后） |
| 主图 | 用户提到主图但没有文件；或第 1 张为纯白底产品图 | 不写文案；plan 里确认"主图为纯白底产品图" |

同一批文件可能混有多类，分别套规则；交付时副图和 A+ 合并在同一份 Markdown 里，按类型分大标题。

### 第1步：建立产品事实底座

**标签图模式**（优先）：读 `工作区/产品事实/` 里的标签图，或对话里贴的标签图，逐字抄出 Supplement Facts、份数、用法、Other Ingredients、过敏原和认证字样；看不清的放大再看，仍不确定就问。标签自己写错的地方（例如剂型前后不一）记进待确认，不替它改。检测报告、证书也从这个文件夹读，没有就不写对应的认证。

**ASIN 模式**
- `web_fetch https://www.amazon.com/dp/{ASIN}`。结果过大时会存成文件，用 Grep `-o` 抽取（长行会被省略，必须用 `-o`）：
  - 标题：`productTitle` 附近，或 `<p tabindex="0">` 行
  - 五点：`a-list-item[^>]*>[^<]{30,2000}`
  - 详情：品牌、制造商、首次上架日期、尺寸、粒数、口味等
  - 品牌与店铺：`Visit the .* Store` / `访问 .* 品牌旗舰店`，以及店铺链接 slug（可能是品牌 slogan 线索）
  - 现有 A+/品牌故事：`aplus-media-library-service-media` 与相邻 `alt="..."`
  - **同品牌兄弟款标题**：页面里 `alt="{品牌} ..."` 的推荐位——用来识别构图是否借用了兄弟款素材（剂量、剂型不同）
- 页面常被本地化成中文（加 `?language=en_US` 也未必有效）。中文时照常抽取并回译，在 plan 和交付物里**明确标注"由中文页面回译，上线前以英文后台核对"**；或请用户贴英文五点。
- 抓取失败：告诉用户，转手动模式。不要用 curl/python 绕过。

**手动模式**：把 `references/manual-facts-template.md` 的填空项发给用户（或直接接收用户粘贴的内容），缺失的关键项（剂量/规格/份数/剂型/认证依据）列入 plan 的待确认项。

每条事实编号 F01、F02…，记录出处（listing标题/要点N/详情/标签图/用户确认+日期/通用科普）。设计稿里的 Supplement Facts 页、瓶身渲染也是占位符，不能记为"标签图"；只有用户确认"这张就是实物标签"时才可以，出处记为“设计稿图 N（用户指定）”。

**剂型与辅料事实**：有标签图（或用户贴了 Other Ingredients）时，单独记一条：剂型、Serving size、外壳/基质、全部 Other Ingredients 原文、Vegetarian/Vegan 等标签字样。剂型按 `references/dosage-form-excipients.md` 识别；用户在对话里明确说的剂型优先。标签与 listing 的辅料或剂型不一致时进冲突表，以标签为准。设计稿是从另一剂型改过来的（软胶囊 → 软糖等）时，逐页查残留的剂型字样和视觉（见冲突清单第 3、15 项）。

**成分机理事实**（补剂类）：识别主成分和有功效作用的辅助成分，先查 `references/ingredients/{成分}.md` 有没有档案；有且未过期就沿用，没有就按 `references/ingredient-research.md` 的调研清单查（剂量口径、来源与缺口、作用、年龄、允许/拦截的功效方向、原料风险、顾客疑虑）。这类事实接着编号，来源标"通用科普（非 listing）"或"研究（非本品）"并附出处方向，只保留定性结论。

**产品上下文**：先找 `工作区/00-产品上下文/{产品代号或 ASIN}.md`。有就读它，并把本次新拿到的评论、关键词数据、用户新说的策略补进去；没有就按 `references/product-context.md` 的模板建一份（人群与任务、反对意见 O 编号、换牌动因、买家语言、敏感功效词），在 plan 里给用户看摘要。评论和竞品差评转述成“说法 + 频次”，记为 E 编号，和 F 编号放同一张事实表：E 只支撑角度和用词，不支撑功效或数字（`references/reader-stages-and-hooks.md` §4）。这份文件含经营策略，只放本地工作区。

### 第1b步：市场调研（写方案之前）

按 `references/market-research.md` 查核心词、对手、差评、人群和卖点排序，成分功效的依据按 `references/ingredient-research.md` 查。先看产品上下文：里面的市场数据在 90 天内就直接用，不重复查、不重复扣数据工具的次数。结果写成 `工作区/文案输出/{产品}_调研结论_v{n}_{YYYYMMDD}.md`，并把以后还用得上的结论存进产品上下文。用户说不用调研，或没有数据工具时，写明哪些判断是假设。

### 第2步：读对标库 → 规则卡

按 `references/library-digest-guide.md` 读库，产出 ≤12 条的规则卡（每条注明来自哪个文件）。规则卡在 plan 里展示给用户。

品牌有启用中的档案（`references/brand-profiles/{品牌}.md`）时先读；`references/brand-profiles/_disabled/` 里的是已停用档案（目前有 ZAB），不读、不套用，按没有档案处理：语气跟用户给的方向、规则卡和图片本身的风格走，用户明确说要恢复才启用。有启用中的档案时：语气、签名句式和已确认的品牌承诺以档案为准；合规仍以 `compliance-supplements.md` 为准，事实仍以事实底座为准。规则卡和档案冲突时，在 plan 里说明取舍。

### 第3步：读方向表和构图 → 文字位清单

**先读图片方向表**（`工作区/设计图/图片信息.xlsx`，用 openpyxl 读全部 sheet；Windows 命令前加 `PYTHONUTF8=1`）。每一行对应一张图，把用户的要求原样记进那张图的任务卡；文件名和表里的序号对不上时列出来，不猜。

**谁说了算，从高到低：** ① 标签事实和合规 → ② 用户的图片方向 → ③ 图片本身的版式、画面和风格 → ④ 本技能的通用写法（叙事顺序、每张图的分工、功效图数量、标题写法）。方向和事实或合规冲突时（例如要写“第一名”“比别人多”），不照写也不忽略：在方案里给出最接近、又能写的版本，说明为什么改。

**构图**：逐张查看图片，记录：图号、文件名、每个文字位（位置、行数、字重/颜色/斜体等样式、原占位文字）、画面元素（人物、产品、食物、图标、徽章、他牌素材）。识别连图（跨图延续的标题或产品）。

每张图另记一句“画面已经在说什么”（人物在做什么、图上已有的数字、图标、表格）。第 5 步写标题时写画面没说的那一半，不给图配字幕（`references/reader-stages-and-hooks.md` §3）。

同时识别**品牌调性位**：用户要求写品牌调性/腔调，或文件名含品牌调性、品牌标语、slogan、tagline、品牌宣言等语义，或占位文字本身要求写调性。触发条件详见 `references/brand-voice.md`。

### 第4步：输出 plan（逐图方案，然后停下）

plan 包含：
1. **事实底座**：F编号清单＋来源说明（含中文回译提示）。
2. **规则卡摘要**（来自对标库或基线规则）。
3. **买家与主线**（按 `references/conversion-copy.md` 和 `references/reader-stages-and-hooks.md`）：2–4 类买家各自“已经相信 / 还在怀疑”什么，各处在哪个认知阶段（由主搜索词和广告策略判断，哪类是主流量）；产品上下文里的反对意见 O1…… 各由哪张图回答；整组的品类张力（一句话主线）；有价格优势时怎么在不写钱的前提下讲出来。用户要时附钩子矩阵（人群 × 动机 × 写法，每行带证据编号）。
4. **逐图任务卡**：每张图回答哪类买家的哪个怀疑 → 主标题方向 → 关键数字（对象/单位/份量）→ 与上一张、下一张怎么分工，不重复；品牌调性位单独标出。副图、A+、轮播按 `conversion-copy.md` §7 分工，A+ 不重复副图的句子，但分点讲的功效要和副图好处清单的个数、顺序一一对应。**哪几张图写功效，按图片方向表定**：表里要讲好处的图都写，每张都配 \* 和 FDA 声明；没有方向表时，副图按 `references/listing-images.md`「整组副图的写法」放，A+ 按 `references/aplus-specs.md`「整组 A+ 的写法」放。每张图先写“用户的要求”，再写方案、不能写的和改图要点；另列两栏：画面负责说什么 / 标题负责说什么。列一行写明四个问题（为什么要吃、有什么好处、原理、为什么买你家）各由哪张图回答（`benefit-mechanism-copy.md` §0）。
5. **冲突表**：按 `references/conflict-checklist.md` 逐项检查构图 vs 事实，列出问题与默认处理。另查内部指令上图、跨页自相矛盾。
6. **合规方式**：识别品类；补剂/保健品启用 `references/compliance-supplements.md`；其他品类按基线规则＋品类常识，必要时提醒用户核对类目政策。
7. **成分链路与功效方向**（补剂类）：每个主成分一条链路 `缺口 → 作用 → 年龄 → 生活结果`（带 F 编号）；本产品 allowed / blocked 功效方向；多成分时各成分的分工。（见 `references/ingredient-research.md`）
8. **附表（默认都不写，用户点名才写）**（用户 2026-12-28）：「营销话术」16 条成分链路式损失厌恶（`references/persuasion-psychology.md`）；「成分科普」约 6–7 个 ELI5 主题（`references/ingredient-eli5.md`）；「辅料与剂型」按剂型从外壳/基质、辅料清单、辅料用途三个角度各写一版 headline + subheadline + 支撑卖点（`references/dosage-form-excipients.md`）。plan 里不用逐个问要不要。剂型和依据仍要写进事实底座。
9. **交付格式**（默认出图片文案和产品 QA 两份 Markdown，不用问；QA 在 plan 里只列拟写的题目，按 `references/aplus-qa.md` §2 选）与**每个文字位写几版**：默认 1 版＋备选一句。用户要多版时按两个维度给（用户 2026-10-13）：读者版本 A / B / C（每版是整组图的一个假设，写明写给谁、哪版是主版本——同一 ASIN 的图所有访客看到的都一样，不能按搜索词分图）；功效档位（先定本产品的敏感功效词，标准档里含敏感词的文字位另给一行 `【A·保守】`）。每版都进交付文件，写法见 `references/reader-stages-and-hooks.md` §6。
10. **AskUserQuestion 选择题**（≤4题，推荐项放第一个；没有选择题工具的 agent 用编号选项列在对话里）：常见题目——品牌名写法、某张图的叙事角度、listing未覆盖的徽章/认证是否有证据。

图多或有方向表时，把 plan 写成 `工作区/文案输出/{产品}_逐图方案_v{n}_{YYYYMMDD}.md`，对话里只给摘要和要用户定的事。

然后**停止**，等用户确认。

### 第5步：写文案

逐文字位写：新英文文案、备选一句、中文释义、事实编号、合规/设计备注。要点：
- 先过 `references/conversion-copy.md` 的四个测试（换成分 / 主语 / 张力 / 场景）：合规只限制功效，不限制情绪；删掉功效词的地方要用处境、生活时刻、反差或数字换算补回说服力。不写钱字（pay、afford、price…），不贬低竞品，也不拿自家其他剂型做反例。
- **标题短，正文讲明白**（用户 2026-12-31）：标题和好处清单用短句；正文用 1–2 句完整的解释句，顺序是“是什么 → 做什么 → 有什么好处”，术语当场解释，不打比方、不讲故事。整组要答清四个问题：为什么要吃、对我有什么好处、原理是什么、为什么买你家。成分有不同来源或类型时，讲清区别和本品是哪一种。产品优势图每个框写“事实 + 有什么不同”；没有直接比较的依据不写“更好”，不点名别的品牌。人物图场景交给画面，不用 You 开头。讲坚持服用的时间线图，标签一律写 PHASE 1、PHASE 2、PHASE 3，不写月、周、天（用户 2026-12-31）。副图 1 的标题按“Support Your + 三件具体的事 + with [Ingredient]”写，默认给 5 版，可以 3 行，见 `references/listing-images.md`（用户 2026-12-31）。作用过程图的标题例外，写成三个节点的总览句，可以 3–4 行；“Studies show”只放备选（用户 2026-12-31）。见 `references/benefit-mechanism-copy.md`。
- 标题写画面没说的那一半；写法按读者的认知阶段选（有据数字、痛点＋结果、状态变化、感受等，见 `references/reader-stages-and-hooks.md` §1–3）。每条反对意见至少在一张图上用事实回答，弱项如实写（含量只占每日参考值的 31%，就把 31% 写上）。
- 去 AI 腔（`references/edit-sweeps.md` §3）：不写否定对比（Not X, Y）、否定清单、自问自答、铺垫句、套话，标题里不用破折号；三连短句一张图最多一处。两行 lockup 可以是两个短句，但必须过换牌测试：带本品特有的词或数字，或在该行写 `swap_ok` 理由（用户 2026-10-13）。
- 事实不够就写 `[NEED: 缺什么]` 并列入待确认，不编。标签上没有服用说明时，不写 with breakfast 这类场景；评论里提到但没人确认的产品细节不上图。
- 多版时：`meta.versions` 写读者版本，`meta.claims.sensitive` 写敏感功效词，`meta.swap_terms` 写本品特有词；含敏感词的文字位加 `【A·保守】` 行。
- 字数参考占位原文。品牌故事保持同样行数、相近字符数；副图和 A+ 为了讲明白可以增减行数、加小标题或小字（用户 2027-01-02），改动写进改图要点。超出时给更短的备选或注明可折行。
- 标注约定：`**…**` 加粗，`*…*` 红色/强调斜体，句尾单独 `*` 为功能声明星号；单元格内换行即排版换行。
- 需要新增的文字位（FDA 声明、可选小标签、可选徽章）标【新增】或【可选新增】。
- 同时给每张 A+ 图写 alt 文本（≤100 字符），品牌故事按需；listing 副图没有 alt 字段，不写。
- A+ 另按 `references/aplus-specs.md`「整组 A+ 的写法」（用户 2027-01-02）：标题直接说内容，正文用完整的解释句，功效和顺序跟副图一致但换一种讲法，写完和副图逐句比对去掉重复，人物轮播每张第一句讲事实、第二句落到功效。
- listing 副图另按 `references/listing-images.md`，整组风格和每张的写法照其中「整组副图的写法」（用户 2027-01-02）：每张只做一件事，标题直接说内容，分点写成“小标题 + 完整的一句话”，FAQ 先答 Yes 或 No 再讲原因。另外每张独立成立、大标题 ≤2 行 ≤45 字符、FDA 声明按图放、对照列按属性限定。
- 品牌调性位按 `references/brand-voice.md` 写：洞察式品牌宣言，两拍、不写数字/规格/认证、不复述前面图的事实；该图的 alt 也只写品牌＋产品＋情绪主张。JSON 里给这些行（含该图 ALT 行）加 `"voice": "brand"`。
- plan 确定的功效方向写进 `meta.claims`（`allowed` / `blocked`）。用户要了附表时：营销话术写进 JSON 的 `marketing` 数组，成分科普写进 `explainers` 数组，写法按上面两份参考文件；辅料与剂型写进 `excipients`（`form` / `source` / `items`），只写标签上真实出现的辅料，不写 no fillers、吸收提升；vegan、free-from 类需标签或供应商依据。成品效果以用户认可的 B0XXXXXXXX v5 为准（见 `references/ingredients/urolithin-a.md`）。
- 设计层面的问题（换Logo、换瓶身、他牌素材、标签重做、播放按钮等）写进 JSON 的 `issues`（带 `group`，交付时会列在那张图的“改图”里），不混在文案里。
- `copy` 字段只放上图的字，任何"删除/保留/替换/KEEP/Optional"类指令都放 `issues`。

### 第5b步：写产品 QA（每次都写）

图片文案定稿后，按 `references/aplus-qa.md` 写不少于 12 条 QA（主推 10 条，分两个模块；备用 2 条），只写副图的批次也写。事实、功效说法和数字沿用图片文案；反对意见、低星评论和关键词直接用第 1、1b 步查到的，不重复查。用户单独要 QA 时，只做事实底座、关键词和这一步。

### 第6步：生成交付物

先取本批交付的生成时间戳（12 小时制，如 `20261001_PM1030`），所有产物共用它：

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/build_xlsx.py --stamp-only
```

（`${CLAUDE_SKILL_DIR}` 在 Claude Code、ZCode 会自动替换；其他 agent 换成本 SKILL.md 所在目录的绝对路径。）

把全部内容写成 JSON（结构见 `scripts/build_xlsx.py` 顶部注释），存为 `工作区/05-输出/{产品}_图片文案_v{n}_{时间戳}_copy.json`，然后：

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/build_md.py copy.json "工作区/文案输出/{产品}_图片文案_v{n}_{时间戳}.md"
python3 ${CLAUDE_SKILL_DIR}/scripts/build_qa.py qa_copy.json "工作区/文案输出/{产品}_A+QA文案_v{n}_{时间戳}.md"
python3 ${CLAUDE_SKILL_DIR}/scripts/build_xlsx.py copy.json "工作区/文案输出/{产品}_{类型}_v{n}_{时间戳}.xlsx"  # 用户要 Excel 时才跑
```

文件名没带日期或时间戳时脚本会自动补上，以脚本打印的 `saved …` 路径为准。

**Markdown 的样子**：开头是定下来的事和 FDA 声明原文；每张图一个表（位置｜英文文案｜备选｜中文），下面列 FDA 声明是保留还是新增、A+ 的 Alt 文本、改图要点；最后是其他要改的、上传前要确认的。写 JSON 时要配合它：

- `group` 写成 `副图 1｜这张图讲什么`、`M-1｜…`，和用户的文件名或方向表序号对得上。
- 每张带 `*` 的图单独给一行 FDA 声明，`placeholder` 写 `（无）` 表示要新增，写 `（图上已有）` 表示保留。
- 成分表这类逐字照抄的内容用 `"kind": "label"`。
- `note` 只写美工要看的话；事实编号、检查过程留在 JSON 里，不印进 Markdown（要看时加 `--records`）。
- `meta.decisions` 只写用户定下来的事，不放调研摘要。

`build_md.py` 会逐张核对：有 `*` 却没有 FDA 声明、有声明却没有 `*`、Alt 超过 100 字符，都会 FLAG。

QA 单独存一份 JSON（`{产品}_A+QA文案_v{n}_{时间戳}_copy.json`，结构见 `references/aplus-qa.md` §6）；`build_qa.py` 会查条数、字符数、问答成对和 FDA 声明。

Excel 的 sheet：说明 / 文案总表（含 LEN 字符数、差值公式）/ 营销话术（有 `marketing` 时）/ 成分科普（有 `explainers` 时）/ 辅料与剂型（有 `excipients` 时）/ 钩子矩阵（有 `hooks` 时）/ 检查记录（有 `sweeps` 时）/ 设计修改清单 / 事实依据。文件名格式 `{ASIN}_{类型}_v{n}_{YYYYMMDD}_{AM|PM}{hhmm}.xlsx`，如 `B0XXXXXXXX_A+高级轮播文案_v1_20261001_PM1030.xlsx`。用户要 Word 时，用同一份 JSON 转换（先读 docx skill），文件名带同一个时间戳。

### 第7步：验证（必须）

跑脚本之前先按 `references/edit-sweeps.md` 逐句过七关（清楚、语气、所以呢、凭什么信、够不够具体、情绪、顾虑）和换牌测试，再以最挑剔的那类买家通读一遍；改掉的句子写进 JSON 的 `sweeps`。脚本只查得出句式，查不出“所以呢”和“凭什么信”。

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/scan_copy.py copy.json --forbid "1000mg,softgel,旧品牌名" [--supplement] [--listing]
```
- 图片文案和 QA 两份 JSON 都要跑；QA 那份不加 `--listing`。再对一遍两份文件：含量、用法、见效时间、功效说法不能打架。
- `--forbid` 填本次冲突表里"不应再出现"的词（错误剂量、错误剂型、占位品牌名、对标品牌名等）；有阶段图时，图片文案那份再加 `MONTH 1,MONTH 2,MONTH 3,month by month`。
- 检查：禁用词、alt 超长、带星号功效句是否有 FDA 声明行、比占位原文长太多的字段；`voice: brand` 行若含数字/规格/认证词或与其他行有 4 词以上重复则 FLAG；所有行检查 A+ 政策词（价格/促销、buy now、now/new/limited、reviews/stars、guarantee/refund、best-selling/#1），命中即 FLAG；`marketing` 行另查恐吓措辞（FLAG）、A+ 行未填 `[N]`（FLAG）、站外行未填 `[N]`（WARN）、损失厌恶行缺反读（WARN）；`explainers` 行做同样的禁用词/恐吓/A+ 政策词检查；任何行出现 `meta.claims.blocked` 里的功效方向即 FLAG（没设 `meta.claims` 时 WARN）；`--listing` 另查残留中文占位（FLAG）和过长标题（WARN）。
- 出了 Excel 时才做公式重算：先复制到 `/tmp` 再跑 xlsx skill 的 `recalc.py`（挂载目录下 LibreOffice 容易超时），确认 `total_errors: 0` 后复制回去。不要在同一条 bash 命令里 `pkill -f soffice`（会杀掉自身）。
- 句式与档位（`references/edit-sweeps.md` §6）：自问自答、套话、否定清单、未解决的 `[NEED:`、lockup 两短句没过换牌测试、保守行出现敏感功效词，均 FLAG；否定对比每处 WARN，同一读者版本超过一句 FLAG；三连短句、短文案里的破折号、标题没有本品特有词为 WARN。

### 第8步：交付

**图片文案和产品 QA 两份 Markdown 都生成了才算跑完**（用户明确说不要 QA 时除外）。给出两份文件链接＋简短总结：叙事主线一句话、最关键的必改项（通常是标签/剂量/他牌素材）、仍待用户确认的事项。不长篇复述表格内容。接下来由美工改图；改好后用 `amazon-preupload-check` 做上传前检查，它默认会拦的功效方向里有本产品要写的，先告诉用户要放开哪几个。

本次如果调研了新成分（或复核了旧档案），按 `references/ingredients/_template.md` 存档或更新，只存用户在 plan 里确认过的结论，并告诉用户存了哪份档案。

## 参考文件

- `references/baseline-rules.md`：无对标库时的写作基线
- `references/library-digest-guide.md`：如何从任意品牌 md 集提炼规则卡
- `references/conflict-checklist.md`：构图 vs 事实的冲突检查项（17 项）
- `references/compliance-supplements.md`：补剂合规包（美国站）
- `references/aplus-specs.md`：整组 A+ 的写法、A+ / 品牌故事模块规格与 alt 文本
- `references/manual-facts-template.md`：手动事实填空模板
- `references/listing-images.md`：listing 主图/副图规格与写法差异
- `references/conversion-copy.md`：让文案有购买冲动——买家阶段地图、品类张力、价格优势的写法、对比的边界、副图/A+/轮播分工
- `references/product-context.md`：产品上下文（每个产品一份，放本地工作区）——人群与任务、反对意见、换牌动因、买家语言、敏感功效词
- `references/reader-stages-and-hooks.md`：读者认知阶段与写法、画面和标题的分工、证据表、钩子矩阵、两个维度的版本（读者 × 功效档位）
- `references/edit-sweeps.md`：写完后的逐句检查——七关、换牌测试（含 lockup 规则）、去 AI 腔、`[NEED:]`、检查记录
- `references/brand-voice.md`：品牌调性位的洞察式品牌宣言写法、触发条件与禁区
- `references/brand-profiles/`：品牌语气档案（每个品牌一份 `{品牌}.md`）；写该品牌任何模块前先读。`_disabled/` 子目录里的已停用，不读；恢复时把文件移回上一级
- `references/persuasion-psychology.md`：营销话术 sheet——默认成分链路式损失厌恶；按需原理、A+ 红线与站外诚实要求
- `references/benefit-mechanism-copy.md`：功效、作用过程、含量、类型对比、阶段图（Phase 1、2、3）的图上写法（标题短，正文讲明白；四个问题）
- `references/aplus-qa.md`：产品 QA——选题、关键词、GEO 写法、合规、JSON 结构（每次必交）
- `references/ingredient-eli5.md`：成分科普 sheet 的 ELI5 写法、主题顺序与合规
- `references/dosage-form-excipients.md`：辅料与剂型 sheet——剂型识别、各剂型辅料角色、三个角度与证据红线
- `references/market-research.md`：写方案前的市场调研——查什么、用什么工具、怎么存档复用
- `references/ingredient-research.md`：遇到任何新成分的调研方法论（不含具体成分结论）
- `references/ingredients/`：成分档案（每个成分一份，按需读取；`_template.md` 为存档模板）
- `adapters/`：Claude Code、Cursor、ZCode 及通用 agent 的工具对照与安装方式
