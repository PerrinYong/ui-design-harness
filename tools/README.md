# Tools

Keep this directory nearly empty. Tools handle deterministic mechanics; the Agent retains design judgment.

## `preflight.py`

Verify the environment can run a full delivery (Python, Pillow, Node, Playwright, Chromium, git, template integrity). Every FAIL line includes its fix command:

```powershell
python tools\preflight.py
```

## `deliver.py`

Programmatic entry points for service-driven deliveries (Mode B in `docs/execution-modes.md`). Deterministic only — the Agent runtime stays external:

```powershell
# materialize a workspace from job inputs
python tools\deliver.py init --project my-proj --prompt "..." --style-text "..." --anchor ref1.png

# production frontend: activates the stricter scope/build/test/QA/asset-system gate
python tools\deliver.py init --project my-app --profile production-app --prompt "..." --style-text "..." --anchor ref1.png

# start = UNDERSTAND+DIVERGE
python tools\deliver.py prompt --project my-proj

# after the user selects a direction, record the contact sheet and build visual masters
python tools\deliver.py approve --project my-proj --stage direction --reviewer Perrin `
  --choice "B, merge C's materials" --evidence work\directions.png
python tools\deliver.py prompt --project my-proj --phase master

# after the user accepts at least three visual masters, unlock the full build
python tools\deliver.py approve --project my-proj --stage visual-master --reviewer Perrin `
  --evidence work\home.png --evidence work\flow.png --evidence work\records.png
python tools\deliver.py prompt --project my-proj --phase build

# optionally invoke an external runtime; prompt is sent by stdin and written to {prompt_file}
# the runtime may consume either channel; user text is never interpolated into a shell command
python tools\deliver.py run --project my-proj --agent-cmd 'my-runtime --repo "{repo}" --prompt-file "{prompt_file}"'

# final approval evidence is relative to output/delivery
python tools\deliver.py approve --project my-proj --stage final --reviewer Perrin `
  --evidence ui\screenshots\home.png --evidence ui\screenshots\flow.png `
  --evidence ui\screenshots\records.png

# validate and write manifest.json; complete = technical_complete && visual_accepted
python tools\deliver.py collect --project my-proj

# contract tests
python -m unittest discover -s tests -v
```

## `verify-ui.mjs`

For `production-app`, run the real build and tests, serve the built frontend, then capture and audit every screen declared in `delivery-spec.json`:

```powershell
node tools\verify-ui.mjs http://127.0.0.1:4173/ `
  workspace\my-app\output\delivery\delivery-spec.json `
  workspace\my-app\output\delivery\ui\qa-report.json `
  --build passed --tests passed --flow core-task
```

The report checks browser/network errors, overflow, landmarks and undersized interactive targets. It also executes optional `delivery-spec.json.visual_rules` against real DOM geometry. `deliver.py collect` refuses a production delivery whose build, tests or browser report did not pass.

Supported visual rules:

```json
{
  "visual_rules": [
    { "id": "hero-cta", "type": "no-overlap", "a": "[data-ui='hero']", "b": "[data-ui='primary-action']" },
    { "id": "hero-cta-gap", "type": "gap", "a": "[data-ui='hero']", "b": "[data-ui='primary-action']", "axis": "vertical", "min": 12, "max": 72 },
    { "id": "tabbar-bottom", "screen": ["home", "records"], "type": "edge-alignment", "selector": "[data-ui='tabbar']", "edge": "bottom", "tolerance": 2 },
    { "id": "cta-visible", "type": "within-viewport", "selector": "[data-ui='primary-action']" }
  ]
}
```

Rules can be scoped with `screen` and `viewport` as a string or array. They protect an already-decided composition contract; they do not judge beauty.

Run deterministic layout-rule tests with:

```powershell
npm test --prefix tools
```

## `images.py`

One dependency:

```powershell
python -m pip install -r tools\requirements.txt
```

Commands:

```text
info           inspect dimensions, mode, alpha and bytes
contact-sheet  arrange files or one-level directories for visual comparison
trim           remove transparent or near-uniform borders
convert        change format and optionally downscale without upscaling
```

Run `python tools\images.py <command> --help` for options.

## `capture-page.mjs`

Capture a running UI at a known viewport so a multimodal Agent can inspect the actual result:

```powershell
npm install --prefix tools
npx --prefix tools playwright install chromium

node tools\capture-page.mjs http://localhost:3000 work\home-desktop.png `
  --width 1440 --height 1000 --full-page
```

Useful options:

```text
--wait-for <selector>       wait for important UI to become visible
--delay <milliseconds>      allow deterministic animations/data to settle
--theme light|dark          emulate the desired color scheme
--device-scale-factor <n>   capture at a higher pixel density
```

The project still owns how its application is built and served. This script only opens a URL and captures it.

Add another tool only when the same mechanical operation has become a real repeated cost. Do not put design judgment, workflow state, prompt libraries, or project architecture here.
