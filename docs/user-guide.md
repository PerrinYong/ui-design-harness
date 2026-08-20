# 使用手册

从零开始，用本工程完成一次「美术风格文档 + 锚定图 → UI 系统素材 → 成熟 UI 界面」的完整交付。

本手册对应 **Mode A（Agent Harness）**——人直接驱动 Agent。程序化驱动（独立站）见 [执行方式](execution-modes.md) 的 Mode B。

按顺序执行四步：**准备环境 → 准备素材 → 驱动 Agent → 验收交付**。

---

## 1. 准备环境

要求：Python 3.10+、Node.js 18+、git。

```powershell
# 一次性安装工具依赖
python -m pip install -r tools\requirements.txt
npm install --prefix tools
npx --prefix tools playwright install chromium

# 自检（每次开始新交付前建议运行）
python tools\preflight.py
```

`preflight.py` 输出全部 `PASS` 即环境就绪；任何 `FAIL` 行都附带修复命令。

**Agent 要求**：Codex、Claude、ChatGPT 或任何满足以下能力的 Agent——读写文件、看图（多模态）、执行 shell、生成/编辑图像（自带工具或可调用外部 API）。缺少图像生成能力时，Agent 会以占位图形完成界面并列出待生成素材清单，由你用任何工具补图后让它继续。

---

## 2. 准备素材（输入质量决定交付质量）

如果是现有产品的视觉重构，建议先阅读 [从锚定图到成熟 UI](anchor-to-ui-playbook.md)。先运行旧版本并冻结功能、流程、按钮名称与合规文案，再开始方向发散；否则 Agent 很容易用“改变产品”代替“改好 UI”。

创建项目：

```powershell
Copy-Item -Recurse workspace\_template workspace\my-project
```

需要填写两个创作文档、一个交付范围文件和一个图片目录。

### 2.1 `brief.md` — 说清楚做什么

覆盖模板中的六节。质量标准：

| 写法 | 差 | 好 |
|---|---|---|
| Product | "一个电商 App" | "面向茶叶爱好者的高端茶叶订阅小程序，核心动作是每月挑选茶单" |
| Goal | "做几个页面" | "首页、茶单详情、订阅管理 3 个核心页面 + 完整素材系统，移动端优先" |
| Constraints | （空） | "必须用品牌绿 #1B4332；目标微信小程序，避免重前端依赖" |

**Constraints 只写真实存在的限制**。没有就留空——虚构的约束会压缩 Agent 的创作空间。

同时在 Brief 中明确 Delivery Level：方向稿、设计原型选择 `ui-canvas`；用户要求可上线、小程序/App 前端或生产代码时选择 `production-app`。后者必须填写 `delivery-spec.json` 的 screens、routes、flows、states、viewports 与 asset groups，不能用“完整 UI”替代范围锁。两种等级的完成门见 [交付标准](delivery-standard.md)。

现有产品还需要填写：

- **Content and Behavior Lock**：不可改变的功能、流程、路由、按钮名称、合规文案与数据行为；
- **Existing Implementation**：当前代码、运行命令、基线截图、已确认功能和已知布局问题。

### 2.2 `style.md` — 说清楚什么感觉

粘贴你的总体美术风格类型与基调文档。允许主观、模糊、有张力的表达（"温润但不寡淡"是合法输入），Agent 直接做多模态理解，**不需要**你翻译成参数。

五节各自的作用：

- **Art Direction**：风格类型与基调正文（原文粘贴即可）；
- **Visual Baseline**：色彩、构图、密度、材质等真正重要的基线（含品牌常量：logo、色、字体等不可动的东西）；
- **Anchors**：如需要，说明各锚定图借鉴什么、不复制什么；
- **Avoid**：不想看到的方向（俗套、竞品痕迹、文化误用）；
- **Learned Preferences**：留空，交付过程中 Agent 会把你的反复反馈沉淀在这里。
- **Anchor Transfer**：必须保留的身份、可迁移规律、不应照抄的表面元素和风险；
- **Existing Assets and Provenance**：应优先复用的素材、来源与允许编辑范围；
- **Composition Contracts**：主视觉、业务锚点、主行动、导航与留白的关系。

### 2.3 `anchors/` — 给视觉证据

放 2–6 张锚定图。有效的锚定图组合：

- **1–2 张主方向图**：整体氛围最接近理想结果的图（UI 截图、摄影、艺术作品都可以）；
- **1–2 张局部参考**：材质、色彩关系、构图或排版的专项参考；
- **0–1 张反例**：明确不想要的方向（在 README 或 style.md 标注"反例"）。

规则：

- 文件名可读即可（`01-primary-mood.jpg` 优于 `IMG_2039.jpg`）；
- 多图含义可能混淆时，在 `anchors/README.md` 为每张写一行"借鉴什么/不复制什么"；含义显然时可以省略——Agent 能直接看懂图；
- 来源不明的图仅作内部参考，Agent 不会复制其独特表达。

### 2.4 素材质量红线

- 锚定图分辨率 ≥ 1000px 长边（太糊会误导材质与细节判断）；
- 不要放 20 张图——超过 6 张会稀释方向，挑最准的；
- brief 与 style 冲突时（如 brief 要"信息密集"而 style 要"大量留白"），要么自己先裁决，要么保留冲突并注明"由 Agent 提方案"。

---

## 3. 驱动 Agent

在仓库根目录启动 Agent（它会自动读到 `AGENTS.md`）。收费完整交付有三个不可合并的人审点：方向、视觉母版、最终交付。

### 3.1 启动交付（第 1 次输入）

