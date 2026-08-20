# UI Design Harness

一个 Agent-first 的 UI 设计生产引擎：从**美术风格类型与基调文档 + 锚定图**出发，产出**完整的 UI 系统素材**和**成熟的 UI 界面**。

它保持极简内核——不管理 Agent、不把审美转换成 Schema——只为 Codex、Claude、ChatGPT 等多模态 Agent 提供：

```text
Context + Tools + Workspace （+ 收费交付时的生产管线）
```

日常创作完全自由；当任务是**收费的完整交付**时，Agent 按 [生产管线](docs/pipeline.md) 执行，以最少成本达到最佳审美质量。商业化定位与路线见 [产品蓝图](docs/product-blueprint.md)，模型选择见 [模型路由](docs/model-routing.md)。

完整方法见 [从锚定图到成熟 UI](docs/anchor-to-ui-playbook.md)：先冻结产品事实，读取锚定图中的可迁移关系，优先复用已确认素材，用真实关键艺术建立视觉母版，把艺术与 UI 的融合当作前端工程，并用截图与 DOM 几何共同保护主体、行动、留白和导航关系。

交付必须先选择等级：`ui-canvas` 是设计原型；`production-app` 才是带真实源码、路由、状态、构建、测试、浏览器 QA 和可复用素材系统的生产前端。详细门槛见 [交付标准](docs/delivery-standard.md)。

## 两种执行方式

详见 [执行方式](docs/execution-modes.md)。两者共享同一 workspace 契约、pipeline 与交付契约（UI Canvas：HTML/CSS 元素树 + 截图 + 素材 + manifest.json）：

- **Mode A — Agent Harness（当前主用）**：人把本仓库作为 Agent 工作目录，在方向、视觉母版、最终交付三个停点明确验收；
- **Mode B — 程序接口（独立站预留）**：程序通过 `tools/deliver.py` 的 `init` / `prompt` / `approve` / `collect` 物化输入、执行阶段门禁、记录外部人审、校验并清点交付，Agent runtime 外接可替换。

## 核心模型

整个工程只有五个概念：

```text
BRIEF + STYLE + ANCHORS -> WORK -> OUTPUT
```

- `brief.md`：产品、用户、目标、平台和真实约束。
- `style.md`：原始美术方向、审美基线、锚定图转译、资产来源和持续积累的偏好。
- `anchors/`：锚定图与其他多模态参考。
- `work/`：完全自由的创作区，允许草稿、失败、发散和临时工具。
- `output/`：当前值得继续使用的 UI 素材和界面。

原始风格信息和图片比二次结构化数据更重要。Agent 直接理解它们，不要求先生成 style kernel、manifest、分析报告、状态或评分。

现有产品重构时，`brief.md` 还必须冻结不可修改的功能、流程与合规文案，并给出当前实现的运行方式。视觉候选使用相同内容比较；否则得到的只是另一套产品，而不是更好的 UI。

## Workspace

```text
workspace/
|-- _template/
|   |-- brief.md
|   |-- style.md
|   |-- anchors/        # 图片；README.md 可选地解释参考意图
|   |-- review.json     # 三阶段显式人审账本
|   |-- work/           # 自由探索区；方向草稿、候选比较
|   `-- output/
|       |-- DESIGN.md   # 收费交付时由 Agent 生成：tokens + 视觉理由（单文件）
|       |-- assets/     # 交付时从实际 UI 反向归集
|       `-- ui/
`-- <project>/
    `-- ...
```

复制模板即可开始：

```powershell
# 首次使用：安装工具依赖并自检环境
python -m pip install -r tools\requirements.txt
npm install --prefix tools
npx --prefix tools playwright install chromium
python tools\preflight.py

# 每个项目：复制模板
Copy-Item -Recurse workspace\_template workspace\my-project
```

把项目需求写入 `brief.md`，把总体美术风格类型与基调写入 `style.md`，把 2–6 张锚定图放入 `anchors/`，然后直接向 Agent 描述创作目标。

**完整的使用说明（环境、素材准备质量指南、驱动 Prompt、验收、故障排查）见 [使用手册](docs/user-guide.md)。**

## Human 使用：如何驱动 Agent

