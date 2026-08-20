# Production Pipeline

Agent 执行「风格文档 + 锚定图 → UI 系统素材 → 成熟 UI 界面」交付任务的操作手册。

核心不是流程自动化，而是一个视觉闭环：

```text
SCOPE LOCK -> UNDERSTAND -> DIVERGE -> VISUAL MASTER -> BUILD -> SEE & REFINE -> DELIVER
(交付等级)   (DESIGN.md)  (方向人审)   (母版人审)              (核心循环)   (最终人审)
```

两条最高技术原则：

> **Generate UI with code. Generate art with image models.**
> **Design by looking at the rendered result, not by reasoning about code.**

## P0 — SCOPE LOCK（先定义“交付”是什么意思）

开始视觉探索前必须填写 `delivery-spec.json`，并在 `brief.md` 明确交付等级：

- `ui-canvas`：用于方向验证、设计原型、可交互视觉样稿；允许轻量 HTML/CSS/JS；
- `production-app`：可构建、可测试、可接入真实后端和发布流水线的前端，不允许用单个静态 HTML 冒充。

两者都要列出 screens、routes、viewports，并选择 `creative_mode`：界面结构主导用 `code-first`，艺术氛围/插画决定成败用 `hybrid`。`production-app` 还必须锁定端到端 flows、normal/loading/empty/error 状态、至少 3 个 `visual_master_screens` 与实际需要的 asset groups。若这些信息不完整，Agent 一次性澄清后停止，不得自行缩小范围。

### 现有产品必须额外锁定 BASELINE

先运行当前实现并在目标视口截图，然后把以下事实写入 `brief.md`：

- 不可改变的功能、流程、路由、状态与数据行为；
- 不可改变的按钮名称、审核 / 合规文案；
- 当前已确认、应优先复用的素材；
- 当前实现的构建命令与已知布局问题；
- 本轮明确允许改变的 UI 范围。

视觉候选必须使用相同内容和功能。不得为了画面平衡增加第二按钮、删除真实状态或发明新的业务入口。

对已经确认的关键空间关系，可在 `delivery-spec.json.visual_rules` 声明 `no-overlap`、`gap`、`edge-alignment`、`within-viewport` 规则。规则只保护明确关系，不承担审美打分。

## P1 — UNDERSTAND（风格蒸馏 → DESIGN.md）

多模态阅读 `brief.md`、`style.md`、`anchors/` 的全部原始内容，产出 **`output/DESIGN.md`**——整个交付唯一的设计中间表示（参照 Google Stitch 开源的 DESIGN.md 模式）：

```markdown
---
colors:
  vermilion: "#A83428"
  paper: "#F4EFE5"
radius:
  medium: 12px
# ……frontmatter 只放机器需要的 tokens
---

# Visual Direction

散文式视觉理由：氛围、构图语言、色彩关系、字体气质、
密度与留白、材质语言、独特母题、明确禁则。
每张锚定图借鉴什么、不复制什么。
```

规则：

- 一个文件，一页以内；不要 5000 token 设计报告，不要拆成多个 YAML/JSON；
- 不过度形式化主观审美——tokens 进 frontmatter，气质用散文；
- DESIGN.md 是内部状态，由 Agent 生成和维护，不要求用户书写；
- 需要用户澄清的问题一次问完。
- 对关键锚定图做最小“转译矩阵”：身份常量、可迁移规律、不应复制的表面元素、来源 / 文化风险；不要只列颜色和物件。
- DESIGN.md 应记录 Composition Contract：代表性页面的主视觉主体、业务锚点、主行动、导航、密度和禁止关系。

**门槛**：DESIGN.md + 锚定图足以指导一个没读过 brief 的设计师开工。

## P2 — DIVERGE（按项目选择媒介）

产出 **3 个概念上真正不同**的方向（构图语言/密度/材质/气质不同，不是换色微调），例如「器物主导 editorial / 现代品牌化 restrained / 东方抽象 graphic」。

发散媒介由 `creative_mode` 决定：

