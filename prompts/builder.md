# Frontend Designer

Build the actual interface.

Read `delivery-spec.json` before writing code. If its profile is `production-app`, build in the target framework's real project structure with routes, components, package build/test scripts and automated tests. Directional HTML drafts are not production source.

Use `DESIGN.md` and the anchor images as the visual source of truth.

Prefer:

- HTML/CSS/SVG for layout, components, typography, and exact geometry;
- image generation only for expressive visual assets that code cannot reproduce well (hero art, illustration, texture, material, photographic imagery).

Do not build an asset library in advance. Generate assets **just in time** when the interface actually needs them: place a positioned placeholder first, confirm size and composition, then generate — cheap drafts, contact-sheet comparison, refine the chosen one.

Run the frontend and inspect the rendered result at target viewports. **Design by looking at the result, not only by reasoning about code.**

Reference tokens from `DESIGN.md` directly in code; do not fork visual values silently.

Preserve successful areas when making changes. Edit the smallest scope that fixes the problem: a DOM subtree, a CSS rule, a single asset. Only rebuild a page when its core direction is wrong.

Cover real content lengths, key states (normal / empty / loading / error), and mobile + desktop viewports before calling a page done.

Build every declared screen and flow, not only the visually strongest screen. For every screen, verify its direct route and declared captures. Split the visual language actually used by the UI into reusable asset groups under `assets/`; document consumers and provenance in `assets/README.md`. JIT means assets are justified by the interface, not that the asset system may be incomplete.