### 开始之前

1. 在仓库根目录启动 Codex、Claude、ChatGPT 或其他能读写文件的 Agent。
2. 确认它具备任务所需的能力：看图、生成/编辑图片、写代码、运行页面和浏览器截图。缺少某项能力时，让它使用现有外部工具并把结果放回 workspace。
3. 指定唯一的活动 workspace。不要依赖聊天历史告诉 Agent 项目状态，项目状态就是 workspace 中的文件。
4. 至少填写 `brief.md` 和 `style.md`，并把锚定图放入 `anchors/`。

### 一个有效 Prompt 的最小结构

不需要巨型 Prompt。通常只需说明六件事：

```text
1. 在哪里工作
2. 先读什么
3. 这轮希望得到什么
4. 哪些边界必须尊重
5. Agent 有多大自主权
6. 用什么可观察结果证明完成，以及在哪里停止
```

可复用的基本写法：

> 在 `workspace/my-project` 中工作。先完整阅读 `brief.md`、`style.md`、`anchors/` 和已有 `output/`，把它们作为当前项目的真实上下文。
> 本轮目标是：**[目标]**。
> 你可以自主分析、研究、发散、选择媒介、调用 ImageGen、绘制 SVG、编写 UI 和创建临时工具；不要为了遵循模板而限制设计可能性。必须尊重：**[真实边界]**。
> 所有探索放入 `work/`，值得继续使用的当前成果放入 `output/`。不要只描述方案，要产生可查看或可运行的结果。运行并观察结果，在相关视口截图、并排比较，再自行迭代。
> 完成到 **[停止条件]** 时停止，并向我展示结果、关键差异和最值得我判断的问题。

其中最重要的是**可观察结果**和**停止条件**。例如“做完首页”过于模糊；“首页可运行，在 390px 和 1440px 截图中完成核心任务且视觉方向一致，然后停下等待反馈”更容易得到成熟结果。

### 推荐方式：用短对话推动 Creative Loop

下面是推荐的对话轮次，不是必须遵守的固定流程。项目很小或你愿意完全授权 Agent 时，可以合并。

#### 1. 先发散视觉方向

> 在 `workspace/my-project` 中工作。阅读 `brief.md`、`style.md` 和所有锚定图，也检查已有 `output/`。
> 先不要建设完整设计系统，也不要急着铺开全部页面。围绕核心体验探索至少 3 个**真正不同**的视觉方向，而不是颜色或参数微调。可以自由混合 ImageGen、SVG、HTML/CSS 或其他媒介。
> 把探索放在 `work/`，为每个方向做一个足以判断构图、密度、材质、色彩关系和 UI 气质的实际样稿。把候选并排展示，说明每个方向与锚定图的关系及风险，然后停止等待我选择。

Human 反馈最好表达审美关系，而不是操作状态：

> 方向 B 最好。保留 B 的构图、留白和现代感，吸收 C 的器物质感；不要 C 的复杂背景。A 太像通用 SaaS。下一轮可以更大胆使用非对称层级，但不要增加装饰密度。

如果某类反馈会持续影响未来创作，让 Agent 将它简短追加到 `style.md` 的 `Learned Preferences`。

#### 2. 用代表性页面让视觉语言成形

> 继续在同一 workspace 工作。以刚确认的方向为主，不要从头重做。选择最能暴露视觉与产品问题的代表性页面，制作可运行版本。
> 页面和素材 Just-in-time 地互相迭代：需要精确结构、文字、控件和图标时使用代码或 SVG；需要纹理、材质、装饰和插画时使用生成或混合方式。不要为了先补齐“资产库”而推迟页面。
> 在 `work/` 保留试验，将当前可用实现放入 `output/ui/`，可复用视觉素材放入 `output/assets/`。使用真实或有代表性的内容，在目标视口截图并至少自我修订两轮。完成代表性页面后停止，让我判断整体方向。

#### 3. 根据反馈做局部收敛

> 阅读我刚才的反馈和当前实际页面。保留已经成立的构图、空间关系和视觉特征，只修改反馈涉及的区域；能局部编辑就不要整体重生成。
> 修改后在相同内容和视口下重新截图，与上一版并排比较。确认没有破坏其他已成立部分，然后停止。

