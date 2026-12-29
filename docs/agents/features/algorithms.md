# Algorithms: flow schemes (design)

Status: design. Branch `AINO-render-init`. These schemes describe the planned render stack, the UI and the texture converter. Each scheme names the module that owns it (see `render-architecture.md`, section 2). Nothing here is implemented, except A9 (texture conversion), which exists in `tools/texconv/texconv.py`.

Notation: `[ ]` step, `< >` decision, `->` next step, `|` loop back.

---

## A1. Frame loop

Picture: `diagrams/A1-frame-loop.svg`.

Owner: `openmw` (engine glue). Runs once per frame.

```
[ poll input and window events ]
        |
[ update game state (mwworld, mwmechanics, mwphysics: unchanged) ]
        |
[ build scene description: camera, lights, render items (sceneinput) ]
        |
[ select LOD per chunk (A2) ]
        |
[ depth pre-pass: fills depth for the cluster grid and early-z (references.md, section 3) ]
        |
[ request and retire chunks (A3) ]
        |
[ cull render items against the camera frustum (renderer) ]
        |
[ sort and batch the visible items (A5) ]
        |
[ build the frame graph for this frame (A4) ]
        |
[ execute the frame graph: records command buffers ]
        |
[ UI pass: draw the windows (A7) ]
        |
[ submit, present, advance the frame index ]
        |
        +--> back to "poll input"
```

Rules:
- Game state and the render thread are separate. The scene description is a copy: the renderer never reads game objects.
- Steps A2 and A3 run before culling, so culling sees the chunks that are about to be drawn.

---

## A2. LOD selection per chunk

Owner: `renderer` (chunk LOD, `render-architecture.md` section 2.8). Runs for each visible chunk, every frame.

Inputs: chunk bounds, geometric error `e` of each level (world units), camera position, viewport height `H` (pixels), vertical field of view `fov`, the level chosen last frame `L_prev`.

```
[ d = distance from camera to the nearest point of the chunk bounds ]
        |
< d <= 0 (camera inside the chunk)? >
    yes -> [ use level 0 ] -> done
    no  |
        v
[ error_px(level) = e(level) * H / (2 * d * tan(fov / 2)) ]
        |
[ target = coarsest level with error_px(level) <= T_fine ]
        |
< target < L_prev  (would go finer)? >
    yes -> [ go finer only if error_px(L_prev) > T_fine * (1 + h) ]
    no  -> [ go coarser only if error_px(L_prev) < T_coarse ]
        |
[ L = chosen level ]
        |
[ store L as L_prev ]
```

Parameters:
- `T_fine` is the largest allowed error in pixels. `T_coarse < T_fine`, and the gap between them is the hysteresis band, which stops a chunk from flickering between two levels.
- `h` is a small margin. Both values are set by the quality preset, not by a fixed draw distance.

Edge cases:
- A chunk at the far plane is drawn at the coarsest level, then fog hides it. The far plane follows the LOD range (`render-architecture.md`, section 2.8, item 6).
- A chunk whose level has not loaded yet keeps the nearest loaded level above it.

---

## A3. Chunk streaming

Owner: `renderer` with a background loader thread (no GPU work on that thread).

```
[ A2 returns, per visible chunk, the wanted level L ]
        |
< level L is loaded? >
    yes -> [ mark used this frame ] -> next chunk
    no  |
        v
[ add (chunk, L) to the request queue, priority = error_px ]
        |
[ loader thread: read chunk data (vfs, nif, esm) and build meshes ]
        |
[ hand finished data to the render thread via a queue ]
        |
[ render thread: upload to GPU within the per-frame budget ]
        |
< upload budget used up? >
    yes -> [ keep the rest queued for the next frame ]
    no  -> [ take the next request ]
        |
[ unload: chunks not used for N frames, oldest first, when memory exceeds the limit ]
```

Budgets (per frame):
- Upload: a fixed number of MB and a fixed number of meshes. Defaults are set by the quality preset.
- Load: the queue is capped. Requests beyond the cap are dropped and requested again next frame, which keeps the queue short on a fast move.

