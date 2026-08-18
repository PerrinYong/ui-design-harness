# UI Design Harness

一个极简的 Agent-first UI Creative Workspace。

它不管理 Agent，不编码固定设计流程，也不把审美转换成 Schema。它只为 Codex、Claude、ChatGPT 等多模态 Agent 提供：

```text
Context + Tools + Workspace
```

目标是让 Agent 以产品 Brief、美术风格文档和锚定图为起点，自由研究、想象、生成、编辑、编程、观察和迭代，最终得到完整的 UI 素材与成熟界面。

## 核心模型

整个工程只有五个概念：

```text
BRIEF + STYLE + ANCHORS -> WORK -> OUTPUT
```

- `brief.md`：产品、用户、目标、平台和真实约束。
- `style.md`：原始美术方向、审美基线和持续积累的偏好。
- `anchors/`：锚定图与其他多模态参考。
- `work/`：完全自由的创作区，允许草稿、失败、发散和临时工具。
- `output/`：当前值得继续使用的 UI 素材和界面。

原始风格信息和图片比二次结构化数据更重要。Agent 直接理解它们，不要求先生成 style kernel、manifest、分析报告、状态或评分。

## Workspace

```text
workspace/
|-- _template/
|   |-- brief.md
|   |-- style.md
|   |-- anchors/
|   |-- work/
|   `-- output/
|       |-- assets/
|       `-- ui/
`-- <project>/
    `-- ...
```

复制模板即可开始：

```powershell
Copy-Item -Recurse workspace\_template workspace\my-project
```

把项目需求写入 `brief.md`，把总体美术风格类型与基调写入 `style.md`，把图片放入 `anchors/`，然后直接向 Agent 描述创作目标。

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

`tools/` 只收纳模型反复执行起来麻烦、但结果确定的微型工具，例如拼接 contact sheet、裁剪、去白边、格式转换或网页截图。

初始不提供统一 CLI、Prompt Compiler、Workflow Engine 或 Asset Registry。遵循 **Three strikes, then automate**：同一种机械操作真实重复出现后，再增加最小工具。

## 媒介选择

- 精确几何、排版、控件、语义图标和功能界面优先使用代码或 SVG。
- 纹理、材质、装饰、插画和复杂主视觉适合生成模型。
- 页面必须运行或实际查看，再由多模态 Agent 观察并迭代。
- 能局部修改就不整体重生成；方向本身错误时则允许大胆推翻。

## Lovart 启发

借鉴 Lovart 的是 reference-aware creation、多方向并置、跨媒介创作、局部编辑和视觉反馈循环，而不是它作为 SaaS 所需的项目数据库、工作流 UI、权限、任务状态和云资产管理。

本工程不复制 Lovart 产品。filesystem、Git、shell 与通用 Agent Runtime 已经替代了大部分平台层。
