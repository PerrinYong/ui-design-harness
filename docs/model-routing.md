# Model Routing

按能力与价格选择模型的路由表。价格与能力核验日期：**2026-08-19**，行情变化时更新本表即可，管线文档不用改。

## 图像生成/编辑

| 用途 | 首选 | 价格 | 备选 | 备注 |
|---|---|---|---|---|
| 草稿/发散 | FLUX.2 [klein] | $0.014/张 | gpt-image-mini low $0.005 | klein 开放权重（Apache 2.0）可自托管至 ~$0.004/张 |
| 高质精修（场景/纹理） | FLUX.2 [pro] | 从 $0.03/MP | gpt-image-2 medium $0.053 | FLUX 支持最多 8 张参考图，多参考一致性最强 |
| 最高质量 | FLUX.2 [max] | 从 $0.07/MP | gpt-image-2 high $0.211 | 含 grounding search |
| 局部编辑 | FLUX.1 Kontext [pro] | ~$0.04/张 | Recraft inpaint $0.04 | 文字编辑/元素精确修改最强 |
| 矢量插画/品牌图形 | Recraft V4.1 Vector | $0.08/张 | Pro Vector $0.30（4MP） | 唯一生产级 SVG 生成 |
| 风格锁定 | Recraft style_id | $0.04/次（创建后免费复用） | FLUX 多参考（每次传图） | 1–5 张参考图；跨请求持久复用的唯一机制 |
| 图内文字 | Ideogram v3 | $0.03–0.09/张（Replicate） | FLUX.2 [flex] $0.06/MP | 文字渲染 SOTA；官方 API 价未验证 |
| 背景移除 | Recraft | $0.01/次 | gpt-image-1.5（生成期透明） | gpt-image-2 不支持透明背景 |
| 矢量化 | Recraft Vectorize | $0.01/次 | Potrace（免费自托管） | 仅适合简洁图形 |
| 放大 | Recraft Crisp | $0.004/次 | Creative Upscale $0.25 | |

## 代码/文本

| 用途 | 路线 | 备注 |
|---|---|---|
| 语义图标 / UI 元素 / 图表 | LLM 直接写 SVG | 成本近零、可参数化；复杂插画不适用 |
| UI 布局初稿 | 廉价档（Gemini Flash 级） | 结构与信息层级验证 |
| UI 视觉精修 | 高阶档（Claude / Gemini Pro 级） | 只在结构确认后使用 |
| 视觉评审 | 当前会话的多模态 Agent | 看 contact sheet 与截图，逐维度评 |

## 降本手段

| 手段 | 效果 |
|---|---|
| 分级路由（草稿廉价/精修高价） | 相对全程高价省 60–70% |
| Gemini Batch 模式 | 图像输出五折（$30/1M tokens） |
| Recraft style_id 复用 | 风格上下文零边际成本 |
| 局部编辑代替重生成 | Erase region 低至 $0.002/次 |
| 自托管 FLUX.2 [klein] 4B | 边际 ~$0.004/张（~13GB VRAM），适合大批量 |

## 已知限制（2026-08）

- gpt-image-2：不支持透明背景；品牌元素一致性官方承认有局限；
- Gemini image：无 mask inpaint 端点（文字描述编辑）；全部输出含 SynthID 水印；
- Ideogram 官方 API 价格无法验证（仅 Replicate 转售价）；
- OpenAI 图像端点无批量折扣（文本 Batch 有）。
