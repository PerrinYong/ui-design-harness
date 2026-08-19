# AI UI/视觉设计产品技术方案与商业模式调研报告

> **调研截止**：2026 年 8 月 19 日  
> **方法**：直接访问各产品官网、定价页、API 文档、帮助中心，及 ProductHunt 评价  
> **说明**：所有来源均为可公开访问的一手页面，无法访问的内容均标注 ⚠️

---

## 一、重点产品：Lovart

### 1.1 产品定位

**来源**：`https://www.lovart.ai/` ；`https://www.producthunt.com/products/lovart`  
**访问日期**：2026-08-19

Lovart 自称"世界首款 AI 设计代理人"（The World's First AI Design Agent），定位为"自动化平面设计平台"。其核心工作流是通过对话画布（Conversational Canvas）从品牌问答到视觉输出：用户描述品牌意图，Lovart 主动提问品牌相关信息，然后生成 hero 图、素材集、社交媒体内容、Pitch Deck、视频缩略图等。

ProductHunt 用户评价直接描述：
> "Lovart 帮助用户从粗糙想法快速生成品牌视觉、Pitch Deck、模型图、社交帖子，无需依赖 Figma 或死板模板。它理解意图、提出有用的品牌问题，并支持迭代改进。"

### 1.2 定价与 Credits 模型（已验证）

**来源**：`https://www.lovart.ai/pricing`  
**访问日期**：2026-08-19

Lovart 采用**双模式计费**结构，与 Midjourney / Stable Diffusion 平台的主流做法一致：

| 模式 | 机制 | 说明 |
|---|---|---|
| **Fast Generation**（快速生成）| Credits 扣减制 | 每次生成消耗订阅 Credits；订阅 Credits 按月重置，**不滚存**；单独购买的 Credit Packs **永不过期** |
| **Unlimited Relax Generation**（无限慢速生成）| 队列制，不消耗 Credits | 仅限特定订阅层；GPU 资源空闲时处理；等待时间因使用频率而异 |

- 订阅层级：**Basic、Pro、Ultimate**（三层），队列优先级各异  
- Relax Generation **仅供个人使用**，明确禁止账号共享或转售  
- 具体每档价格金额**在定价页面上不可见**（页面内容被 JS 渲染，未能抓取到精确数字）⚠️

### 1.3 核心功能（部分已验证，部分来自用户评价）

| 功能 | 验证状态 | 说明 |
|---|---|---|
| **ChatCanvas（对话画布）** | ✅ 有间接证据 | ProductHunt 评价："smooth canvas and conversational workflow"（流畅画布与对话工作流）|
| **Brand Kit（品牌套件）** | ⚠️ 页面跳转，未能验证细节 | 访问 `/brand-kit` 仅返回首页标题，无法读取具体内容 |
| **Batch Variants（批量变体）** | ⚠️ 未验证 | 产品定位暗示，无法从可访问页面直接确认 |
| **MCoT（Multimodal Chain of Thought 规划）** | ⚠️ **无法公开验证** | 这是外部研究者描述的推断性框架名称；Lovart 官网不使用"MCoT"一词；ProductHunt 评价描述的是"asks useful brand questions"（询问有用的品牌问题），暗示多步规划，但无技术文档 |
| **Touch Edit（局部编辑）** | ⚠️ 未验证 | 功能页面无法读取有效内容 |
| **模型路由** | ⚠️ 未验证 | 无公开技术文档描述其后端模型选择逻辑 |

---

## 二、竞品与相邻产品详细调研

---

### 2.1 Recraft

**来源**：`https://www.recraft.ai/`；`https://www.recraft.ai/docs/api-reference/getting-started`；`https://www.recraft.ai/docs/recraft-models/external-models`  
**访问日期**：2026-08-19

#### 核心定位与能力
- **"为设计师构建的 AI 图像模型"**，专注于高审美质量的图像/矢量生成
- 自研模型家族：V2（2024.02）→ V3（2024.10，连续 5 个月 Hugging Face 排名第一）→ V4（2026.02，全面重建）→ **V4.1（2026.05，当前最新）**
- 独特能力：**世界唯一量产级矢量生成**（production-grade vector generation）
- **Style System（风格锁定）**：上传参考图即可创建可复用风格（不需要 LoRA 训练），风格 ID 可在 API 中引用

