# Production Pipeline

Agent 执行「风格文档 + 锚定图 → UI 系统素材 → 成熟 UI 界面」交付任务的操作手册。

核心不是流程自动化，而是一个视觉闭环：

```text
SCOPE LOCK -> UNDERSTAND -> DIVERGE -> BUILD -> SEE & REFINE -> DELIVER
(交付等级)   (DESIGN.md)  (人审门)         (核心循环)        (人审门)
```

两条最高技术原则：

> **Generate UI with code. Generate art with image models.**
> **Design by looking at the rendered result, not by reasoning about code.**

## P0 — SCOPE LOCK（先定义“交付”是什么意思）

开始视觉探索前必须填写 `delivery-spec.json`，并在 `brief.md` 明确交付等级：

- `ui-canvas`：用于方向验证、设计原型、可交互视觉样稿；允许轻量 HTML/CSS/JS；
- `production-app`：可构建、可测试、可接入真实后端和发布流水线的前端，不允许用单个静态 HTML 冒充。

两者都要列出 screens、routes、viewports；`production-app` 还必须锁定端到端 flows、normal/loading/empty/error 状态与实际需要的 asset groups。若这些信息不完整，Agent 一次性澄清后停止，不得自行缩小范围。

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

**门槛**：DESIGN.md + 锚定图足以指导一个没读过 brief 的设计师开工。

## P2 — DIVERGE（Code-first 发散）

产出 **3 个概念上真正不同**的方向（构图语言/密度/材质/气质不同，不是换色微调），例如「器物主导 editorial / 现代品牌化 restrained / 东方抽象 graphic」。

**用代码发散，不用图像模型**：

- 每个方向 = 一个静态 HTML/CSS/SVG 关键页面草稿（渐变、几何、占位图形代替艺术素材）；
- 渲染 → `tools/capture-page.mjs` 截图 → contact sheet 并置；
- 成本趋零、无限分辨率、草稿即最终媒介（DesignAsCode 路线）。

**选择用 pairwise 比较，不用绝对打分**（VLM 绝对分数不稳定，相对偏好可靠——UI2Code^N）：

- A vs B、B vs C、A vs C，维度：锚定图保真、审美质量、独特性、层级、产品适配；
- 给出 winner 与两句理由。

**人审门 1**：用户选定方向（可要求融合）。

## P3 — BUILD（Code + Just-in-time 素材）

以 winning direction + DESIGN.md + 锚定图构建真实前端。

若交付等级为 `production-app`，从此阶段开始使用目标技术栈的真实项目结构；必须有 `package.json`、`src/`、build/test scripts、路由、组件边界和 tests。HTML 效果稿只能作为 DIVERGE 产物，不能继续包装成生产交付。

**媒介分工**：

| Code-first（HTML/CSS/SVG） | ImageGen-only |
|---|---|
| 布局、卡片、按钮、导航、排版、边框、间距、表单、响应式结构 | Hero 艺术、插画、复杂纹理、材质视觉 |
| 简单图标、几何装饰、图表、精确符号 | 摄影感图像、高表现力装饰、品牌母题 |

**素材 Just-in-time 生产**——不预建素材库：

- 界面需要某个素材时才生成（先占位构图，确认位置与尺寸后再出图）；
- 生产循环：廉价草稿 ×N → contact sheet → 选择 → 高质精修 → 局部编辑收敛；
- 模型选择按 `docs/model-routing.md` 三档路由；风格一致性用 style_id / 多参考（配置记在 DESIGN.md 附注或素材同名 .md）。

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

- Critic 每轮只出 1–3 个问题，禁止 28 条大审查（避免修改风暴破坏已正确部分）；
- 不信任设计说明文字，只信任实际截图（Design Theater 结论：>25% 的文字理由与实际 UI 不符）;
- 局部编辑优先：改目标 DOM 子树/CSS/单个素材，不重写整页；方向本身错误才回 P2；
- 循环直到：核心流程可用、正常/空/加载/错误状态覆盖、目标视口（至少 mobile+desktop）通过、与锚定图气质一致。
- `production-app` 的每个 delivery-spec screen 都必须有真实路由和 capture；浏览器 QA 必须报告 console/page/network errors、横向溢出、关键触控尺寸和页面可达性。只看首页不能代表整套 App 通过。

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

打包后运行 `python tools/deliver.py collect --project <name>`，确认 `complete: true`（这是交付完整性的机器门）。

`production-app` 的 collect 门会拒绝：少于 3 个 screen、没有 end-to-end flow、缺少四类状态、少于 3 个真实资产组、没有 build/test scripts、没有源码/测试、QA 未通过或任一 screen 缺少声明的截图。

**人审门 2**：对照 brief 核对范围；运行 UI 走查；LOG 记一行实际 API 成本。

## 成本纪律

1. **Cheap breadth, expensive convergence**：发散用代码与 FAST 档；PREMIUM 档只用于选定内容的精修与关键判断；
2. 图标与精确图形永远走代码/SVG，不烧图像模型；
3. 素材 JIT 生产，不预生成猜测性素材库（避免 80% 浪费）；
4. 局部编辑 > 重生成 > 换方向；
5. 关键 KPI 是 **Cost per Accepted Frontend**，不是单次生成成本——$0.01 的垃圾结果生成 30 次不如 $0.10 一次成功。
