# Product Blueprint

> 目标：把本工程从个人创作 harness 升级为可上线独立站、可收费的成熟 UI 设计产品。
> 核心需求：**美术风格类型与基调文档 + 锚定图 → 完整 UI 系统素材 → 成熟 UI 界面**，以最少成本达到最佳审美质量。
> 调研基线：2026-08-19（Lovart、Recraft、Krea、Figma Make、v0、Framer 等产品；OpenAI/Gemini/FLUX/Recraft/Ideogram API）。

## 1. 定位与差异化

经调研确认，目前没有产品系统化支持以下链路（这是本产品的护城河）：

```text
Prompt + 美术风格文档 + 锚定图
        ↓  UNDERSTAND（风格蒸馏）
DESIGN.md（tokens frontmatter + 散文式视觉理由，单文件）
        ↓  Code-first / Hybrid 发散 → pairwise 选择
视觉母版（至少 3 个代表性页面，人审后才扩建）
        ↓
成熟 UI 界面（code + just-in-time 艺术素材，视觉自检循环）
        ↓  反向归集
完整 UI 系统素材（从实际界面归集的 assets + DESIGN.md）
```

- Recraft / Krea：强素材生成，但不懂 UI 系统；
- Figma Make / v0：强 UI 代码，但不做美术风格蒸馏；
- Lovart：品牌视觉最接近，但输出是营销素材而非 UI 系统；
- Google Stitch：验证了 DESIGN.md 单文件中间表示与并行方向探索的正确性；
- Galileo AI 已停运：没有审美差异化的产品会被淘汰。

**定位一句话**：Visual Frontend Compiler / AI Art Director —— 用户只给「一句话需求 + 锚定图」，系统自动完成视觉理解、方向发散、前端构建、视觉自检和交付。产品的本质是三件事：**Taste → Create → See → Repeat**。

## 2. 生产管线（见 docs/pipeline.md）

内部实现为带三个高杠杆人审点的视觉闭环：

```text
INPUT -> UNDERSTAND -> DIVERGE -> VISUAL MASTER -> BUILD -> SEE & REFINE -> DELIVER
            (DESIGN.md)  (方向人审)    (母版人审)       (核心循环)   (最终人审)
```

关键架构决策（研究依据见 §6）：

1. **按项目选发散媒介**：界面主导用 code-first；艺术主导用 hybrid，让 FAST 草图参与构图和气质判断，避免占位图把方向锁错；
2. **DESIGN.md 单文件中间表示**：由 Agent 生成，用户不书写；内部状态，高级用户可展开修改；
3. **Just-in-time 素材**：先建界面，需要时才生成艺术素材，交付时反向归集为素材系统——避免预生成素材库 80% 浪费；
4. **Pairwise 评审**：方向与候选比较用相对偏好（A vs B），不用绝对打分（VLM 绝对分不稳定）；
5. **单主 Agent（Design Director）**：多 Agent 只用于设计发散与独立评审，不做流程分工（多阶段 pipeline 有跨阶段误差传播）；
6. **Critic 每轮只报 1–3 个最高影响问题**：避免修改风暴破坏已成立区域。

### 单位经济（每客户订单估算）

一套完整交付（1 方向锁定 + 5 页面 + JIT 素材）：

| 项 | 成本 |
|---|---|
| 方向发散（3 个 code-first 草稿 + 截图比较） | ~$0.10（token 级） |
| 图标/几何装饰（LLM SVG，~20 个） | ~$0.02 |
| JIT 艺术素材（hero/纹理/装饰 ~10 个：廉价草稿 + 精修） | ~$0.90 |
| 局部编辑余量 | ~$0.30 |
| UI 代码 5 页 + 视觉自检循环（LLM 费用） | ~$1.80 |
| style_id / 参考配置 | $0.04 |
| **合计 API 成本** | **≈ $3** |

按 $49–$99/项目定价（调研建议区间 $29–99），毛利率 > 90%。Code-first 发散 + JIT 素材相比「图像模型发散 + 预生成素材库」额外再省 ~50%（原估 $4 → $3，且素材利用率从 <50% 提到接近 100%）。

**核心成本 KPI 是 Cost per Accepted Frontend，不是单次生成成本**——$0.01 的垃圾结果生成 30 次不如 $0.10 一次成功。

## 3. 审美质量体系（产品的生命线）

审美不能只靠单次生成，靠的是**结构性机制**：

1. **锚定图直接多模态阅读**：Agent 直接看图并在 DESIGN.md 记录「借鉴什么/不复制什么」；不要求用户标注（仅参考明显冲突时才推断优先级）。
2. **发散优于微调**：方向阶段强制 3 个概念性不同的方向；变体是决策工具，不是随机产物。
3. **同视野 + pairwise**：候选进 contact sheet 并置，用相对比较选择；禁止绝对打分和凭记忆选图。
4. **一致性传导**：锚定图 → DESIGN.md → 每个素材/页面可向上追溯；风格漂移回 DESIGN.md 修正，不逐图打补丁。
5. **视觉自检循环强制化**：页面未经「截图-比较-修订」循环不算完成；只信截图，不信设计说明文字（>25% 文字理由与实际 UI 不符——Design Theater）。
6. **局部编辑优先**：已确认区域只做 scoped edit，保护已沉淀的审美决策。
7. **人审只放在高杠杆点**：方向选定 + 视觉母版 + 最终交付三处；其余由多模态 Critic 执行（每轮只报 1–3 个最高影响问题）。批准记录与当前截图哈希绑定，技术 QA 不得冒充视觉接受。
8. **拒稿即数据**：否决原因一句话回写 DESIGN.md 禁则，形成项目内审美记忆。
9. **现有产品先锁事实**：运行基线、冻结功能与合规文案，所有方向使用相同内容；防止用改产品掩盖 UI 能力不足。
10. **Composition Contract + DOM 几何**：把主体、业务锚点、主行动、导航与留白关系写清，并对遮挡、间距、视口包含和贴边做确定性浏览器检查。
11. **艺术融合是前端能力**：生成素材只有进入真实视口、完成边缘、色场、裁切、纹理和响应式融合后才算完成。

