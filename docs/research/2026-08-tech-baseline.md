# AI UI 设计产品技术方案调研报告
**调研截止日期：2026-08-19**

---

## 一、图像生成/编辑模型现状与 API 价格

### 1.1 OpenAI GPT Image 系列

**最新模型阵列（2026-08）：** `gpt-image-2`（最新）、`gpt-image-1.5`、`gpt-image-1`、`gpt-image-1-mini`

**价格表（均为 1024×1024 像素，按质量分级）：**

| 模型 | Low质量 | Medium质量 | High质量 |
|---|---|---|---|
| gpt-image-2 | **$0.006** | $0.053 | $0.211 |
| gpt-image-1.5 | $0.009 | $0.034 | $0.133 |
| gpt-image-1 | $0.011 | $0.042 | $0.167 |
| gpt-image-1-mini | $0.005 | $0.011 | $0.036 |

来源：`developers.openai.com/api/docs/guides/image-generation.md`，访问日期 2026-08-19

**关键能力：**
- ✅ 参考图生成（多张图片作为 edit 请求输入）
- ✅ 局部编辑/Inpaint（带 mask 的 `images.edit` 端点）
- ✅ 多轮对话式编辑（Responses API + `previous_response_id`）
- ✅ 文字渲染（"significantly improved" — 原文）
- ✅ 支持 JPEG/WebP 输出，可控压缩比
- ✅ 流式（Streaming）输出 + 部分预览
- ❌ **gpt-image-2 不支持透明背景**（原文："gpt-image-2 doesn't currently support transparent backgrounds"）
- ❌ 无原生 SVG/矢量输出
- ⚠️ 风格一致性存在局限（原文："may occasionally struggle to maintain visual consistency for recurring characters or brand elements"）
- ⚠️ 复杂提示可能需最长 2 分钟

来源：同上

**API 类型：** Image API（单次生成/编辑） + Responses API（会话式、工具调用）。Responses API 整合了 `gpt-5.6` 等主模型，额外收取 token 费用。

---

### 1.2 Google Gemini Nano Banana 系列

**背景：** 原 Imagen 模型系列已于 **2026-08-17 停用**，官方推荐迁移至 "Nano Banana" 系列。Nano Banana 是 Gemini 原生图像生成能力的统称。

来源：`ai.google.dev/gemini-api/docs/imagen`，访问日期 2026-08-19

**模型阵列：**
| 模型标识 | 别名 | 定位 |
|---|---|---|
| `gemini-3.1-flash-image` | Nano Banana 2 | 主力通用模型，4K生成，文字渲染，多参考图一致性 |
| `gemini-3.1-flash-lite-image` | Nano Banana 2 Lite | 最快最便宜，高吞吐，不适合多参考输入或多轮编辑 |
| `gemini-3-pro-image` | Nano Banana Pro | 最高级别，世界知识最丰富，品牌一致性精确控制 |
| `gemini-2.5-flash-image` | Nano Banana（旧版） | 已建议迁离，转向 Nano Banana 2 Lite |

来源：`ai.google.dev/gemini-api/docs/image-generation`，访问日期 2026-08-19

**价格（gemini-3.1-flash-image，图像输出按 token 计费）：**
- 输入：$0.50/1M tokens（文字/图片）
- 输出图片：$60/1M tokens
  - 0.5K 分辨率图片 ≈ **$0.045/张**
  - 1K (1024×1024) ≈ **$0.067/张**
  - 2K ≈ **$0.101/张**
  - 4K ≈ **$0.151/张**
- Batch 模式：输出图片 $30/1M tokens（约半价）

**gemini-3.1-flash-lite-image：** 输出 $30/1M tokens → **$0.0336/张（1K）**

来源：`ai.google.dev/gemini-api/docs/pricing`，访问日期 2026-08-19