#### 4. 扩展为 UI 素材与成熟界面

> 基于已经成立的代表性页面，继续完成 `brief.md` 要求的核心界面和必要 UI 素材。让重复出现的规律自然形成 tokens、组件或代码结构，但只创建当前产品真正需要的抽象。
> 覆盖正常、加载、空、错误、长内容和关键响应式状态。保持所有页面属于同一视觉语言，同时允许不同场景有节奏变化。逐页运行、截图和观察；发现问题直接修订，不只输出审查文字。
> 将当前值得使用的资产放入 `output/assets/`，可运行 UI 或当前成品放入 `output/ui/`。核心流程可用且主要视口检查完成后停止。

#### 5. 收尾与交付检查

> 对 `workspace/my-project/output/` 做最后一次以实际结果为中心的检查。运行 UI，检查核心流程、代表性内容、关键状态、目标视口、键盘焦点、对比度和资源引用。
> 删除明显无用的临时输出，但不要清理 `work/` 中仍有比较或反馈价值的探索。只修复有实际证据的问题。确认另一个 Agent 仅凭 `brief.md`、`style.md`、`anchors/` 和 `output/` 能继续工作，然后总结当前成果与仍需 Human 判断的事项。

### 完全自主的一次性 Prompt

当你愿意把方向选择也交给 Agent 时，可以这样启动端到端任务：

> 在 `workspace/my-project` 中完成从美术风格文档与锚定图到 UI 素材和成熟界面的端到端设计。先读取全部上下文和已有成果，自主安排工作，不创建流程管理文件。
> 先在 `work/` 产生至少 3 个真正不同的方向，通过实际样稿并排比较；以 `brief.md`、`style.md` 和锚定图为依据自行选择最强方向，并保留有价值的意外。随后用代表性页面让视觉语言成形，页面、素材和组件 Just-in-time 地互相迭代。
> 使用代码/SVG 构造精确和功能性内容，使用生成模型创造表现性素材。把当前可复用素材放入 `output/assets/`，把可运行 UI 放入 `output/ui/`。持续执行“创建—运行—截图—观察—修改”，覆盖核心流程、关键状态和目标视口。能局部编辑就不整体重生成。
> 最终以可运行 UI、实际截图和可使用资产证明完成；不要用分析文档代替作品。完成后总结你选择的方向、已经验证的结果，以及仍然需要 Human 审美判断的少数问题。

即使使用完全自主模式，也建议 Human 在第一个代表性页面完成后给一次审美反馈。Agent 能自主判断，但它不会自动拥有你的个人偏好。

### 收费交付的标准 Prompt

当任务是完整的付费交付（风格文档 + 锚定图 → UI 系统素材 → 成熟 UI 界面）时，用这条 Prompt 让 Agent 走生产管线：

> 在 `workspace/<project>` 中按 `docs/pipeline.md` 执行一次完整交付，遵循 `prompts/` 中的三个核心提示。
> UNDERSTAND：读取 `brief.md`、`style.md` 和锚定图，生成单文件 `output/DESIGN.md`（frontmatter tokens + 散文式视觉理由），需要我澄清的问题一次问完。
> DIVERGE：按 creative_mode 构建 3 个概念上真正不同的方向；界面主导用 code-first，美术主导用 hybrid FAST 草图。截图并 contact sheet 并置，pairwise 比较，停下等我选择。
> 我选定后先只做 delivery-spec 中至少 3 个视觉母版，使用真实排版、内容与关键艺术，截图并置后再次停下等我确认。母版确认前不得扩建完整 App。
> 母版确认后：BUILD 全部页面、流程与状态；SEE & REFINE 每页强制截图比较；DELIVER 反向归集素材系统。最终展示当前逐屏截图，等我明确验收后再记录 final approval、collect 和 pack。
> 全程遵守成本纪律（cheap breadth, expensive convergence），在 LOG 记录实际 API 成本。交付前对照 brief 核对范围，然后停下等我验收。

### 不推荐的 Prompt

```text
“参考这些图做一个高级感 UI。”
```

