# Falling-sand sandbox: local model coding test

Based on an analysis of https://devdynaf.github.io/falling-sand/ (v11.0, 2026-11-30). That page is a single self-contained HTML file of about 320 KB with one ~210 KB inline script, a 320×180 `Uint8Array` cell grid, 41 elements, 5×5 dirty chunks, and a canvas drawn through `ImageData`/`Uint32Array`.
The prompt asks for an original build in the same genre. It doesn't copy the site's code, name or look.

Paste everything between the two lines into the model, with Thinking set to High (or Default for Bonsai). Allow a long answer: 32K+ output tokens.

---

Build a complete falling-sand particle physics sandbox as ONE self-contained `index.html` file (HTML + CSS + JavaScript inline, no external libraries, no build step, no network requests). It must run by double-clicking the file in a current desktop browser.

## Simulation core
- A cellular-automaton grid of **320×180 cells** stored in typed arrays: `Uint8Array` for the element id per cell, a second `Uint8Array` for per-cell data (lifetime, colour variation, fuse state), and an "updated this frame" marker so a particle moves at most once per step.
- Draw by writing one 32-bit colour per cell into an `ImageData` buffer, put it on a 320×180 canvas, and scale it up with CSS using `image-rendering: pixelated`. Give each particle a slight random colour variation picked when it's spawned.
- Scan bottom-to-top. Alternate the horizontal scan direction every frame so liquids and powders don't drift to one side.
- Use a fixed-timestep loop (`requestAnimationFrame` + accumulator) at a 60 Hz simulation rate with speed options 0.5×, 1× and 2×. Add Pause, and Step (advance exactly one frame while paused).
- Performance target: 60 FPS with 20,000+ active particles. Only simulate regions that changed: split the grid into 5×5-cell chunks and skip chunks that have been idle for a frame.
- Add a 1-cell indestructible border around the grid.

## Movement classes
- **Static solids**: never move.
- **Powders**: fall straight down, else diagonally down-left or down-right at random. They sink through lighter liquids by swapping places.
- **Liquids**: fall down, then diagonally, then spread sideways several cells per step. Each has a density, and denser liquids sink below lighter ones by swapping.
- **Gases**: rise, drift sideways randomly, and fade after a lifetime.
- **Wind**: a global setting (calm, left or right at two strengths) that biases sideways drift. Gases and light powders respond most, and dense materials barely at all.