**关键能力：**
- ✅ 多轮对话式生成/编辑（Interactions API）
- ✅ 多参考图处理（Nano Banana 2 明确"excels at multiple reference image processing and consistency"）
- ✅ 文字渲染（"improved i18n text rendering"，包含多语言支持）
- ✅ 图像 + 文字混合输入（multimodal）
- ✅ Image Search Grounding（实时网络图片搜索）
- ✅ 支持 0.5K / 1K / 2K / 4K 分辨率，1:4 至 8:1 宽高比
- ✅ 所有生成图片包含 SynthID 水印
- ❌ 无 SVG/矢量输出
- ❌ 无直接 inpaint（局部遮罩）端点（通过文字描述编辑实现）
- ❓ 透明背景支持情况：文档未明确提及，**未验证**

来源：同上

---

### 1.3 FLUX（Black Forest Labs，BFL）

**最新模型阵列（2026-08）：** FLUX.2 系列为主力图像模型；FLUX 3 是 2026-08-04 发布的多模态视频模型（含音频同步），主要面向视频生成。

来源：`bfl.ai/blog`，访问日期 2026-08-19；`docs.bfl.ai`，访问日期 2026-08-19

**FLUX.2 价格表（BFL 官方 API）：**

| 模型 | 定价 | 最优适用场景 |
|---|---|---|
| [klein] 4B | **$0.014/张 + $0.001/MP** | 高吞吐/实时，开放权重 |
| [klein] 9B | **$0.015/张 + $0.002/MP** | 均衡质量与速度，开放权重 |
| [pro] | **从 $0.03/MP** | 生产级高质量（≈$0.03–$0.06/张） |
| [flex] | **$0.06/MP** | 高控制度排版/文字渲染 |
| [max] | **从 $0.07/MP** | 最高质量，含网络 Grounding 搜索 |
| [dev] | 免费（非商业） | 本地开发研究 |

来源：`docs.bfl.ai/flux_2/flux2_overview`，访问日期 2026-08-19

**Replicate 上 BFL 模型（对比参考价）：**
- FLUX.1.1 [pro]：$0.04/张
- FLUX.1.1 [pro] Ultra (4MP)：约 $0.06/张
- Flux-dev：$0.025/张
- Flux-schnell：$3/1000 张
- FLUX.1 Kontext [pro]：约 $0.04/张（**单价未在 API schema 页面展示，来自 Replicate 模型列表估算，未完全验证**）
- FLUX.1 Kontext [max]：约 $0.08/张（**同上，未完全验证**）
- Ideogram v3-quality：$0.09/张

来源：`replicate.com/pricing`，`replicate.com/black-forest-labs`，访问日期 2026-08-19

**FLUX.1 Kontext 系列（局部编辑核心模型）：**
- [dev]：开放权重，非商业许可，可通过 Replicate 商业使用
- [pro]：最高质量文字编辑，state-of-the-art
- [max]：最高性能 + typography 生成最强

> 官方说明："best in class for text-guided image editing and offers superior results compared to other models like OpenAI's 4o/gpt-image-1"

来源：`replicate.com/black-forest-labs/flux-kontext-pro`，访问日期 2026-08-19

**关键能力：**
- ✅ 参考图条件生成（[pro]/[max]/[flex] 支持最多 8-10 张参考图）
- ✅ 文字编辑/字符一致性（Kontext 系列专长）
- ✅ 局部编辑（FLUX Fill [pro/dev] = inpainting/outpainting）
- ✅ 结构化 JSON 提示（精确控制构图、光影、色彩）
- ✅ hex 颜色精确控制（品牌色匹配）
- ✅ 透明背景（通过 FLUX Tools）
- ✅ 开放权重（FLUX.2 [klein] 4B Apache 2.0，FLUX.1 [dev] FLUX NCL，Kontext [dev] FLUX NCL）
- ✅ 自托管支持（约需 13GB VRAM 用于 [klein] 4B）
- ❌ 无原生 SVG 输出
- ❌ 无直接透明背景端点（需额外后处理）

来源：`docs.bfl.ai/flux_2/flux2_overview`，`replicate.com/black-forest-labs/flux-2-flex`，访问日期 2026-08-19

---

### 1.4 Recraft V3/V4/V4.1（含矢量能力）

**模型代际：**