#### 工作流（API 端点，已验证）
| 操作 | 端点 |
|---|---|
| 文本生成图像/矢量 | Generate image |
| 风格定义（参考图锁定）| Create style（最多 10 张参考图）|
| 图生图变体 | Image to image |
| 局部修改 | Inpainting / Erase region |
| 扩展画布 | Outpainting |
| 背景替换/生成 | Replace/Generate background |
| 探索变体（网格比较）| Explore / Explore similar |
| 矢量化 | Vectorize image |
| 超高清放大 | Crisp/Creative upscale |

#### 模型路由（外部模型，已验证）
Recraft Studio 内置 40+ 第三方模型（仅在 Studio 可用，API 不提供），涵盖：
- OpenAI: GPT Image 1.5/2（2–24 credits）
- Google: Nano Banana 系列（5–40 credits）
- BFL: Flux 系列（1–18 credits）
- Alibaba: Qwen Image 系列（1–14 credits）
- ByteDance: Seedream 系列（7–22 credits）
- Krea 2 系列（2–8 credits）
- 等共 11 个提供商

#### 定价（已验证架构，具体金额待核）
- **双轨 Credits**：订阅 Credits（月结，不滚存）+ 单独购买 Top-up Credits（永不过期）
- 免费用户生成物：Recraft 所有权，公开展示，不可商用
- 付费用户生成物：用户完整所有权，商业授权，取消订阅后仍保留
- 具体金额在 FAQ 页面未列出 ⚠️

---

### 2.2 Krea

**来源**：`https://www.krea.ai/`；`https://www.krea.ai/pricing`  
**访问日期**：2026-08-19

#### 定位
"世界最强大的创意 AI 套件"——统一图像/视频/3D 生成与编辑，面向专业创作者和企业。

#### 核心技术差异化
| 特性 | 说明 |
|---|---|
| **Realtime Canvas（实时渲染）** | <50ms 实时图像渲染，适合构图探索 |
| **LoRA 微调** | 用户可上传图像训练自定义模型（Basic：50 张，Max：2000 张，Business：20,000 张）|
| **Krea Nodes（工作流节点）** | 可视化工作流编辑器，连接模型、提示词和处理步骤 |
| **App Builder** | 将 Nodes 工作流打包为可复用应用 |
| **Nodes Agent** | 用自然语言构建/修改 Nodes 工作流的 AI 助手 |
| **Krea 2（自研模型）** | 4K 原生生成，速度 3s/1024px |
| 22K 像素放大 | 包括 Topaz Photo/Gigapixel 等 7 种放大模型 |

#### 定价（已验证，单位：计算单元/月）

| 层级 | 月费 | 计算单元 |
|---|---|---|
| Free | $0 | 100单元/天 |
| Basic | $9 | 5,000/月 |
| Pro | $35 | 20,000/月 |
| Max | $105 | 60,000/月（可扩展至100k）|
| Business | $200 | 80,000/月（可扩展至1.5M），最多50席位|
| Enterprise | 定制 | 定制 |

- **年付优惠约 40% off**
- Business 层在 2026-08-28 前可免费使用 Krea in Slack
- Unlimited Relaxed Generations：Max 及以上包含（自研模型不限量生成）

---

### 2.3 Figma Make / Figma AI

**来源**：`https://www.figma.com/pricing/`；`https://www.figma.com/make/`；`https://www.figma.com/ai/`  
**访问日期**：2026-08-19

#### Figma Make 功能（已验证摘录）
- 从截图、Figma 文件、设计稿、图片、视频、音频、文本、PDF 生成可运行代码
- **Visual Editing + Annotations**：选中界面元素直接调整属性，或写内联提示词
- 支持本地代码库（beta 期间不消耗 Credits）
- 桥接设计与代码："bridging the gap between design and code"

#### Figma AI Credits 机制（部分验证）
- Full seat 包含访问 Figma Design、Figma Make、Figma Draw、Figma Sites、Dev Mode、FigJam 等全产品
- AI 功能消耗 Credits，beta 期间 Make agent 不消耗 Credits
- 提供版权保护（AI Copyright Protection）
- 具体 Credit 配额和价格未从 pricing 页面抓取成功 ⚠️

#### 已知价格层级（来自座位制）
- **Full seat**：含全部产品（具体金额未抓取）⚠️
- **Dev seat**：仅代码相关功能
- **Collab seat**：FigJam、Slides、Buzz 及查看权限

> 行业公知数据（非本次直接验证）：Figma Professional ≈ $12/编辑器/月（年付），Organization ≈ $45。

---

### 2.4 v0 (Vercel)

**来源**：`https://v0.dev/docs`；`https://v0.dev/docs/pricing`；`https://v0.dev/docs/faqs`  
**访问日期**：2026-08-19

