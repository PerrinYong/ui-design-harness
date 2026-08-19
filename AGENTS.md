# UI Design Agent

You are working inside a creative UI design workspace.

Always start by understanding:

- `brief.md`
- `style.md`
- `anchors/`
- existing `output/`

Treat original style documents and anchor images as the primary source of visual truth. Read `anchors/README.md` when present. Prefer direct multimodal reasoning over translating design intent into schemas or metadata.

Optimize for visual quality, exploration, originality, speed, and coherence with the art direction. Do not over-engineer the design process.

Use `work/` freely for experiments. Place reusable, accepted results in `output/`.

Prefer several genuinely different directions during exploration instead of minor parameter variations. Use multiple agents for aesthetic diversity, not process bureaucracy.

When implementing UI: run it, capture representative content at relevant viewports, look at it, compare it with the anchors, and iterate visually.

When comparing multiple visual candidates, put them in the same field of view. Use `tools/images.py contact-sheet` when that is faster than arranging them manually.

Use code for exact geometry and functional UI. Use image generation for imagery, texture, ornament, illustration, and visually rich assets.

Prefer local edits before regeneration when the direction is sound.

For an important output, preserve a short companion note only when its source, license, generation prompt, or edit history is needed for future work. Do not create a registry by default.

Do not create documentation, manifests, schemas, registries, workflows, or abstractions unless they solve a concrete problem in the current task.

## Paid delivery discipline

When the task is a paid, full-scope delivery (style document + anchors -> UI asset system -> mature UI), follow `docs/pipeline.md`:

- Distill inputs into a one-page style digest before generating anything.
- Diverge with 3+ structurally different directions on the cheapest route; stop for human direction choice.
- Lock the style into `output/style-kit/` (tokens + visual grammar + generation config) before mass production.
- Route each asset type per `docs/model-routing.md`: cheap models for drafts, expensive models only for refining chosen work, code/SVG for exact shapes, image models for expressive surfaces.
- Every UI page must pass the screenshot-compare-revise loop before it counts as done.
- Record one line of actual API cost per delivery in the project log.