复制这条 Prompt，替换项目名：

> 在 `workspace/my-project` 中按 `docs/pipeline.md` 执行一次完整交付，遵循 `prompts/` 中的三个核心提示。
> UNDERSTAND：读取 `brief.md`、`style.md` 和锚定图，生成单文件 `output/DESIGN.md`（frontmatter tokens + 散文式视觉理由），需要我澄清的问题一次问完。
> DIVERGE：按 `delivery-spec.json.creative_mode` 构建 3 个概念上真正不同的方向；界面主导用 code-first，美术主导可用 hybrid FAST 草图。截图并 contact sheet 并置，pairwise 比较后给出你的偏好与理由，停下等我选择。

Agent 会：先问澄清问题（一次性）→ 产出 DESIGN.md → 给你一张 3 方向并置的 contact sheet + 每个方向的说明。

### 3.2 选择方向（第 2 次输入）

看 contact sheet，用**审美语言**回复，可自由融合：

> 方向 B 最好。保留 B 的构图和留白，吸收 C 的材质感；不要 C 的复杂背景。另外整体再安静一点。

有效反馈的形式是「保留 X / 吸收 Y / 去掉 Z / 整体更 W」；无效反馈是「再好看一点」。

明确选择后，把决定与 contact sheet 写入人审账本，再让 Agent 只做视觉母版：

```powershell
python tools\deliver.py approve --project my-project --stage direction `
  --reviewer Perrin --choice "B，融合 C 的材质" --evidence work\directions.png
python tools\deliver.py prompt --project my-project --phase master
```

### 3.3 验收视觉母版

Agent 只制作 `visual_master_screens` 中的代表性页面并并置展示。确认构图、层级、关键素材和核心交互都成立后记录批准：

```powershell
python tools\deliver.py approve --project my-project --stage visual-master `
  --reviewer Perrin --evidence work\home.png --evidence work\flow.png `
  --evidence work\records.png
python tools\deliver.py prompt --project my-project --phase build
```

此后 Agent 才扩展全部页面、流程、状态和资产系统。母版不满意就继续局部修订，不要提前 BUILD。

### 3.4 中途干预（可选，随时）

任何时候都可以插入局部反馈，Agent 会做 scoped edit 而不是推倒重来：

> 首页 hero 太满，减少装饰密度；品牌强调色出现太频繁，只留给主操作。

如果某类偏好会长期有效，加一句：

> 把"装饰密度偏低"写进 style.md 的 Learned Preferences。

### 3.5 最终验收

Agent 停在交付点后：

> 运行 `output/delivery/` 里的 UI 给我看各视口截图；对照 brief 逐项确认范围；列出你认为仍需我判断的问题。

不满意的项用 3.4 的方式继续局部修订。满意后，记录 delivery 内当前截图并执行 collect：

```powershell
python tools\deliver.py approve --project my-project --stage final --reviewer Perrin `
  --evidence ui\screenshots\home.png --evidence ui\screenshots\flow.png `
  --evidence ui\screenshots\records.png
python tools\deliver.py collect --project my-project
```

只有 `technical_complete` 与 `visual_accepted` 同时为 true，`complete` 才为 true。批准后的证据截图若被修改，哈希校验会让视觉验收失效。

---

## 4. 交付物清单

验收通过后，`workspace/my-project/output/delivery/` 包含：

| 内容 | 说明 |
|---|---|
| `DESIGN.md` | 最终设计系统：tokens（frontmatter）+ 视觉理由（散文），追加生产同风格素材的依据 |
| `assets/` | 从实际 UI 归集的全部素材：SVG / PNG / WebP，含透明版；命名语义化 |
| `ui/` | 可运行前端代码（UI Canvas 本体）+ 各视口截图 |
| `README.md` | tokens 用法、素材清单、如何追加生产同风格素材（含生成配置） |
| `review.json` | 方向、视觉母版、最终验收的证据与哈希快照 |
| `manifest.json` | 机器可读交付清单（页面/截图/素材/校验和） |

可用一条命令校验交付完整性并生成/刷新 manifest（exit 0 = 完整）：

```powershell
python tools\deliver.py collect --project my-project
```

后续追加需求（新页面、新素材）直接在同一 workspace 让 Agent 继续——DESIGN.md 与已有成果保证风格一致性，无需重新走方向选择。

---

## 5. 故障排查

| 症状 | 处理 |
|---|---|
| `preflight.py` 有 FAIL | 按该行给出的修复命令执行后重跑 |
| 截图失败 / 超时 | 确认 dev server 已启动且端口正确；`--wait-for <selector>` 等待关键元素 |
| Agent 方向全部跑偏 | 检查 style.md 是否给了矛盾信号、锚定图是否混入无关图；修正输入后让它重做 DIVERGE（成本极低） |
| 生成素材风格漂移 | 让 Agent 回到 DESIGN.md 修正规则再重生成，不要逐图救火 |
| 修改破坏了已确认区域 | 提醒 Agent 遵守局部编辑纪律；用 git 回滚受损文件 |
| 图像 API 不可用 | 让 Agent 以占位图形完成全部界面并输出「待生成素材清单」（提示词+尺寸+参考），后续补图 |

## 6. 多项目与隐私

- 每个客户/项目一个 `workspace/<project>`，互不干扰；
- `workspace/*`（除 `_template`）默认被 .gitignore 排除——客户素材不会进入本仓库版本控制；需要版本化时在项目目录内单独 `git init`；
- 锚定图与生成素材的许可责任在项目层：来源不明的图不进交付物。