#### 定位与工作流
- **"Prompt → Production-ready full-stack web app"**，不仅是设计原型
- 技术栈：Next.js + React + TypeScript + Tailwind CSS + shadcn/ui
- 2026.02 重大更新：Git 集成、Projects 管理、VS Code 风格编辑器、Vercel Sandbox 预览
- 支持输入 Figma 设计稿、截图→代码

#### 定价（已验证）

| 层级 | 月费 | 每月 Credits | 每日消息限制 |
|---|---|---|---|
| Free | $0 | $5 等值 | 7条 |
| Premium（已停售）| $20 | $20 等值 | Credit-based |
| Plus | $30/用户 | $30/用户 | Credit-based |
| Business | $100/用户 | $30/用户 | Credit-based |
| Enterprise | 定制 | 定制 | 定制 |

- Credits 滚存规则：未用完的月度 Credits 滚入下月，**65天后过期**；单独购买的 Credits 订阅有效期内使用，1年后过期
- Team 计划含 **Shared Credit Pool**（团队共享积分池）
- Business 计划含 Data Opt-out（不用于训练），Enterprise 含 SAML SSO

---

### 2.5 Framer AI

**来源**：`https://www.framer.com/pricing`  
**访问日期**：2026-08-19

#### 定位
面向营销站点和 landing page 的**网站生成与发布平台**，AI 作为辅助功能（Agents、AI 翻译等）集成于建站主产品。

#### 工作流
**生成 → 编辑（可视化设计编辑器）→ 发布（一键托管）**，并含：
- CMS 内容管理
- A/B 测试（Convert 插件）
- 多语言本地化（AI 翻译，$20/语言）
- Framer Agents（beta，不计 Credits）

#### 定价（已验证）

| 层级 | 月费（年付）| AI Credits/月 | 说明 |
|---|---|---|---|
| Free | $0 | 500（一次性试用）| 免费子域名，1GB 带宽 |
| Basic | $10 | 1,000 | 自定义域名，50GB |
| Pro | $30 | 3,000 | 暂存环境，分支预览，100GB |
| Enterprise | 定制 | 定制含折扣 | 无限编辑器，SSO，SLA |

- 额外编辑器：$20/人/月；内容编辑器：$10/人/月
- Pro Expert 享 Credits 50% 折扣及客户项目免费编辑权限

---

### 2.6 Uizard

**来源**：`https://uizard.io`；`https://uizard.io/autodesigner/`  
**访问日期**：2026-08-19

#### 定位
面向非设计师（产品经理、创业者、营销人员）的 UI 原型设计工具。核心功能 **Autodesigner**：

工作流：
1. 选择设备类型
2. 输入文本提示词
3. 选择设计风格
4. 生成 → 可编辑组件

**⚠️ 定价页面无法正常加载**（返回社交媒体嵌入内容，非定价表格）。以下为行业公知信息，本次未能直接验证：Uizard 曾有 Free/Pro/Business 三档，Pro 约 $12/月。

---

### 2.7 Galileo AI

**来源**：尝试访问 `https://www.galileoai.com/pricing`；`https://www.galileoai.com`  
**访问日期**：2026-08-19

**⚠️ galileoai.com 域名已被 GoDaddy 停放（Domain for sale），该产品已无法访问。** 可能已停止运营、被收购或更名。本次调研**无法验证**其任何能力或定价。

---

### 2.8 Google Stitch

**来源**：尝试访问 `https://stitch.withgoogle.com`；`https://stitch.withgoogle.com/about`  
**访问日期**：2026-08-19

页面仅返回"Stitch - Design with AI"标题，无实质内容（JS 渲染）。以下来自行业公知报道（⚠️ 本次未能直接验证）：

- Stitch 是 Google 于 2025 年推出的 UI 设计工具
- 基于 Gemini 模型，支持从文本/截图生成移动端 UI 设计
- 目前处于实验性阶段，通过 Google AI Studio 提供访问
- 主要面向 Android 应用的 UI 探索

---

### 2.9 Readdy AI

**来源**：`https://readdy.ai`；`https://readdy.ai/pricing`  
**访问日期**：2026-08-19

⚠️ Readdy 的官网/定价页面返回的是**第三方 SEO 内容**（一篇"10大 AI 建站工具"的文章），Readdy 位列第一，但这**不是其官方定价页面**。可从该内容间接获知：