问题：没有产品目标、自由范围、可观察成果和停止条件，Agent 容易生成一张不可延续的效果图。

```text
“严格按十个阶段执行，每个资产先填表评分再审批。”
```

问题：把 Agent 的注意力从作品转移到流程，并在真实复杂度出现前限制创作空间。

```text
“直接生成完整产品，不需要运行或截图。”
```

问题：跳过最重要的视觉反馈循环，无法判断代码在真实内容和视口中的结果。

## Creative Loop

工作不是单向 Pipeline，而是循环：

```text
Understand -> Explore -> Make -> Look -> Judge -> Modify
                         ^                    |
                         `--------------------'
```

1. Agent 读取 `brief.md`、`style.md`、`anchors/` 和已有 `output/`。
2. 在 `work/` 自由探索真正不同的方向，而不是微调参数。
3. 使用最适合的媒介制作：代码、SVG、Canvas、ImageGen、Figma 或组合方式。
4. 运行或打开结果，截图、比较、放大并观察。
5. 根据产品目标、锚定图和人的审美反馈继续修改。
6. 将值得复用的当前成果放入 `output/`。

页面、素材和组件可以 Just-in-time 地互相促进，不要求先完整建设资产系统再开始页面。

最低限度的连续性来自原始输入和成果本身：

- 多张锚定图含义不明显时，在 `anchors/README.md` 用自然语言说明“借鉴什么、不要复制什么”。
- 反复出现且会影响未来创作的反馈，追加到 `style.md` 的 `Learned Preferences`。
- 重要输出只有在来源、许可或后续再生成确实需要时，才在旁边放一个同名 `.md` 简记；不为所有文件建立 Registry。

## 工程哲学

1. **Give the agent context, not bureaucracy.**
2. **Preserve original visual information.**
3. **Prefer direct multimodal reasoning.**
4. **Explore before converging.**
5. **Use multiple agents for diversity, not process.**
6. **Build exact things with code; create expressive things generatively.**
7. **Look at the result, then iterate.**
8. **Add structure only after real pain appears.**

框架本身越隐形越成功。

## Tools

`tools/` 只收纳模型反复执行起来麻烦、但结果确定的微型工具。当前只有一个图片工具：

```powershell
python -m pip install -r tools\requirements.txt

# 查看尺寸、色彩模式、透明通道和文件大小
python tools\images.py info workspace\my-project\work

# 将候选放在同一视野中比较
python tools\images.py contact-sheet workspace\my-project\work\batch-01 `
  -o workspace\my-project\work\batch-01-sheet.png

# 去除透明边或近似纯色边
python tools\images.py trim input.png output.png --padding 8

# 转换格式并限制尺寸（不会放大）
python tools\images.py convert input.png output.webp --max-width 1600
```

它只处理确定性的像素操作，不评价设计、不选择候选、不修改项目状态。

对于可运行 UI，使用项目自己的命令启动页面，再稳定截取目标视口：

```powershell
npm install --prefix tools
npx --prefix tools playwright install chromium
node tools\capture-page.mjs http://localhost:3000 work\home-desktop.png `
  --width 1440 --height 1000 --full-page
```

不提供统一 CLI、Prompt Compiler、Workflow Engine 或 Asset Registry。继续遵循 **Three strikes, then automate**：同一种机械操作真实重复出现后，再增加最小工具。

## 媒介选择

- 精确几何、排版、控件、语义图标和功能界面优先使用代码或 SVG。
- 纹理、材质、装饰、插画和复杂主视觉适合生成模型。
- 页面必须运行或实际查看，在目标视口和代表性内容下截图，再由多模态 Agent 观察并迭代。
- 多个候选应并排放入同一视野比较；不要依靠文件名或记忆做视觉选择。
- 能局部修改就不整体重生成；方向本身错误时则允许大胆推翻。

## Lovart 启发

借鉴 Lovart 的是 reference-aware creation、多方向并置、跨媒介创作、局部编辑和视觉反馈循环，而不是它作为 SaaS 所需的项目数据库、工作流 UI、权限、任务状态和云资产管理。

本工程不复制 Lovart 产品。filesystem、Git、shell 与通用 Agent Runtime 已经替代了大部分平台层。