## 4. 商业化（独立站）

- **计费**：主打「按项目打包」（$49 标准 / $99 专业含源码与商用授权），对目标用户比 credits 直观；辅以订阅层（月度项目额度 + Relax 队列）对齐 Lovart/Recraft 双轨惯例。
- **免费层**：仅方向探索（水印 contact sheet），转化点在「解锁完整交付」。
- **所有权**：付费交付物归用户，含商用授权；免费产物不可商用（对齐 Recraft）。
- **产品界面（V2）只需两页**：
  - **Create**：一个文本框（What + Feel 合一，不拆表单）+ 拖入锚定图 + Generate；
  - **Studio**：变体列表 | Live Preview | Chat 三栏；点击 DOM 元素即可局部编辑（元素上下文 + 截图裁片 + DESIGN.md 交给 Agent）；视口切换；Export/Deploy。第一版不做 Infinite Canvas——核心竞争力是「输出比别人好看」，不是画布复杂度。
- **后端（V2）四个逻辑服务**：Web（Next.js）→ Orchestrator（TS：项目/生成/路由/计费/任务）→ Worker/Sandbox（临时容器跑生成代码：写文件、npm、dev server、Playwright 截图；生成代码永远视为 untrusted）→ Storage（PostgreSQL + S3 兼容对象存储 + 可选 Redis 队列）。不做第一版 Kubernetes。
- **上线路径**：
  - **V1（验证期）**：本工程作为生产后端，人 + Agent 半自动交付，独立站只做接单/展示/支付（Stripe）。先卖结果，再自动化。
  - **V2（产品期）**：管线封装为服务端任务队列 + Create/Studio 两页产品界面。
  - **V3（平台期）**：Infinite Canvas、团队协作、Design System 市场。
- **风险**：Lovart 若扩展 UI Kit 将直接竞争（威胁最高）——应以「视觉自检闭环 + 可运行 UI 交付」建立深度，避免停留在素材层。

## 5. 护城河（长期）

模型所有竞争者都能买。真正积累的是：

1. **Design Eval Set**：内部保存 ~100 个真实任务（prompt + anchors + 人类偏好），定期跑各模型比较 cost / 视觉偏好 / 锚定保真 / 代码正确性 / 延迟——**让数据决定 model routing**，不靠人工硬编码「哪个模型好」；
2. **Preference Data**：每次交付积累「Prompt + Anchor + 候选 A/B + 人类选择」，长期可训练自有 Design Judge（风格保真/审美/构图/品牌一致性专用评审模型），摆脱「只是封装 API」；
3. **Pairwise 审美评测**：内测用 A vs B 问真实用户，建立 Elo 式 Design Rating——自有 UI 审美 benchmark。

**产品 KPI**（不是 benchmark 分数）：

| KPI | 说明 |
|---|---|
| Accepted Design Rate | 交付被用户接受的比例 |
| Pairwise Aesthetic Win Rate | 与竞品/历史版本的盲测胜率 |
| Anchor Fidelity Win Rate | 锚定图保真的盲测胜率 |
| Successful Render Rate | 生成前端一次渲染成功率 |
| **Cost per Accepted Frontend** | 最重要——每个被接受交付的总成本 |
| Turns to Acceptance | 达到接受所需的修订轮数 |

## 6. 研究依据（2026-08）

| 来源 | 借鉴 |
|---|---|
| Lovart | Creative Agent + 模型编排 + 局部编辑（Touch Edit） |
| Google Stitch | Prompt/Image → UI；DESIGN.md 单文件设计表示（已开源）；并行方向探索 |
| Figma Design Agent | Go wide → go deep：先发散明显不同方向再深挖 |
| Replit Agent 4 | Code-native 视觉画布 + variants |
| DesignAsCode（研究） | HTML/CSS 作为可编辑视觉表示 + Visual-Aware Reflection |
| UI2Code^N（研究） | UI 编码 = Interactive Visual Optimization（渲染-检查-修订闭环）；复杂多阶段 pipeline 有误差传播，端到端+渲染反馈更强；VLM 绝对打分不稳定，用相对偏好 |
| Design Theater（benchmark） | >25% 设计理由未体现在实际 UI——只信截图，不信 rationale 文字 |

## 7. 与现有工程的关系

本仓库仍是**生产引擎**：极简 workspace（brief/style/anchors/work/output）不变，Agent 仍拥有创作自主权。蓝图对应的工程件：

- `docs/pipeline.md`：六阶段视觉闭环操作手册；
- `docs/model-routing.md`：三档路由 + 详表（可随行情更新）；
- `prompts/`：三个核心 Prompt（director / builder / critic）——整个产品只需这三个，不建 Prompt Library；
- workspace 模板以 `DESIGN.md` 为设计中间表示的落点；
- `AGENTS.md` 的收费交付纪律。

结构只增加到「能支撑收费交付」为止，不恢复状态机与审批表。