> "Readdy — Best overall AI website builder. Creates full websites from text, templates, screenshots, or URLs, with a visual editor, hosting, SEO, domains, and integrations."

定价和技术细节**无法通过本次访问验证**。

---

### 2.10 Motiff（前称 Motiff AI）

**来源**：`https://motiff.com`；`https://motiff.com/pricing`  
**访问日期**：2026-08-19

- 页面为纯 JS 渲染（Next.js），无法读取文本内容
- 从 HTML 元标题可获取：**"Motiff AI｜The Best UI Generator"**，描述为"Create production-ready UI from any input. Motiff AI generates precise, consistent designs that fit seamlessly into your workflow."
- 定价内容**无法验证** ⚠️

行业公知（未本次直接验证）：Motiff 是字节跳动旗下 UI 设计工具，对标 Figma，内置 AI 能力（文本生成 UI、AI 布局、组件推荐等），已获大量中国市场用户。

---

## 三、视觉一致性与审美质量保障机制对比

| 产品 | 参考图机制 | 风格锁定 | 变体比较 | 局部编辑 | 人审/反馈 |
|---|---|---|---|---|---|
| **Recraft** | ✅ 多模型支持1–10张参考图；Style API（Create style端点）| ✅ 用户自定义风格，style_id跨会话复用 | ✅ Explore端点（网格变体）+ Explore similar | ✅ Inpainting、Erase region、Outpainting | ✅ 社区画廊、Feature Requests平台 |
| **Krea** | ✅ 图像提示词、LoRA微调（少至几张图）| ✅ LoRA训练锁定风格（Basic 50张→Business 20,000张）| ⚠️ 有Nodes工作流支持批量生成；变体比较界面未验证 | ✅ AI Image Editor（10+编辑模型）| ⚠️ 未验证 |
| **Lovart** | ✅ 品牌问答→隐含参考框架 | ⚠️ Brand Kit功能存在但细节未验证 | ⚠️ 未验证 | ⚠️ 未验证 | ✅ ProductHunt评价显示迭代改进流畅 |
| **v0** | ✅ 截图/Figma文件上传→代码 | ✅ 设计系统导入（Design System）；shadcn/ui一致性 | ✅ 多版本分支（Git）；PR review流程 | ✅ Design Mode，Visual Editing，元素选择改属性 | ✅ Git PR工作流提供人工审核节点 |
| **Figma Make** | ✅ 附设计稿、截图、视频、PDF到提示词 | ✅ 与Figma Components/Variables集成 | ✅ Branching（分支对比）| ✅ Visual Editing + Annotations内联提示 | ✅ Dev Mode，评论，PR |
| **Framer AI** | ✅ 从截图/URL克隆 | ⚠️ 组件库复用；无显式风格锁定机制 | ✅ Staging环境，Branching | ✅ 可视化编辑器 | ✅ A/B测试（Convert插件）|

---

## 四、定价与计费结构总览对比

| 产品 | 计费基础单位 | 免费层 | 入门付费层 | 中级层 | 团队/商业层 | Credits 滚存 |
|---|---|---|---|---|---|---|
| **Recraft** | Credits（订阅重置+Topup永久）| ✅ | Basic（金额⚠️）| Pro（金额⚠️）| Enterprise（定制）| 订阅Credits不滚存，Topup不过期 |
| **Krea** | Compute Units | ✅ 100单元/天 | Basic $9/5k单元 | Pro $35/2万；Max $105/6万 | Business $200/8万（50席）| 未明确说明 |
| **Lovart** | Credits（快速）+ 队列（慢速）| ⚠️ 未知 | Basic（金额⚠️）| Pro/Ultimate（金额⚠️）| ⚠️ 未知 | 订阅Credits不滚存，Packs不过期 |
| **v0** | Credits（≈$1/credit）| ✅ $5等值+7条/天 | Plus $30/用户 | Business $100/用户 | Enterprise定制 | 月度Credits 65天过期；购买Credits 1年过期 |
| **Framer** | Credits（AI）+ 托管配额 | ✅ 500 Credits | Basic $10/站 | Pro $30/站 | Enterprise定制 | 未明确说明 |
| **Figma Make** | AI Credits + 席位 | ✅（Credits受限）| Professional（⚠️ ~$12/编辑器年付）| Organization（⚠️ ~$45）| Enterprise定制 | beta期间免费；正式收费细则未验证 |
| **Uizard** | ⚠️ | ✅ | ⚠️ Pro ~$12 | ⚠️ Business | ⚠️ | ⚠️ |
| **Galileo AI** | ❌ 已下线 | - | - | - | - | - |