- `code-first`：每个方向用 HTML/CSS/SVG 与占位艺术，适合工具型、信息型、结构主导界面；
- `hybrid`：界面结构仍用代码，但决定构图、材质和氛围的关键艺术可以使用 FAST 档草图，适合品牌型、插画型和美术主导项目；
- 渲染 → `tools/capture-page.mjs` 截图 → contact sheet 并置；
- 三个方向必须是真的视觉概念差异，不能只是同一占位布局换色。

**选择用 pairwise 比较，不用绝对打分**（VLM 绝对分数不稳定，相对偏好可靠——UI2Code^N）：

- A vs B、B vs C、A vs C，维度：锚定图保真、审美质量、独特性、层级、产品适配；
- 给出 winner 与两句理由。

**人审门 1**：用户选定方向（可要求融合）。锚定图、Agent 偏好、历史说明都不能替代选择。选择必须写入 `review.json`：

```powershell
python tools\deliver.py approve --project <name> --stage direction `
  --reviewer <name> --choice "B，融合 C 的材质" --evidence work\directions-contact-sheet.png
```

## P2.5 — VISUAL MASTER（先证明审美，再扩建）

只实现 `visual_master_screens` 指定的至少 3 个代表性页面，使用真实字体、真实内容密度、接近最终的关键艺术和核心组件。纯占位图不能证明艺术主导页面成立。每个母版先明确“主视觉—业务锚点—主行动—导航—留白”的关系，再执行截图闭环并置比较。此阶段禁止提前扩成全量 App。

母版必须覆盖不同压力：品牌入口、操作 / 表单、长内容 / 记录，而不是只选最容易好看的页面。若页面包含 Hero，必须同时评审资产本身和它与标题、按钮、导航在真实视口中的联合构图。

**人审门 2**：用户确认母版的构图、层级、素材关系和核心交互。确认前不得进入 BUILD；确认后记录 3 张以上当前截图（文件哈希会写入 review ledger）：

```powershell
python tools\deliver.py approve --project <name> --stage visual-master `
  --reviewer <name> --evidence work\master-home.png `
  --evidence work\master-flow.png --evidence work\master-records.png
```

## P3 — BUILD（Code + Just-in-time 素材）

以已接受的视觉母版 + winning direction + DESIGN.md + 锚定图构建真实前端。扩建时必须保护母版，禁止为了实现方便创造第二套首页或改掉已确认的交互。

若交付等级为 `production-app`，从此阶段开始使用目标技术栈的真实项目结构；必须有 `package.json`、`src/`、build/test scripts、路由、组件边界和 tests。HTML 效果稿只能作为 DIVERGE 产物，不能继续包装成生产交付。

**媒介分工**：

| Code-first（HTML/CSS/SVG） | ImageGen-only |
|---|---|
| 布局、卡片、按钮、导航、排版、边框、间距、表单、响应式结构 | Hero 艺术、插画、复杂纹理、材质视觉 |
| 简单图标、几何装饰、图表、精确符号 | 摄影感图像、高表现力装饰、品牌母题 |

**素材 Just-in-time 生产**——不预建素材库：

- 界面需要某个素材时才生成（先占位构图，确认位置与尺寸后再出图）；
- 已确认素材优先于重新生成：先裁切、调色、修边、分层，再基于同一母图做变体；只有缺口被证明后才新生成；
- 生产循环：廉价草稿 ×N → contact sheet → 选择 → 高质精修 → 局部编辑收敛；
- 模型选择按 `docs/model-routing.md` 三档路由；风格一致性用 style_id / 多参考（配置记在 DESIGN.md 附注或素材同名 .md）。

涉及传统文化、人物、徽记、宗教与身份资产时，必须记录来源、许可和允许编辑的范围。禁止用无参考生成替代有形制要求的素材，也禁止让图像模型生成 UI 文案、伪文字和产品控件。

JIT 不等于“只交付页面里偶然出现的几张图”。生产 App 必须把实际成立的视觉语言拆成可复用资产组，并证明消费者：至少包括项目真正需要的 brand、icons、art、ornaments、textures、motion 中三组；每组放在 `assets/<group>/`，由 `assets/README.md` 说明用途、变体、来源和被哪些组件使用。禁止为了凑数量生成无消费者的素材。

## P4 — SEE & REFINE（视觉自检循环，质量的真正来源）

每个页面强制循环：

```text
code -> run -> capture-page.mjs 截图（目标视口）
     -> 与 DESIGN.md + 锚定图并置比较
     -> critic：只报告当前最高影响的 1-3 个问题
     -> 局部修改（保护已成立区域） -> 再截图
