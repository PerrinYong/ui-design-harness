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

# print the standard driving prompt (start = UNDERSTAND+DIVERGE; continue = BUILD..DELIVER)
python tools\deliver.py prompt --project my-proj
python tools\deliver.py prompt --project my-proj --phase continue --direction "B, merge C's materials"

# optionally invoke an external runtime; prompt is sent by stdin and written to {prompt_file}
# the runtime may consume either channel; user text is never interpolated into a shell command
python tools\deliver.py run --project my-proj --agent-cmd 'my-runtime --repo "{repo}" --prompt-file "{prompt_file}"'

# validate the delivery and write manifest.json (exit 0 = complete)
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

The report checks browser/network errors, overflow, landmarks and undersized interactive targets. `deliver.py collect` refuses a production delivery whose build, tests or browser report did not pass.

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