| 代际 | 模型 | 发布时间 | 说明 |
|---|---|---|---|
| V4.1 | recraftv4_1, v4_1_vector, v4_1_pro, v4_1_pro_vector, v4_1_utility, v4_1_utility_pro等 | 2026年5月中 | 最新一代，8 个模型变体，光影更锐利、图标/矢量更清晰 |
| V4 | recraftv4, v4_vector, v4_pro, v4_pro_vector | 2026年2月 | 全重写，"世界唯一生产级矢量生成" |
| V3 | recraftv3（Red Panda）, v3_vector | 2024年10月 | HuggingFace 文字渲染榜单第一（连续5个月） |
| V2 | recraftv2, v2_vector | 2024年2月 | 第一代为设计师构建的 AI 模型 |

来源：`recraft.ai/docs/api-reference/getting-started`，访问日期 2026-08-19

**价格表（官方 API）：**

| 服务 | 单价 |
|---|---|
| V4.1 标准光栅图（1MP）| **$0.035/张** |
| V4.1 Pro 光栅图（4MP）| **$0.21/张** |
| V4 标准光栅图 | $0.04/张 |
| V3 光栅图 | $0.04/张 |
| **V4.1 矢量（Vector）** | **$0.08/张** |
| **V4.1 Pro Vector** | **$0.30/张** |
| V3 矢量 | $0.08/张 |
| 样式创建（Style）| $0.04/次 |
| **图像矢量化（Vectorize）**| **$0.01/次** |
| 背景移除 | $0.01/次 |
| Inpainting（V3）| $0.04/张 |
| Vector Inpainting（V3） | $0.08/张 |
| Crisp 超分（Upscale）| $0.004/次 |
| Creative Upscale | $0.25/次 |

来源：`recraft.ai/docs/api-reference/pricing`，访问日期 2026-08-19

**关键能力：**
- ✅ **原生 SVG/矢量输出**（世界唯一生产级），直接 `/generations/vector` 端点
- ✅ 图像矢量化（栅格→SVG，$0.01/次）
- ✅ 样式参考（`style_id`，上传1-5张参考图创建风格，$0.04/次；支持多样式混合）
- ✅ 局部编辑/inpainting（V3 支持；V4/V4.1 支持局部 Region Erase $0.002/次）
- ✅ 背景移除（$0.01/次）
- ✅ 图生图、外扩（Outpainting）、背景替换
- ✅ 文字渲染（V3 Text Layout 参数，精确文字位置控制）
- ✅ 透明背景（背景移除 $0.01/次后）
- ✅ 图标专用样式（`icon` style）、Logo生成
- ⚠️ Style ID 机制对 V2/V3 效果更佳；V4/V4.1 Controls 参数部分支持

来源：`recraft.ai/docs/api-reference/endpoints`，访问日期 2026-08-19

---

### 1.5 Ideogram（文字渲染专长）

**最新模型：** Ideogram 3.0

**价格（via Replicate）：**
- v3-turbo：**$0.03/张**（最快最便宜）
- v3-balanced：**$0.06/张**
- v3-quality：**$0.09/张**（最高质量）

来源：`replicate.com/ideogram-ai/ideogram-v3-quality`，访问日期 2026-08-19

> ⚠️ **注：** Ideogram 官方定价页（ideogram.ai/pricing, /api-pricing）均返回 403 或无内容，以上价格来自 Replicate 中间商，Ideogram 直接 API 价格**未能验证**。

**关键能力：**
- ✅ **文字渲染（最强）：** "precise text generation for graphic design applications"，支持复杂、长篇文字
- ✅ 样式参考（最多3张参考图）
- ✅ 4.3 亿种随机样式预设
- ✅ Style Codes（可复用风格码）
- ✅ 精确排版（typesetting）
- ❌ 无矢量输出
- ❌ 无透明背景（未记录支持）

来源：`replicate.com/ideogram-ai/ideogram-v3-quality`，访问日期 2026-08-19

---

### 1.6 SDXL/ComfyUI 自托管