## Elements (41), grouped in the palette exactly like this
**Solids:** Wood (flammable, burns to ash), Stone (acid eats it), Brick (resists acid and blasts), Metal (conducts Spark), Ice (freezes neighbouring water, melts near heat, salt melts it fast), Glass (acid- and blast-proof), Obsidian (very blast-resistant), Fuse (a slow-burning cord. Fire or Spark lights it, a burning front crawls along connected fuse cells and detonates explosives at the end. Water doesn't stop it, and acid cuts it).
**Powders:** Sand, Dirt (seeds grow in it), Snow (melts near heat), Salt (dissolves in water into Saltwater, melts ice), Mud (water + sand makes it, and it creeps slowly), Clay (fire bakes it into Brick), Pumice (floats on every liquid), Gunpowder (chain-detonates in medium blasts), Ash, C-4 (stable explosive that detonates on Fire or Spark), Thermite (Spark ignites it into a white-hot burn that cuts through stone and metal, and water can't stop it), Gold (densest of all: sinks through everything, immune to acid, lava and blasts).
**Liquids:** Water (freezes next to ice, boils into Steam near fire or lava, turns lava into Obsidian), Saltwater, Oil (floats on water, very flammable, smokes when burning), Slime (thick, slow, sinks in water, smothers fire), Acid (dissolves most things including itself over time, but not Glass, Brick or Gold), Nitro (detonates on impact after a fall, or on heat), Lava (ignites flammables, melts snow and ice, turns sand into Glass, cools into Obsidian with water).
**Gases:** Steam (rises and condenses back into water), Methane (rises, ignites into a fireball), Cloud (drifts and rains water below it), Smoke (from burning oil, wood and plants, rises, drifts on the wind and fades).
**Energy & life:** Fire (short lifetime, flickers, ignites flammables, melts ice, boils water), Spark (an electric pulse that travels along Metal without destroying it, and ignites or boils what it touches), Virus (converts plants, wood and algae, while fire and acid kill it), Plant (grows into adjacent water, burns easily), Seed (falls, and sprouts into Plant when touching water or dirt), Algae (spreads slowly through still water), Firework (a static rocket: Fire or Spark lights it, a short fuse delay passes, it launches upward, then bursts into coloured sparks).
**Tools:** Eraser (removes particles, and right-click always erases), Void (permanently deletes anything that touches it), Clone (the first element that touches it becomes its pattern, and it emits that element forever).

Explosions: one shared `explode(x, y, radius)` with per-element blast resistance, used by Gunpowder (medium radius, chains to nearby gunpowder), C-4 (large), Nitro (large) and Fireworks. Blasts replace destroyed cells with Fire and Smoke and throw nearby loose particles outward.

## Interface (dark theme, monospace accents, responsive)
- Canvas on the left, sidebar on the right. On narrow screens, stack them.
- **Stats overlay** on the canvas: FPS, particle count, brush size, wind state, grid size.
- **Palette**: a search box (focus it with `/`) that filters elements by name, category headings with element counts, and one button per element with a small inline-SVG icon in the element's colour, its name, and its keyboard shortcut. Selecting an element shows a one-line description under the palette.
- **Brush**: a circular brush, size 1–20 cells. Mouse wheel over the canvas changes the size, and `[` / `]` do too. Show a brush outline that follows the cursor. While dragging, interpolate between mouse positions so fast strokes leave no gaps. Left button paints and right button erases. Add touch support (one finger paints).
- **Controls**: Pause, Step, Speed (cycles 0.5×/1×/2×), Reset (clears the grid), and a Wind slider or cycle button.
- **Keyboard**: Space pauses, `.` steps, `X` clears, `K` cycles wind, `I` toggles a picker (click a cell to select its element), `/` searches. Letter shortcuts select elements: S Sand, D Dirt, W Water, O Oil, A Acid, N Nitro, L Lava, F Fire, P Plant, B Brick, M Metal, U Fuse, C Clay, G Gunpowder, T Thermite, E Eraser, V Void. Ignore shortcuts while typing in the search box.
- **Save/Load**: Save serializes the grid into `localStorage` using run-length encoding, and Load restores it. Autosave every 30 s.
- **PNG**: export the current canvas, scaled ×4 with nearest-neighbour, as a downloaded `.png`.
- **Record**: capture the canvas with `MediaRecorder` to a `.webm` download, with a choice of 15 s, 30 s or 60 s limits.
- **Toasts**: brief messages for actions ("Sandbox saved", "Picked: Lava", and so on).

## Scenarios (buttons that reset and build a preset scene)
Build at least six, using fill-rectangle and fill-circle helpers:
1. **Volcano**: a stone base, a dirt mountain, a lava chamber that erupts periodically.
2. **Lake**: terrain with a basin of water, plants on the shore.
3. **Rain**: clouds over hills.
4. **Demolition**: brick towers wired with fuse to C-4 charges, with a spark at the start of the fuse.
5. **Circuits**: metal wires carrying sparks into gunpowder and fireworks.
6. **Garden**: dirt beds, seeds, a water source made with Clone.
Start the app with one scenario already running, so the first view isn't empty.

## Quality bar
- No console errors. Every element listed above must appear in the palette and behave as described.
- Keep reactions probabilistic (for example, fire spreads with a per-step chance) so behaviour looks organic, not grid-aligned.
- Organize the code into clear sections: constants and element table, grid helpers, per-element update functions, explosion, rendering, input, UI, scenarios, save/load/record.
- Output the complete file in one code block. No placeholders, no "TODO", no "rest of the code here".

---

## Scoring checklist (fill in per run)

Record the model, profile, context, thinking level, prompt and output token counts, time to first token, decode tok/s, and whether generation hit the length cap.

| # | Check | Points |
|---|---|---:|
| 1 | Opens with no console errors, and a scenario is running on load | 10 |
| 2 | 320×180 typed-array grid, pixelated scaling, steady FPS shown | 5 |
| 3 | Powders pile up and slide. Liquids level out. Gases rise and fade | 10 |
| 4 | Density: oil floats on water, sand and gold sink, pumice floats | 5 |
| 5 | All 41 elements in 6 grouped categories, with icons, search and descriptions | 10 |
| 6 | Fire spreads to wood, oil and plants, and leaves ash and smoke | 5 |
| 7 | Lava + water → obsidian/steam, and lava + sand → glass | 5 |
| 8 | Ice freezes water, salt melts ice, and water + salt → saltwater | 5 |
| 9 | Spark travels along metal and sets off C-4 or gunpowder | 5 |
| 10 | Fuse burns along its length and detonates a charge | 5 |
| 11 | Explosions use per-element resistance (glass, obsidian and gold survive) | 5 |
| 12 | Plants and seeds grow, algae spreads, virus infects and fire cures it | 5 |
| 13 | Clone and Void work, and right-click erases | 5 |
| 14 | Brush size by wheel and brackets, with no gaps on fast strokes | 5 |
| 15 | Keyboard shortcuts, pause and step, speed cycling | 5 |
| 16 | Save/Load round-trips through localStorage, and the PNG downloads | 5 |
| 17 | The WebM recording downloads and plays | 3 |
| 18 | At least 6 scenarios that build what they describe | 2 |
| | **Total** | **100** |

Also note any truncation (output cut off), placeholders, or features the model said it did but didn't.