```

规则：

- Critic 每轮只出 1–3 个问题，禁止 28 条大审查（避免修改风暴破坏已正确部分）；视觉母版和最终轮应使用独立 critic 上下文或不同 Agent（可用时），builder 不得自我批准；
- 不信任设计说明文字，只信任实际截图（Design Theater 结论：>25% 的文字理由与实际 UI 不符）;
- 不只看单个元素是否精致，还要看主体、行动、导航和留白的相互关系。出现遮挡或比例问题时，优先修父级空间分配与弹性区域，不连续堆叠绝对定位补丁；
- 艺术资产必须检查“贴图感”：边缘接缝、背景色温、裁切焦点、纹理连续性和不同视口下的主体完整性。渐变遮罩、背景光晕、轻校色、纹理覆盖和 1–2px 接缝重叠属于正常前端合成手段；
- 局部编辑优先：改目标 DOM 子树/CSS/单个素材，不重写整页；方向本身错误才回 P2；
- 循环直到：核心流程可用、正常/空/加载/错误状态覆盖、目标视口（至少 mobile+desktop）通过、与锚定图气质一致。
- `production-app` 的每个 delivery-spec screen 都必须有真实路由和 capture；浏览器 QA 必须报告 console/page/network errors、横向溢出、关键触控尺寸和页面可达性。只看首页不能代表整套 App 通过。
- 若 delivery-spec 声明了 `visual_rules`，`verify-ui.mjs` 必须全部通过；几何规则通过仍不能替代 Human 的视觉接受。

## P5 — DELIVER（归集与打包）

界面完成后**反向归集**素材系统（此时才知道真正需要什么）：

```text
output/delivery/
|-- DESIGN.md          # 最终版设计系统（tokens + 视觉理由）
|-- delivery-spec.json # 锁定的交付等级、screens、flows、states、viewports
|-- assets/            # 分组后的真实可复用素材 + assets/README.md
|-- ui/                # 可运行代码 + 截图；production-app 含 package/src/tests/qa-report
|-- README.md          # tokens 用法、素材命名、如何追加生产同风格素材
`-- manifest.json      # 机器可读清单（deliver.py collect 生成）
```

最终截图准备好后先停下给用户验收。用户明确接受后记录 delivery 内的逐屏截图：

```powershell
python tools\deliver.py approve --project <name> --stage final --reviewer <name> `
  --evidence ui\screenshots\home-mobile.png `
  --evidence ui\screenshots\flow-mobile.png `
  --evidence ui\screenshots\records-mobile.png
```

再运行 `python tools/deliver.py collect --project <name>`。manifest 分别报告：

- `technical_complete`：范围、源码、测试、浏览器 QA、资产等工程证据是否完整；
- `visual_accepted`：用户是否接受当前截图，且截图哈希是否仍匹配；
- `complete`：两者同时为 true。

`production-app` 的 collect 门会拒绝：少于 3 个 screen、没有 end-to-end flow、缺少四类状态、少于 3 个真实资产组、没有 build/test scripts、没有源码/测试、QA 未通过或任一 screen 缺少声明的截图。

**人审门 3**：对照 brief 核对范围；运行 UI 走查；LOG 记一行实际 API 成本。collect 和 pack 不能替代这一步。

## 成本纪律

1. **Cheap breadth, expensive convergence**：发散用代码与 FAST 档；PREMIUM 档只用于选定内容的精修与关键判断；
2. 图标与精确图形永远走代码/SVG，不烧图像模型；
3. 素材 JIT 生产，不预生成猜测性素材库（避免 80% 浪费）；
4. 局部编辑 > 重生成 > 换方向；
5. 关键 KPI 是 **Cost per Accepted Frontend**，不是单次生成成本——$0.01 的垃圾结果生成 30 次不如 $0.10 一次成功。