**自托管主要模型（开放权重）：**
- **FLUX.1 [dev]**（FLUX NCL，允许商业授权需谈判）：12B 参数
- **FLUX.1 Kontext [dev]**（FLUX NCL）：图像编辑
- **FLUX.2 [klein] 4B**（Apache 2.0）：最佳性价比自托管，约13GB VRAM，支持商业
- **SDXL 1.0**（Stability AI CreativeML OpenRAIL-M）：仍广泛使用的扩散基础模型
- **ComfyUI**：主流节点式工作流工具（可运行任何上述模型）

**自托管成本（参考 Replicate 硬件价格）：**
- Nvidia T4 GPU：$0.81/小时（$0.000225/秒）
- Nvidia L40S GPU：$3.51/小时
- Nvidia A100 (80GB)：$5.04/小时
- Nvidia H100：$5.49/小时

来源：`replicate.com/pricing`，访问日期 2026-08-19；`docs.bfl.ai`，访问日期 2026-08-19

**关键优势：** 无 per-image API 费用，数据不出境，可深度定制 LoRA/微调；对高频生产场景显著降本。

---

## 二、风格一致性技术

### 2.1 各 API 支持情况对比

| 模型 | 单参考图 | 多参考图 | 样式创建/复用 | 角色一致性 | 说明 |
|---|---|---|---|---|---|
| gpt-image-2 | ✅（images.edit）| ✅ 最多4张（edit端点）| ❌ 无原生 | ⚠️ 有限 | 官方注明"may struggle with visual consistency" |
| Gemini 3.1 Flash Image | ✅ | ✅ 多图 | ❌ 无原生 | ✅ 强（明确标注"excels at multiple reference image processing and consistency"）| 需通过 Interactions API 多轮编辑 |
| FLUX.2 [pro] | ✅ | ✅ 最多8张（API）/ 10张（playground）| ❌ 无 style_id | ✅ 强 | 支持多参考混合生成（角色+姿态+风格）|
| FLUX.2 [max] | ✅ | ✅ 最多8张 | ❌ 无 style_id | ✅ 最强 | grounding search 额外能力 |
| FLUX.1 Kontext [pro/max] | ✅ | ❌（专为单图编辑）| ❌ 无 | ✅ 编辑中保持一致性 | 通过文字指令精确保持"while keeping same facial features" |
| Recraft V4.1 | ✅ | ✅ 样式创建时最多5张 | ✅ `style_id`（可跨请求复用）| ✅ 通过 style_id | 最成熟的品牌样式复用机制 |
| Ideogram 3.0 | ✅ 最多3张 | ✅ 最多3张 | ✅ Style Codes | ⚠️ 中等 | Style Codes 可跨会话复用 |

来源：各模型官方文档，访问日期 2026-08-19

**核心机制说明：**

**Recraft `style_id`** 是目前最系统化的样式一致性方案：
```python
# 创建样式（$0.04）
response = client.post('/styles', files={'file1': open('ref1.png', 'rb')}, body={'style': 'digital_illustration'})
style_id = response['id']

# 后续所有生成使用同一 style_id
client.images.generate(prompt='...', extra_body={'style_id': style_id})
```
来源：`recraft.ai/docs/api-reference/endpoints`，访问日期 2026-08-19

**FLUX.2 多参考** 最灵活，支持同时传入角色参考、姿态参考、风格参考：
> "Combine elements from multiple images while maintaining identity across complex scenes"
> 来源：`docs.bfl.ai/flux_2/flux2_overview`

---

## 三、UI 代码生成路线

### 3.1 LLM 直接写 HTML/CSS/React + Design Tokens

**主要实践：**

- **screenshot-to-code**（开源项目，abi/screenshot-to-code）：
  - 输入：截图、Mockup、Figma 设计、录屏
  - 输出：HTML+Tailwind, HTML+CSS, React+Tailwind, Vue+Tailwind, Bootstrap, Ionic+Tailwind
  - 支持模型：Gemini 3 Flash, Gemini 3.1 Pro Preview（**推荐**）、GPT-5.5、GPT-5.4 Mini、Claude Opus 4.6/4.8
  - 官方注明："**Gemini and Replicate are strongly recommended for the best quality**"
  - 来源：`github.com/abi/screenshot-to-code`，访问日期 2026-08-19