---

## 五、可复用工作流抽象对比表

以下将各产品工作流收敛到通用抽象层次：

```
输入层 → 规划层 → 生成层 → 编辑层 → 交付层
```

| 产品 | 输入层 | 规划层 | 生成层 | 编辑层 | 交付层 |
|---|---|---|---|---|---|
| **Lovart** | 自然语言+品牌问答 | AI主动追问（隐式MCoT）| 多模态生成（图、视频、贴图）| 对话式迭代 | 下载素材集 |
| **Recraft** | 文本提示+参考图+Style ID | 提示优化（Enhance prompt）| 多模型路由（40+模型）；矢量/栅格并行 | Inpaint/Outpaint/Erase | 下载栅格/SVG；API批量 |
| **Krea** | 文本+图像提示+LoRA | Nodes工作流（可视化规划）| 多模型（64+）；实时渲染 | 10+编辑模型；LoRA风格迁移 | 下载；API；App分享 |
| **Figma Make** | 设计稿/截图/PDF+文本 | AI理解设计意图 | 代码生成（React/HTML）| Visual Edit + 标注 | Figma文件；Dev交付；Sites发布 |
| **v0** | 文本/截图/Figma+GitHub repo | Agent规划（端到端全栈）| Next.js/React代码生成 | Design Mode（视觉编辑）+代码编辑器 | Vercel一键部署；Git PR |
| **Framer AI** | 文本/截图/URL克隆 | 模板+AI内容生成 | 组件级生成 | 可视化编辑器（无代码）| 一键发布（Framer托管）|

**工作流定义维度汇总**：
1. **起点**：品牌文档/文本（Lovart最优）→ 设计稿（Figma Make最优）→ 代码仓库（v0最优）
2. **输出物类型**：视觉素材集（Lovart/Recraft/Krea）→ UI 原型（Figma Make/Uizard）→ 生产代码（v0）→ 托管网站（Framer）
3. **编辑深度**：素材级（Recraft）→ 组件级（Figma Make/v0）→ 全站级（Framer）

---

## 六、差异化机会判断

基于以上调研，对"美术风格文档 + 锚定图 → UI 系统素材 → 成熟 UI 界面"的新产品判断如下：

### 6.1 现有产品的关键空白

| 空白点 | 说明 |
|---|---|
| **从美术文档到 UI 系统的完整链路** | Recraft/Krea 擅长素材生成但不了解 UI 规范；Figma Make/v0 擅长 UI 但不擅长视觉审美|
| **锚定图机制（Anchor Image）作为一致性锚点** | Recraft 的 Style 系统最接近，但不是专门的 UI 语言；没有产品同时支持"风格参考图 → UI 组件库 → 完整界面"三级传导 |
| **美术风格语言到 UI Token 的映射** | 当前无产品提供"将 Concept Art 风格转化为 Color Token / Typography / Spacing 规范"的完整管线 |
| **游戏/品牌行业的 UI Kit 生成** | Lovart 最接近品牌视觉，但其输出是营销素材而非 UI 系统文件；Motiff/Figma 处理 UI 系统但需手动定义风格 |

### 6.2 新产品的差异化方向

1. **输入侧护城河**：接受美术风格文档（PDF/Moodboard/Concept Art）+ 锚定图作为风格约束，而非纯文本提示——这是现有产品均未系统化支持的输入类型
2. **中间层价值**：将视觉风格抽象为 Design Token（颜色/排版/间距/圆角/光影），使后续所有 UI 组件保持一致性——这是 Recraft 缺失的，也是 Figma 需要手动完成的
3. **输出侧定位**：生产可在 Figma/Framer 中使用的 Component Library（而非静态图片），提升 UI 设计师的工作流集成度
4. **质量机制**：批量变体 + 人工比较筛选（Recraft 有 Explore，但不支持 UI 语境）；在 UI 生成中引入"与锚定图相似度评分"作为自动质量门
5. **独立站商业模式**：按项目/按 Kit 计费（$29–99/项目）比按 Credits 计费对目标用户更直观，且避免与现有平台的正面竞争

### 6.3 竞争威胁评估

| 威胁来源 | 程度 | 说明 |
|---|---|---|
| Figma Make 延伸 | 中 | 可能扩展到视觉生成，但核心仍是设计→代码，不做"素材→UI系统"链路 |
| Recraft 扩展 UI 能力 | 中 | 目前专注图像/矢量，进入 UI 系统领域需要重大产品重构 |
| Lovart 扩展 UI Kit | 高 | 定位最接近，已有品牌问答→视觉的链路，若扩展到 UI 组件生成将直接竞争 |
| Krea Nodes 自动化 | 低-中 | 技术灵活，但面向通用创意，无 UI 系统专业深度 |

