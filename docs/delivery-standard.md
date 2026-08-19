# Delivery Standard

本工程明确区分两种交付等级，避免把“视觉上像 App 的页面”误报为“可交付 App 前端”。

## `ui-canvas`

用于方向选择、设计评审、可交互原型和 DesignAsCode 成品。它可以是轻量 HTML/CSS/JS，`complete: true` 只表示设计交付包结构完整，不表示能直接进入生产发布。

## `production-app`

用于用户明确要求“小程序 / App 前端、可上线、可接后端或生产代码”的任务。开始时使用：

```powershell
python tools\deliver.py init --project my-app --profile production-app --prompt "..."
```

Agent 必须先填写 `delivery-spec.json`，再开始视觉发散。最小结构：

```json
{
  "schema": 1,
  "profile": "production-app",
  "screens": [
    {
      "id": "home",
      "route": "/",
      "selector": "main[data-screen='home']",
      "captures": ["ui/screenshots/home-mobile.png", "ui/screenshots/home-desktop.png"]
    }
  ],
  "flows": [{ "id": "core-task", "steps": ["home", "form", "success"] }],
  "viewports": [
    { "name": "mobile", "width": 390, "height": 844 },
    { "name": "desktop", "width": 1440, "height": 1000 }
  ],
  "required_states": ["normal", "loading", "empty", "error"],
  "asset_groups": ["brand", "icons", "art", "ornaments"]
}
```

## 生产 App 的交付结构

```text
output/delivery/
|-- DESIGN.md
|-- delivery-spec.json
|-- README.md
|-- assets/
|   |-- README.md       # 每组资产的消费者、变体、来源/提示和许可
|   |-- brand/
|   |-- icons/
|   |-- art/
|   `-- ornaments/
`-- ui/
    |-- package.json    # 至少 build/test scripts
    |-- src/            # 目标技术栈的真实源码、路由和组件
    |-- tests/          # 自动化测试
    |-- screenshots/    # 与 delivery-spec 一一对应
    `-- qa-report.json  # build/tests/browser 的确定性证据
```

资产组不是数量 KPI。每个素材必须有实际 UI 消费者；同一扁平 Hero 不能同时冒充画卷、香器、纹理与组件素材。需要独立布局或动画控制的对象应拆成透明图层或代码原生资产。

## 浏览器 QA

先运行项目的 build 与 test，再启动构建产物，执行：

```powershell
node tools\verify-ui.mjs http://127.0.0.1:4173/ `
  workspace\my-app\output\delivery\delivery-spec.json `
  workspace\my-app\output\delivery\ui\qa-report.json `
  --build passed --tests passed --flow core-task
```

工具会逐个打开声明的 screen/viewport、生成对应截图，并检查：

- console、page 与 HTTP 4xx/5xx 错误；
- 横向溢出；
- `main` 与页面标题是否存在；
- 可见交互目标尺寸（`production-app` 中任一尺寸小于 40px 会失败）；
- 每个 screen 是否产生可解码截图。

## 最终机器门

```powershell
python tools\deliver.py collect --project my-app
```

`production-app` 只有在以下证据同时存在时才会得到 `complete: true`：

- 至少 3 个明确 screen 和 1 条端到端 flow；
- mobile + desktop 视口，normal/loading/empty/error 状态契约；
- 每个 screen 的声明截图存在；
- 至少 3 个非空、具有真实消费者的资产组及 `assets/README.md`；
- package build/test scripts、真实 `src/` 与 `tests/`；
- QA 报告中的 build、tests、browser 均为 passed，且没有 errors。
- QA 报告覆盖 delivery-spec 中声明的全部 screen 与 flow。

机器门只能证明工程证据完整，不能替代 Human 对审美、产品范围和业务正确性的验收。方向选择与最终验收仍是两个强制的人审门。