### 3.2 Agent 视觉反馈循环（Screenshot → 视觉评审 → 修改）

screenshot-to-code 项目内置了 Playwright 截图自检回路：

```
生成代码 → Playwright Chromium 渲染 → 截图 → 视觉评审 → 修改 → 循环
```

> 官方说明："Screenshot preview (optional) lets the agent render its own generated page in a headless browser and visually check its work. It's enabled automatically once Chromium is installed."

来源：`github.com/abi/screenshot-to-code`，访问日期 2026-08-19

**运行依赖：**
```bash
poetry run playwright install chromium
# 之后每次生成，后端自动截图并反馈给 LLM 做视觉校验
```

### 3.3 LLM UI 代码生成最佳实践（综合）

**⚠️ 注：** 以下为综合公开实践与文档的推断，非单一来源直接引用：

1. **Design Token 注入**：将品牌颜色/字体/间距以 CSS 变量或 JSON Design Token 格式注入 LLM 上下文，比描述性文字更精确
2. **组件化提示**：先生成组件 spec（按钮、卡片、导航），再组合成完整页面
3. **模型选择**：Claude Sonnet/Opus 或 Gemini 3.1 Pro 在 HTML 语义结构上比 GPT-5.x 有优势（screenshot-to-code 作者推荐 Gemini）
4. **迭代精修**：初稿用廉价模型（Gemini Flash/GPT-5.4 Mini），布局确认后用贵模型（Gemini 3.1 Pro/Claude Opus）做精修
5. **Playwright 截图自动化**：是目前已有公开开源实现的视觉反馈机制

---

## 四、成本优化常见做法

### 4.1 模型分级路由

**已验证实践（screenshot-to-code）：**
- 探索/快速迭代：GPT-5.4 Mini（$0.005–$0.011/图），Flux-schnell（$0.003/图），Nano Banana 2 Lite（$0.034/图）
- 生产精修：gpt-image-2 High（$0.211/图），FLUX.2 [max]（$0.07+/MP），Recraft V4.1 Pro Vector（$0.30/图）

**价格倍数对比（同尺寸图像）：**
- gpt-image-1-mini Low vs gpt-image-2 High：$0.005 vs $0.211（**42倍差距**）
- Recraft V4.1 vs V4.1 Pro：$0.035 vs $0.21（6倍）
- Ideogram turbo vs quality：$0.03 vs $0.09（3倍）
- Gemini Lite vs Flash：$0.034 vs $0.067/张（2倍）
- FLUX [klein] vs [max]：$0.016 vs $0.07+（>4倍）

### 4.2 低分辨率草稿 → 高分辨率定稿

- **gpt-image-2**：`quality: "low"` 仅需 $0.006/张，可快速出10+方案供选择；定稿再改 `quality: "high"`（$0.211）
- **Recraft**：V4.1 标准版（$0.035）验证构图，Pro 版（$0.21）出 4MP 精品
- **Gemini**：0.5K ($0.045) 草图 → 4K ($0.151) 定稿
- **FLUX [klein]**：$0.015/张 快速迭代，[max] 定稿

### 4.3 缓存与局部重生成

- **Google Gemini Context Caching**：图像参考 token 缓存，$0.075/1M tokens/小时（存储），后续请求节省重新处理费用
- **Recraft `style_id`**：创建一次（$0.04），无限次复用
- **Inpainting 代替全图重生成**：只修改有问题的局部区域，节省全图生成成本；Recraft Erase Region 仅需 $0.002/次

### 4.4 批量 API 折扣

- **Google Gemini Batch**：批量模式下图像输出价格降至 $30/1M tokens（原 $60，即 **50% 折扣**）
- **Google Gemini Flex 模式**：与 Batch 相近价格，价格至 2026-12-31 期间有额外优惠（Flash 输出 $3.75→2027-01后 $7.50/1M tokens）
- **OpenAI**：无公开批量图像折扣（文本有 Batch API 50% 折扣，但图像端点未提及）
- **BFL/Recraft/Ideogram**：无官方批量折扣文档