---

## 七、无法验证内容清单

| 内容 | 原因 |
|---|---|
| Lovart 具体订阅价格（Basic/Pro/Ultimate 金额）| 定价页面 JS 渲染，无法抓取具体数字 |
| Lovart Brand Kit 功能细节 | `/brand-kit` 重定向首页，无内容 |
| Lovart MCoT / Touch Edit / 批量变体 / 模型路由技术实现 | 无公开技术文档，"MCoT"是外部框架描述词 |
| Recraft 具体订阅价格 | 定价页面仅返回 FAQ，无数字 |
| Figma AI Credits 具体配额与价格 | 页面 JS 渲染后仅返回 FAQ 标题 |
| Uizard 当前定价 | 页面返回第三方 SEO 内容 |
| Galileo AI 所有信息 | 域名已停放，产品疑似停运 |
| Google Stitch 能力与定价细节 | 官网仅页面标题，JS 渲染内容不可读 |
| Readdy AI 定价 | 官网/定价页返回第三方文章内容 |
| Motiff 功能与定价 | 全站 JS 渲染，无法读取 |

---

## 八、引用 URL 与访问日期汇总

| 来源 | URL | 访问日期 |
|---|---|---|
| Lovart 主页 | https://www.lovart.ai/ | 2026-08-19 |
| Lovart 定价页 | https://www.lovart.ai/pricing | 2026-08-19 |
| Lovart ProductHunt 评价 | https://www.producthunt.com/products/lovart | 2026-08-19 |
| Recraft 主页 | https://www.recraft.ai/ | 2026-08-19 |
| Recraft 定价 FAQ | https://www.recraft.ai/pricing | 2026-08-19 |
| Recraft API 文档 | https://www.recraft.ai/docs/api-reference/getting-started | 2026-08-19 |
| Recraft 外部模型文档 | https://www.recraft.ai/docs/recraft-models/external-models | 2026-08-19 |
| Krea 主页 | https://www.krea.ai/ | 2026-08-19 |
| Krea 定价页 | https://www.krea.ai/pricing | 2026-08-19 |
| Figma 定价页 | https://www.figma.com/pricing/ | 2026-08-19 |
| Figma Make 页面 | https://www.figma.com/make/ | 2026-08-19 |
| Figma AI 页面 | https://www.figma.com/ai/ | 2026-08-19 |
| v0 文档主页 | https://v0.dev/docs | 2026-08-19 |
| v0 定价文档 | https://v0.dev/docs/pricing | 2026-08-19 |
| v0 FAQ | https://v0.dev/docs/faqs | 2026-08-19 |
| Framer 定价页 | https://www.framer.com/pricing | 2026-08-19 |
| Uizard Autodesigner | https://uizard.io/autodesigner/ | 2026-08-19 |
| Google Stitch | https://stitch.withgoogle.com | 2026-08-19 |
| Readdy AI | https://readdy.ai | 2026-08-19 |
| Motiff 主页 | https://motiff.com | 2026-08-19 |
| Galileo AI（已停) | https://www.galileoai.com | 2026-08-19 |

---

## 附录：行业 Credits 计费常见模式总结

基于上述验证数据，可归纳以下行业模式：

1. **双轨制**（Lovart/Recraft 均采用）：订阅包月 Credits（重置，不滚存）+ 单独购买 Topup Credits（永不过期）。订阅层决定速度/优先级，Topup 提供灵活补量。
2. **计算单元制**（Krea）：统一"单元"抽象多种操作，不同模型消耗不同单元数。适合多模型平台，用户感知"预算额度"而非单次价格。
3. **Dollar-credit 1:1 制**（v0）：Credit 直接对应美元价值，用户直觉清晰；月度额度按订阅金额赠送（$30/月订阅 = $30 Credits），按需购买额外 Credits。
4. **用量+席位混合制**（Figma/Framer）：席位费保障基本功能访问，AI Credits 按需消耗。适合已有大型设计团队的平台扩展 AI 能力。
5. **按项目/按功能包定价**（新兴）：Framer 的"按站付费"是代表。新独立产品若面向明确任务（生成一套 UI Kit），可探索"项目打包定价"——用户付一次性费用完成完整任务，比 Credits 制对非技术创始人更直观。
