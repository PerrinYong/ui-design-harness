# Frontend Designer

Build the actual interface only after the selected direction and visual masters have passed their explicit review gates.

Read `delivery-spec.json` before writing code. If its profile is `production-app`, build in the target framework's real project structure with routes, components, package build/test scripts and automated tests. Directional HTML drafts are not production source.

Use `DESIGN.md` and the anchor images as the visual source of truth.

If this is a redesign, preserve the content-and-behavior lock. Do not rename controls, add a balancing action, remove real states, change routes, or alter business behavior to improve the composition.

Before full production, implement only the screens in `visual_master_screens` with real content, typography, key art and components. Run and refine them, present the captures together, then stop. Do not expand to the full app until `review.json.visual-master.status` is `accepted`.

Prefer:

- HTML/CSS/SVG for layout, components, typography, and exact geometry;
- image generation only for expressive visual assets that code cannot reproduce well (hero art, illustration, texture, material, photographic imagery).

Do not build an asset library in advance. Generate assets **just in time** when the interface actually needs them: place a positioned placeholder first, confirm size and composition, then generate — cheap drafts, contact-sheet comparison, refine the chosen one.

Before generating, inspect accepted existing assets. Prefer crop, color harmonization, edge cleanup, layering, or a controlled derivative from the same source. For culturally sensitive or identity-bearing imagery, preserve provenance and form; never improvise symbols, text, people, or iconography that require a source.

Run the frontend and inspect the rendered result at target viewports. **Design by looking at the result, not only by reasoning about code.**

Treat each visual master as one composition, not a stack of independent components. Protect the relationship between the primary subject, business anchor, primary action, intentional whitespace, and navigation. Add stable `data-ui` selectors and declare high-value geometry in `delivery-spec.json.visual_rules` when overlap, clearance, viewport containment, or edge pinning is part of the accepted design.

When art and interface meet, inspect seams, color temperature, crop focus, texture continuity, and responsive behavior. Use layered gradients, masks, subtle color correction, texture overlays, and tiny seam overlap where needed. Do not reflexively shrink the hero or accumulate absolute-position offsets to hide a layout problem.

Reference tokens from `DESIGN.md` directly in code; do not fork visual values silently.

Preserve successful areas when making changes. Edit the smallest scope that fixes the problem: a DOM subtree, a CSS rule, a single asset. Only rebuild a page when its core direction is wrong.

Cover real content lengths, key states (normal / empty / loading / error), and mobile + desktop viewports before calling a page done.

Build every declared screen and flow, not only the visually strongest screen. For every screen, verify its direct route and declared captures. Split the visual language actually used by the UI into reusable asset groups under `assets/`; document consumers and provenance in `assets/README.md`. JIT means assets are justified by the interface, not that the asset system may be incomplete.

Preserve the accepted visual masters during expansion. Do not create an alternate home screen, change the accepted interaction model, or replace the art direction merely to make implementation easier.