Order:
- Nearest and largest-error chunks first, because they matter most on screen.
- Unload only what has not been used for N frames. Never unload a chunk that is drawn this frame.

---

## A4. Frame graph build and execution

Owner: `framegraph`. Each pass declares what it reads and writes; the graph is rebuilt when the set of passes changes.

```
[ collect passes enabled for this frame ]
        |
[ prune passes whose outputs no pass reads (list them in the log) ]
        |
[ build the dependency graph: pass A -> pass B if B reads a resource A writes ]
        |
< cycle in the graph? >
    yes -> [ report error with the pass names, stop ]
    no  |
        v
[ topological sort: a valid execution order ]
        |
[ compute lifetime of each transient resource: first write .. last read ]
        |
[ allocate transient resources, reusing memory where lifetimes do not overlap ]
        |
[ for each pass in order: insert barriers for resources whose layout or access changes ]
        |
[ record the pass commands ]
        |
[ at the end: resources imported from outside (swapchain, persistent textures) keep their state ]
```

Rules:
- A pass never names another pass. It only names resources. This keeps passes independent and testable (principle 7).
- Barriers are computed from the declared access, not written by hand in each pass.

---

## A5. Draw sorting and batching

Owner: `renderer`. Input: visible render items. Output: an ordered list of draw calls.

```
[ visible render items (after culling) ]
        |
[ split by pass mask: opaque, alpha-tested, transparent, sky ]
        |
[ opaque: sort by (pipeline, material, mesh buffer, depth front-to-back) ]
[ transparent: sort by depth back-to-front, no batching across overlaps ]
        |
[ batch consecutive items with the same (pipeline, mesh buffer) ]
        |
< same material and transform not needed per item? >
    yes -> [ use instancing: one draw with an instance buffer ]
    no  -> [ one draw per batch ]
        |
[ emit draw list ]
```

Notes:
- Bindless textures (Q21): materials do not change the descriptor set, so the sort key ignores the texture. The shader indexes the texture from the material data.
- Transparent items keep their order, because blending depends on it.

---

## A6. Shader pack loading

Owner: shader-pack layer (`components/shaderpack/`, planned in `custom-render-stack.md`). Tool: `packcheck`.

```
[ read pack.toml ]
        |
< manifest parses? >
    no  -> [ report file:line error, stop ]
    yes |
        v
[ for each pass in the manifest: check that its shader files exist ]
        |
[ check inputs and outputs: every input is written by an earlier pass or is a known engine resource ]
        |
[ check uniforms: each name exists in the uniform table, and its type matches ]
        |
< all checks pass? >
    no  -> [ report every error, stop ]
    yes |
        v
[ compile each shader with shaderc (GLSL -> SPIR-V), cache the result by source hash ]
        |
< compile error? >
    yes -> [ report file:line from the compiler, stop ]
    no  |
        v
[ create pipelines for the passes; register the pack as active ]
        |
[ debug build only: watch the pack files; on change, repeat from "read pack.toml" ]
```

Rules:
- Every check happens before any GPU work, so a bad pack never leaves the renderer half set up.
- The same checks run in `packcheck` offline, so a pack can be tested without the game.

---

## A7. UI: window load and frame

Owner: `uirender` (draw adapter), window controllers (C++), litehtml (parse and layout). Source: `docs/agents/features/css-ui.md`.

Window load:

```
[ read files/ui/<window>.html and the theme CSS ]
        |
[ litehtml: document::createFromString(html, container)  (master CSS default argument; verified) ]
        |
[ document->render(available width) ]
        |
[ controller binds data: fill the text nodes and attributes by id ]
        |
[ ready ]
```

Each UI frame:

```
< window dirty (data or size changed)? >
    yes -> [ bind the changed values, render() again ]
    no  |
        v
[ draw(): litehtml calls document_container for each box, text run and image ]
        |
[ uirender: boxes -> quads; text runs -> glyph quads from the atlas (A7b) ]
        |
[ UI pass in the frame graph: draw the quads with clipping and blending ]
```

Input:

```
[ mouse or key event from the window ]
        |
[ mouse event: document->on_mouse_over / on_lbutton_down / on_lbutton_up / on_lbutton_double_click / on_mouse_leave (litehtml; each returns bool = needs redraw, and calls redraw_box) ]
        (verified against litehtml doc/using.md; findElementAt does not exist in litehtml)
        |
< element found? >
    yes -> [ focus or activate it; controller handles the action ]
    no  -> [ pass the event to the game (camera, world) ]
```

A7b. Glyph atlas (FreeType, Q29): when a glyph is first needed, rasterize it, pack it into the atlas, and reuse it. When the atlas is full, start a new page. Text width from the atlas must equal the width used by the layout, or lines break in the wrong place.

---

## A8. Settings change propagation

Owner: settings module plus the owner of each setting. Applies to GI (`processChangedSettings` in `renderingmanager.cpp`) and to the new UI.

```
[ user changes a value in the settings window ]
        |
[ value is written to the settings store ]
        |
[ changed keys are collected for this frame ]
        |
< key affects the renderer? >
    yes -> [ the renderer reads the new value on the next frame ]
    no  |
        v
< key affects a window? >
    yes -> [ the window marks itself dirty ]
    no  -> [ nothing else to do ]
```

Rules:
- Changes are applied between frames, never in the middle of a frame.
- A setting that needs a restart says so in the window, and does not change anything silently.

---

## A9. Texture set conversion (implemented: `tools/texconv/texconv.py`)

Owner: `tools/texconv`. Input: a directory of source textures. Output: one folder per material.

```
[ index all image files by lowercase stem ]
        |
[ read the mapping file if given ]
        |
[ material list = stems that do not end with a role suffix ]
        |
< list empty? >
    yes -> [ error: no textures ] -> exit 1
    no  |
        v
for each material:
    [ resolve slots: mapping file first, then role suffixes (_n _g _dk _gl _dt _dc) ]
        |
    < base found? >
        no  -> [ error: skip this material ]
        yes |
            v
    [ load base; size = base size, limited by --max-size ]
        |
    [ albedo = RGB of base ]
    [ opacity = alpha of base, only if alpha has any value below 255 ]
    [ normal = RGB of bump map, if present ]
    [ roughness = 255 - gloss luminance, else default 0.8 ]
    [ metallic = default 0.0 ]
    [ ao = luminance of dark map, else default 1.0 ]
    [ emissive, detail, decal = copy from their maps, if present ]
    [ height, subsurface, porosity = only from the mapping file ]
        |
    < --dry-run? >
        yes -> [ print the plan, write nothing ]
        no  -> [ write one PNG per role and material.toml ]
        |
    [ next material ]
        |
[ role files without a base texture: warning ]
        |
[ exit 0 if no errors, else 1 ]
```

Checks already covered by `test_texconv.py` (17 tests, including the mapping-base TOML regression): roles as separate files, opacity only when needed, roughness inversion, defaults, role files without base, dry run, downscaling, mapping file, unknown roles, unreadable base, manifest content.

---

## Cross-reference

| Scheme | Module | Document section |
|---|---|---|
| A1 Frame loop | `openmw`, `sceneinput`, `renderer` | `render-architecture.md` 2.3 |
| A2 LOD selection | `renderer` | `render-architecture.md` 2.8 |
| A3 Chunk streaming | `renderer`, loaders | `render-architecture.md` 2.8 |
| A4 Frame graph | `framegraph` | `render-architecture.md` 2.2 |
| A5 Sorting and batching | `renderer` | `render-architecture.md` 2.3 |
| A6 Shader pack | shader-pack layer, `packcheck`, `shaderc` | `shader-packs.md` |
| A7 UI | `uirender`, controllers | `css-ui.md` |
| A8 Settings | settings, `renderer`, windows | `OPEN_QUESTIONS.md` (Q5 and the GI settings) |
| A9 Texture sets | `tools/texconv` | `texture-sets.md` |

---

## Diagrams

SVG versions of A1–A9 are in `diagrams/` (generated by `diagrams/gen.py`; index in `diagrams/README.md`).