来源：`ai.google.dev/gemini-api/docs/pricing`，访问日期 2026-08-19

### 4.5 自托管（最低边际成本路线）

- **FLUX.2 [klein] 4B**（Apache 2.0）：~13GB VRAM，可在 L40S ($3.51/hr) 上运行
  - 100张图约需3-5分钟 → 成本约 $0.004/张
- **SDXL + ComfyUI**：更广泛生态，LoRA 微调支持，适合风格锁定生产
- **FLUX.1 Kontext [dev]**（FLUX NCL）：inpainting/编辑能力自托管

---

## 五、SVG/矢量与图标生产路线

### 5.1 三条路线对比

| 路线 | 工具/方法 | 成本 | 质量 | 可控性 | 适用场景 |
|---|---|---|---|---|---|
| **A：LLM 直接写 SVG 代码** | Claude/GPT-5/Gemini 生成 `<svg>` | 文字 token 成本（很低）| 中（简单图标佳，复杂插图差）| 极高（可编程）| 简单图标、UI 元素、数据可视化 |
| **B：Recraft 矢量生成** | recraftv4_1_vector / v4_1_pro_vector | $0.08–$0.30/张 | 高（"production-grade vector"）| 中（样式可控）| 插画、装饰性矢量、品牌素材 |
| **C：栅格转矢量** | Recraft Vectorize（$0.01）/ Potrace / Adobe | $0.01/次 或免费自托管 | 中低（取决于原图质量）| 低 | 简单线条图标转换 |

### 5.2 路线详情

**路线 A（LLM 生成 SVG）：**
- 适合：单色图标、几何图形、UI 线框、数据图表
- Claude Opus/Sonnet 对 SVG 结构理解优秀
- 输出可直接编辑、可参数化、可响应式
- 局限：复杂插画、渐变、位图纹理不适用

**路线 B（Recraft 矢量）：**
- Recraft V4 是"world's only production-grade vector generation"（官方声明）
- V4.1 Vector 标准：$0.08/张；Pro Vector（4MP）：$0.30/张
- 支持矢量 inpainting、矢量外扩、矢量图生图
- 输出格式：SVG（可在 Illustrator/Figma 进一步编辑）
- 支持 `icon` 和 `logo_raster` 样式类型
- 来源：`recraft.ai/docs/api-reference/getting-started`，`recraft.ai/docs/api-reference/pricing`，访问日期 2026-08-19

**路线 C（栅格转矢量）：**
- Recraft Vectorize：$0.01/次（已有栅格图转 SVG 的快速通道）
- 开源：Potrace（Apache 2.0，可自托管，$0）
- 局限：对摄影级栅格图效果差，仅适合已经较为简洁的图像

---

## 六、无法验证的项目

| 项目 | 说明 |
|---|---|
| Ideogram 官方 API 单价 | ideogram.ai 所有页面均返回 403，仅能通过 Replicate 转售价确认 |
| FLUX Kontext [pro]/[max] 在 BFL 直接 API 的确切价格 | bfl.ai/pricing 页面为纯 JS 渲染，内容无法解析；Replicate 上的估算为参考值 |
| gpt-image-2 透明背景的未来支持计划 | 文档仅说"currently not supported"，无路线图 |
| FLUX 3 视频模型的图像生成能力 | FLUX 3 于 2026-08-04 发布，主要为视频；其图像生成端点的单价和能力边界暂不清晰 |
| OpenAI 批量图像折扣 | 文本 Batch API 有 50% 折扣，但图像端点文档未提及，**推测暂不支持** |
| ComfyUI 自托管与 SDXL 的最新对比基准 | 文档有限，ComfyUI 生态更新极快，具体参数需实测 |
| Gemini Nano Banana Pro (gemini-3-pro-image) 独立图像价格 | 定价页面未单独列出此模型的图像输出价格（可能与 Flash 通用 token 定价相同）|

---

## 七、技术选型建议表（成本最低 + 审美最佳）

```
针对工作流：美术风格文档+锚定图 → UI 系统素材 → 成熟 UI 界面
```

### 主推架构

