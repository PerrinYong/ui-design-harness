# 执行方式（Execution Modes）

本工程的执行方式收敛为两种模式。两种模式共享同一个核心，只是驱动方不同。

```text
                    共享核心（本仓库）
        workspace 契约 + docs/pipeline.md + prompts/ + tools/
                    ↑                        ↑
        Mode A：Agent Harness       Mode B：程序接口（服务）
        人直接驱动 Agent             独立站/程序驱动 Agent
```

## 共享核心：四个稳定契约

无论哪种模式，系统只依赖三个契约。其余一切（Agent 选择、模型路由、生成细节）都是可替换的实现。

### 1. 输入契约（workspace）

```text
workspace/<project>/
|-- brief.md      # 做什么（prompt 落点）
|-- style.md      # 美术风格与基调描述
|-- anchors/      # 锚定图
|-- work/         # 过程区
`-- output/       # 结果区
```

### 2. 过程契约（pipeline + prompts）

`docs/pipeline.md` 的五阶段视觉闭环 + `prompts/` 三个核心提示。Agent 是可替换的执行引擎（Codex / Copilot / Claude / 未来任何 runtime）。

### 3. 交付契约（UI Canvas）

交付物是一个 **UI Canvas**：类似 Figma 前端设计成品——包含元素、元素的组织布局与样式，且可直接在浏览器打开与交付。

```text
output/delivery/
|-- DESIGN.md          # 设计系统（tokens + 视觉理由）
|-- ui/                # Canvas 本体：HTML/CSS（DOM 即元素树，样式即视觉规格）
|   `-- *.png|webp     # 各视口截图
|-- assets/            # 从实际 UI 归集的素材（SVG/PNG/WebP）
|-- README.md          # 使用说明
`-- manifest.json      # 机器可读清单（tools/deliver.py collect 生成）
```

选择 HTML/CSS 作为 Canvas 载体的原因：DOM 天然是「元素 + 组织布局 + 样式」的结构化表达，可渲染、可检查、可局部编辑、可导出截图，且与 DesignAsCode 研究路线一致。未来如需 Figma 文件，可在此契约上增加导出适配器，而不改变核心。

HTML/CSS UI Canvas 不自动等于生产 App。用户要求“可上线 App 前端”时必须选择 `production-app` profile，执行 [交付标准](delivery-standard.md) 中的源码、路由、状态、构建、测试、浏览器 QA 与资产系统门槛。

`manifest.json` 使交付可被程序消费（独立站渲染预览、打包下载、计费核对）：

```json
{
  "schema": 2,
  "project": "my-proj",
  "generated_at": "2026-08-19T12:00:00Z",
  "technical_complete": true,
  "visual_accepted": true,
  "complete": true,
  "missing": [],
  "technical_missing": [],
  "visual_missing": [],
  "design": "DESIGN.md",
  "pages": ["ui/index.html"],
  "screenshots": ["ui/home-desktop.png", "ui/home-mobile.png"],
  "invalid_screenshots": [],
  "assets": ["assets/hero.webp"],
  "files": [{ "path": "ui/index.html", "bytes": 8421, "sha256": "..." }]
}
```

### 4. 人审契约（review ledger）

`review.json` 只记录三次明确的人类决定：方向选择、视觉母版接受、最终视觉接受。每条视觉证据带 SHA-256；验收后截图发生变化时，`visual_accepted` 会失效。Agent 可以准备证据，但不得自行记录批准或从锚定图推断批准。

## Mode A — Agent Harness（当前主用）

人把本仓库作为 Agent 的工作目录，直接用 Prompt 驱动。

1. `python tools/preflight.py` 确认环境；
2. 复制模板建 workspace，填 `brief.md` / `style.md` / `anchors/`；
3. 在仓库根启动 Codex / Copilot / Claude 等 Agent（自动读取 `AGENTS.md`）；
4. 使用 `docs/user-guide.md` §3 的三次核心输入驱动交付；
5. 验收 `output/delivery/`，可用 `python tools/deliver.py collect --project <name>` 生成/校验 manifest。

适用：日常交付、V1 商业验证期（人 + Agent 半自动接单）。

## Mode B — 程序接口（独立站预留）

独立站（或任何程序）通过 `tools/deliver.py` 的三个入口驱动同一核心。入口既是 CLI 也可 `import`。

```text
用户在独立站输入 prompt + 风格描述 + 锚定图
        ↓
[1] deliver.py init      —— 物化 workspace（写入 brief/style/anchors + .job.json），明确 ui-canvas 或 production-app
        ↓
[2] deliver.py prompt    —— 按 start / master / build / review 输出受门禁约束的提示
        ↓
    编排器把提示交给 Agent runtime 执行
    （Prompt 通过 stdin 或 prompt 文件传入；runtime 可替换，不属于本契约）
        ↓
[3] deliver.py approve   —— 编排器只在收到用户明确回复后记录方向、母版或最终批准
        ↓
[4] deliver.py collect   —— 分别校验 technical_complete 与 visual_accepted，生成 manifest.json
        ↓
独立站读取 manifest 渲染预览 / 打包下载
```

设计边界（刻意保持）：

- **本仓库不内嵌 Agent runtime**——runtime 是市场上进化最快的部件，通过命令行/API 外接；
- **deliver.py 只做确定性工作**：物化输入、输出标准提示、记录外部人审决定、校验与清点交付；它不做审美判断；
- **Runtime 不从命令行接收用户文本**：`run` 同时通过 stdin 和 `{prompt_file}` 提供 Prompt，以参数数组启动并禁用 shell，避免把用户输入拼进进程命令行；
- **人审发生在编排层、证据落在工程内**：独立站负责显示 contact sheet、母版与最终截图，并仅在用户点击确认后调用 `approve`；`review.json` 是可审计快照，不是自动审美评分；
- 并发、队列、计费、沙箱隔离属于独立站编排器（见 `docs/product-blueprint.md` §4 后端架构），不属于本仓库。

## 两种模式的关系

Mode A 是 Mode B 的手动执行形态：同一 workspace、同一 pipeline、同一交付契约。用 Mode A 验证质量与打磨提示，Mode B 的编排器只是把「人做的三次输入」程序化。任何在 Mode A 中的改进（提示、路由、工具）自动惠及 Mode B。

程序入口的契约测试位于 `tests/test_deliver.py`，覆盖初始化、锚图可解码性、分阶段提示、人审顺序、证据哈希失效、交付完整性、manifest、打包、项目路径边界和无 shell Runtime 调用。上线集成前运行：

```powershell
python -m unittest discover -s tests -v
```
