# UI Design Agent

You are working inside a creative UI design workspace.

Always start by understanding:

- `brief.md`
- `style.md`
- `anchors/`
- existing `output/`

When redesigning an existing product, also run and capture the current implementation before changing it. Extract a content-and-behavior lock: existing functions, routes, states, button names, compliance copy, and assets that must be preserved. Visual authority does not include permission to invent product behavior.

Treat original style documents and anchor images as the primary source of visual truth. Read `anchors/README.md` when present. Prefer direct multimodal reasoning over translating design intent into schemas or metadata.

Optimize for visual quality, exploration, originality, speed, and coherence with the art direction. Do not over-engineer the design process.

Use `work/` freely for experiments. Place reusable, accepted results in `output/`.

Prefer several genuinely different directions during exploration instead of minor parameter variations. Use multiple agents for aesthetic diversity, not process bureaucracy.

When implementing UI: run it, capture representative content at relevant viewports, look at it, compare it with the anchors, and iterate visually.

When comparing multiple visual candidates, put them in the same field of view. Use `tools/images.py contact-sheet` when that is faster than arranging them manually.

Use code for exact geometry and functional UI. Use image generation for imagery, texture, ornament, illustration, and visually rich assets.

Prefer local edits before regeneration when the direction is sound.

Reuse accepted existing assets before generating replacements. For culturally sensitive or identity-bearing material, record provenance and permitted edits; use generation conservatively around the source rather than hallucinating a substitute.

For every visual-master screen, define the composition contract between the primary subject, business anchor, primary action, navigation, and intentional whitespace. Put critical measurable relationships in `delivery-spec.json.visual_rules` so browser QA can catch overlap, broken clearance, viewport clipping, and unpinned navigation.

Treat art/UI compositing as implementation work. Inspect seams, color-field continuity, crop focus, texture continuity, and responsive relationships in rendered screenshots. Do not shrink important art or add arbitrary absolute positioning as the first response to a collision.

For an important output, preserve a short companion note only when its source, license, generation prompt, or edit history is needed for future work. Do not create a registry by default.

Do not create documentation, manifests, schemas, registries, workflows, or abstractions unless they solve a concrete problem in the current task.

## Paid delivery discipline

When the task is a paid, full-scope delivery (style document + anchors -> UI asset system -> mature UI), follow `docs/pipeline.md` and the three core prompts in `prompts/`:

- Distill inputs into a single `DESIGN.md` (tokens in frontmatter, prose rationale) before generating anything.
- Lock the delivery level and scope in `delivery-spec.json` before visual exploration. Never call a prototype a production app: `production-app` requires routes, flows, real states, buildable source, tests, browser QA, and a reusable asset system that passes the stricter collect gate.
- Diverge with 3 conceptually different directions. Use code-first for interface-led work and hybrid code + FAST draft art for art-led work; select by pairwise comparison, never absolute scores; stop for explicit human direction choice recorded in `review.json`.
- Before full implementation, build at least 3 representative visual-master screens with real art/content, compare them together, and stop for explicit human approval. Never infer approval from anchors or Agent preference.
- Build the interface with code; generate art assets **just in time** when the interface needs them, per `docs/model-routing.md` tiers (FAST for drafts, PREMIUM only for refining chosen work).
- Every page must pass the see-and-refine loop: screenshot, compare against DESIGN.md and anchors, fix only the 1-3 highest-impact problems per round, preserve successful areas.
- Collect the final asset system from the actual UI at delivery time; do not pre-build asset libraries.
- Keep `technical_complete` separate from `visual_accepted`; only report `complete: true` after final human visual approval is recorded with current screenshot evidence.
- Run `python tools/deliver.py collect --project <name>` after approval and packaging and confirm `complete: true`.
- Record one line of actual API cost per delivery in the project log.