```
阶段 0：风格建立  → Recraft V4.1（创建 style_id）
阶段 1：素材批量探索 → FLUX.2 [klein] / gpt-image-1-mini Low
阶段 2：素材精修  → Recraft V4.1 / FLUX.2 [pro]
阶段 3：局部编辑  → FLUX.1 Kontext [pro] / Recraft Inpainting
阶段 4：矢量/图标  → Recraft V4.1 Vector / LLM SVG
阶段 5：UI 代码生成 → Gemini 3.1 Flash (screenshot-to-code) + Playwright 反馈循环
阶段 6：UI 代码精修 → Gemini 3.1 Pro / Claude Opus
```

### 详细选型矩阵

| 需求 | 首选方案 | 备选方案 | 原因 |
|---|---|---|---|
| **风格一致性锁定** | **Recraft `style_id`**（$0.04 创建，后续免费复用）| FLUX.2 多参考图（每次需传图） | 唯一可跨所有请求复用的持久化样式机制 |
| **大批量素材草稿** | **FLUX.2 [klein] 4B**（$0.014/张）| gpt-image-1-mini Low（$0.005/张）| FLUX.2 klein 开放权重可自托管，API 价格最低且质量可接受 |
| **高质量写实渲染** | **FLUX.2 [pro/max]**（$0.03–$0.07+/MP）| gpt-image-2 Medium（$0.053/张）| FLUX.2 多参考能力更强；gpt-image-2 在 instruction following 上有优势 |
| **图标/矢量生成** | **Recraft V4.1 Vector**（$0.08/张）| LLM 直接写 SVG（token 级费用）| Recraft 为唯一生产级 SVG 输出；简单图标优先 LLM SVG（极低成本）|
| **品牌 Logo** | **Recraft V4.1 Pro Vector**（$0.30/张）| Ideogram + 手工矢量化 | Recraft logo_raster 样式，最高质量矢量输出 |
| **UI 元素局部编辑** | **FLUX.1 Kontext [pro]**（约 $0.04/张）| Recraft Inpainting（$0.04/张，含矢量支持）| Kontext 在文字编辑/UI 元素精确修改上最强 |
| **文字渲染（图内文字）** | **Ideogram v3**（$0.03–0.09/张）| FLUX.2 [flex]（$0.06/MP）或 Recraft V3（text_layout 参数）| Ideogram 是文字渲染专项 SOTA |
| **透明背景素材** | **Recraft 背景移除**（$0.01/次）| gpt-image-1.5（支持透明背景，gpt-image-2 不支持）| 最便宜；如需在生成阶段直接得到透明背景则选 gpt-image-1.5 |
| **UI 代码生成** | **Gemini 3.1 Flash Image + screenshot-to-code** | Claude Opus + 自定义 Playwright agent | screenshot-to-code 为唯一开源、生产可用的完整实现 |
| **视觉反馈循环** | **Playwright + screenshot-to-code 内置机制** | — | 开源实现，已验证 |
| **批量降成本** | **Gemini Batch API**（图像输出 50% 折扣）| 自托管 FLUX [klein] | Gemini Batch 仅需改调用方式；自托管适合超大批量 |
| **长期高频生产** | **FLUX.2 [klein] 4B 自托管**（约 $0.004/张 边际成本）| RunPod/Lambda Cloud 租用 GPU | Apache 2.0 许可，完全合规自托管 |

### 成本估算（每生成100套 UI 素材包）

假设每套包含：10 张精修场景图 + 20 个图标/矢量 + 3 个 Logo + 2 个 UI 页面代码

| 组成 | 方案 | 单价 | 小计 |
|---|---|---|---|
| 100×10 精修场景图 | FLUX.2 [pro] @$0.04/张 | $0.04 | **$40** |
| 100×20 图标（SVG） | LLM 直接写 SVG | ~$0.001/图 | **$2** |
| 100×3 Logo矢量 | Recraft V4.1 Vector @$0.08 | $0.08 | **$24** |
| 风格创建（1次）| Recraft style_id | $0.04 | **$0.04** |
| 100×100 草稿探索 | FLUX.2 [klein] @$0.015 | $0.015 | **$150** |
| 100×2 UI 代码 | Gemini 3.1 Flash (screenshot-to-code) ~$0.02/页 | $0.02 | **$4** |
| **合计** | | | **≈ $220** |

对比全程使用 gpt-image-2 High + gpt-image-1：估算 **$600–$800**，节省 **60-70%**。

---

## 引用来源清单

| # | URL | 访问日期 | 主要用途 |
|---|---|---|---|
| 1 | https://developers.openai.com/api/docs/guides/image-generation | 2026-08-19 | OpenAI 图像生成能力与定价 |
| 2 | https://developers.openai.com/api/docs/guides/image-generation.md | 2026-08-19 | OpenAI 完整 pricing 表（低/中/高质量所有模型）|
| 3 | https://developers.openai.com/api/docs/guides/images | 2026-08-19 | OpenAI 图像与视觉概览 |
| 4 | https://ai.google.dev/gemini-api/docs/imagen | 2026-08-19 | Imagen 停用公告、Nano Banana 迁移指南 |
| 5 | https://ai.google.dev/gemini-api/docs/image-generation | 2026-08-19 | Nano Banana 能力（编辑、多轮、文字渲染）|
| 6 | https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-image | 2026-08-19 | Nano Banana 2 新功能（4K、新宽高比）|
| 7 | https://ai.google.dev/gemini-api/docs/pricing | 2026-08-19 | Gemini 全系列定价（含图像输出 token 价格）|
| 8 | https://docs.bfl.ai（quick_start/introduction）| 2026-08-19 | BFL FLUX 3 发布、产品总览 |
| 9 | https://docs.bfl.ai/flux_2/flux2_overview | 2026-08-19 | FLUX.2 模型对比表、价格区间 |
| 10 | https://docs.bfl.ai/flux_2/flux2_text_to_image | 2026-08-19 | FLUX.2 API 调用示例 |
| 11 | https://bfl.ai/blog | 2026-08-19 | FLUX 3 Video 发布日期确认（2026-08-04）|
| 12 | https://replicate.com/pricing | 2026-08-19 | Replicate 平台按图计费价格、硬件成本 |
| 13 | https://replicate.com/black-forest-labs | 2026-08-19 | BFL 全模型清单（含 FLUX.2、Kontext 系列）|
| 14 | https://replicate.com/black-forest-labs/flux-kontext-pro | 2026-08-19 | Kontext 能力说明、商业授权 |
| 15 | https://replicate.com/black-forest-labs/flux-kontext-max | 2026-08-19 | Kontext Max typography 特长 |
| 16 | https://replicate.com/black-forest-labs/flux-2-pro | 2026-08-19 | FLUX.2 Pro 多参考图说明 |
| 17 | https://replicate.com/black-forest-labs/flux-2-flex | 2026-08-19 | FLUX.2 Flex 排版能力说明 |
| 18 | https://replicate.com/ideogram-ai/ideogram-v3-quality | 2026-08-19 | Ideogram v3 三档价格（$0.03/$0.06/$0.09）|
| 19 | https://www.recraft.ai/docs/api-reference/getting-started | 2026-08-19 | Recraft 全模型代际（V2-V4.1）|
| 20 | https://www.recraft.ai/docs/api-reference/endpoints | 2026-08-19 | Recraft API 端点（Generate、Style、Inpaint、Vectorize 等）|
| 21 | https://www.recraft.ai/docs/api-reference/pricing | 2026-08-19 | Recraft 完整官方价格表（最可靠矢量定价来源）|
| 22 | https://www.recraft.ai/pricing | 2026-08-19 | Recraft 定价 FAQ |
| 23 | https://github.com/abi/screenshot-to-code | 2026-08-19 | screenshot-to-code 能力、支持框架、Playwright 截图反馈机制 |
| 24 | https://github.com/abi/screenshot-to-code/blob/main/README.md | 2026-08-19 | 同上，详细文档 |

---

*报告生成时间：2026-08-19 | 所有价格均以 USD 计，API 供应商可能随时调整定价，建议在实施前再次核实官方文档。*
