# Architecture: Vulkan render stack (proposal)

Status: proposal, branch `AINO-render-init`. Nothing is implemented. Decisions marked **[decide]** are open (see `docs/agents/OPEN_QUESTIONS.md`).

Decided by the user:
- Full replacement, not a layer on top of OSG (Q17).
- Target API: Vulkan. The whole rendering path is rewritten.
- Target hardware: mid-range PC (GTX 1660), 1080p, 120 FPS (Q18, updated).
- Look: Photon-like with full features (see `custom-render-stack.md`, section 4).
- Design: modular and simple, in the Unix tradition (section 0).

## 0. Design principles

These rules decide every module boundary below.

1. **One job per module.** A module does one thing and is named after it. If its description needs "and", split it.
2. **Narrow interfaces.** A module exposes a small header: plain structs and functions, no inheritance hierarchies, no templates that leak internals. Other modules see the header, not the implementation.
3. **Text at the edges, binary inside.** Configuration, shader pack manifests, and debug output are plain text (INI, TOML or JSON, and one line per record in logs). Hot per-frame data stays in binary buffers. Text is readable with `grep`, `diff` and `less`.
4. **Compose small tools.** Every offline step is a separate executable that reads files and writes files: a shader compiler, a pack checker, a frame capture dumper. Each one works alone and can be scripted.
5. **No hidden global state.** Each module gets its dependencies through its constructor or its function arguments. The renderer has no singleton. Two renderers can exist in one process (for tests and for the screenshot path).
6. **Plain data across boundaries.** The scene passes render items and lights as arrays of plain structs. No callbacks into game code from inside the renderer.
7. **Each layer runs without the layers above it.** The RHI can draw a triangle without a scene. The renderer can draw a list of items without the game. Every layer has its own test program.
8. **Replace, do not patch.** A module that is wrong is rewritten behind the same interface, not extended with flags.
9. **Build one thing at a time.** A milestone (section 4) adds one capability. No code is written for a later milestone "in advance".
10. **Keep the old path until the new one is proven.** The GL path stays until Vulkan reaches parity (Q19).
11. **Silence and repair.** A tool prints only what the reader needs. An error stops the work and says where, with `file:line` and exit code 1. No silent fallback (decided by the user, this stage).
12. **Least surprise.** Settings keep their names and meanings across the transition, unless the change is recorded in `OPEN_QUESTIONS.md` (decided by the user, this stage).
13. **Clarity.** Code and documents are written for the next maintainer (decided by the user, this stage).

## 1. Scope: what the change touches

The current path is OpenSceneGraph (OSG) over OpenGL. Measured in this branch:

| Area | Evidence |
|---|---|
| OSG headers | 372 source files include `<osg/...>`. |
| Direct GL calls | 8 files in `apps/` and `components/` call `gl*` functions directly: `engine.cpp`, `distortion.cpp`, `luminancecalculator.cpp`, `npcanimation.cpp`, `opaqueblit.cpp`, `pingpongcanvas.cpp`, `ripples.cpp`, `water.cpp` (grep `gl[A-Z]...(`, `.cpp` files). |
| Scene loading | `components/nifosg`, `components/sptosg`, `components/terrain`, `components/esmterrain`: NIF and terrain become OSG nodes. |
| UI | `components/myguiplatform`: MyGUI renders through its own GL platform. |
| Post-processing | `apps/openmw/mwrender/postprocessor.cpp`, `components/fx/`. |
| Shaders | `files/shaders/` (GLSL 1.20 to 4.40). |
| Stereo | `components/stereo`, multiview paths in the shaders. |
| Vulkan | No existing code, no dependency, no CMake option. |

So the change is a new renderer, a new scene representation for the parts we draw, a new UI backend for MyGUI, new shader compilation, and loaders that produce our data instead of OSG nodes. The parsers (`nif`, `esm*`, `bsa`, `vfs`) stay. Everything that consumes `osg::Node` changes.

## 2. Modules

Each row is one module. Its directory is a library with a header in `include/`, and its test program is a separate executable.

| Module | Job (one sentence) | Depends on | Ships as |
|---|---|---|---|
| `rhi` | Issue Vulkan commands through handles, nothing else. | Vulkan, VMA | library |
| `rhi-test` | Draw a triangle with `rhi` only. | `rhi` | test executable |
| `framegraph` | Order passes and insert barriers for declared resources. | `rhi` | library |
| `renderer` | Turn render items and lights into ordered draw commands. | `framegraph`, `rhi` | library |
| `shaderc` | Compile GLSL to SPIR-V, one file in, one file out. | glslang | command-line tool |
| `packcheck` | Validate a shader pack manifest and its files, print errors as text. | none | command-line tool |
| `nifrender` | Turn a NIF file into `RenderMesh` and `RenderItem` data. | `nif` (parser) | library |
| `sceneinput` | Collect render items and lights from game objects into plain arrays. | `renderer`, game data | library |
| `uirender` | Draw litehtml output (boxes, text, images) through the RHI. MyGUI is removed (user decision). | `rhi`, litehtml, FreeType | library |
| `openmw` (engine) | Glue: window, input, game loop, calls the modules above. | all | application |

Each module has its own tests. A module that fails its test is fixed before anything above it changes.

### 2.1 RHI (`components/rhi/`)

- A thin C++ layer over Vulkan: device, queue, swapchain, buffer, image, sampler, pipeline, descriptor set, command buffer, fence, semaphore.
- Vulkan 1.2 minimum (decided by the user, this stage). Descriptor indexing (core in 1.2) and multiview (core in 1.1) are required. Vulkan 1.3 features (dynamic rendering, synchronization2) are used only when the device has them; the GTX 1660 driver support for 1.3 is experimental (`references.md`, section 7). On Turing cards such as the GTX 1660, Vulkan 1.3 is not guaranteed; the code must run on 1.2 alone, and 1.3 paths are optional.
- Memory through VulkanMemoryAllocator (VMA). Validation layers in debug builds.
- No Vulkan type leaves the module. Callers use the module's own handles.
- The window surface comes from SDL2 (`SDL_Vulkan_CreateSurface`, `components/sdlutil`).

### 2.2 Frame graph (`components/framegraph/`)

- A pass declares what it reads and writes. The graph orders passes, allocates transient images, and inserts barriers.
- The graph knows nothing about what a pass draws.
- Passes: shadow maps, depth prepass, opaque, transparent, sky, water, SSAO, SSR, post chain, UI, present.

### 2.3 Renderer (Sodium analogue, `components/renderer/`)

- Input: arrays of render items (mesh, material, transform, bounds, pass mask) and lights. Output: draw commands in the frame graph.
- The renderer does not parse NIF and does not know about cells, actors or the game.
- CPU culling first. Sort by pipeline, then material, then depth. Batch by mesh buffer.
- Instancing for groundcover and repeated statics.
- Bindless textures (Vulkan, decided in Q21). The GL path has no bindless textures in core GL 4.3, so it uses texture arrays or atlases instead. The GL path can batch with multi-draw indirect, which is core in GL 4.3 (`references.md`, section 4).
- Lights: clustered lighting, compute from the start.

### 2.4 Shaders and packs (Iris analogue)

- Source stays GLSL. `shaderc` compiles it to SPIR-V, one file in, one file out, at build time. Packs can compile at runtime through the same library.
- A pack is a directory: `pack.toml` (manifest: passes, inputs, outputs, uniforms, settings) and the shader files. Plain text. Replaces `omwfx`.
- `packcheck` validates a pack. It prints errors as `file:line: message`, so the output works with `grep` and editors.
- Keep the maths in `files/shaders/lib/` (lighting, GI, fog). Port the entry points, not the maths.
- Hot reload in debug builds: recompile a changed pack without restarting.

### 2.5 Scene and assets

- `nifrender` produces `RenderMesh` and `RenderItem`. It replaces `nifosg`.
- Skinning on the GPU, skeleton data from `nif` (unchanged).
- Transparent and alpha-tested geometry keep their semantics (`removedalphafunc`, the transparent bin).
- Water, sky and ripples are passes in the frame graph, not OSG state sets.

### 2.6 UI (`uirender`)

- Decided (Q22, Q28): the UI is drawn in its own pass with a textured-quad pipeline. MyGUI is replaced by litehtml (`css-ui.md`). The old UI runs beside it until the transition ends.
- Fonts and textures come from `components/fontloader` and `resource`. Unchanged.

### 2.7 Configuration and tools

- Render settings stay in `files/settings-default.cfg` and the existing settings categories. No new config format.
- Debug output: one line per event, `key=value`, so it can be filtered with `grep`.
- Frame capture: a tool that dumps the render items of one frame as text, for offline debugging.

## 2.8 Chunks and dynamic LOD (replaces the draw-distance cutoff)

Goal (user): replace the fixed draw distance with chunks that carry dynamic levels of detail. Nothing is cut off at a hard distance. Detail falls off smoothly.

### What exists today (code facts)

- `viewing distance = 7168` (`files/settings-default.cfg`, line 19): a hard limit that also sets fog and the far plane.
- `max local viewing distance = 10` (cells): the active grid around the player.
- Terrain already uses a quadtree with LOD: `components/terrain/quadtreeworld`, `quadtreenode`, `chunkmanager`, `viewdata`.
- Objects already use chunks: `apps/openmw/mwrender/objectpaging.{cpp,hpp}` (1234 lines). A chunk is `ChunkId` = (centre, size, active grid). It has LOD levels (`lod`, `lodFlags`) and merges small statics (`object paging merge factor = 250`, `object paging min size = 0.01`).
- So there are two chunk systems: one for terrain, one for objects. They use different LOD rules and different data.

### Proposal

1. **One chunk model for terrain and objects.** A chunk is a square cell of the world on a quadtree. Each level doubles the size. Terrain and object chunks share the same ID, bounds and LOD fields. This replaces `ObjectPaging`'s `ChunkId` and the terrain quadtree's node type.
2. **LOD selected per frame by screen-space error.** For each chunk, the error in pixels is `error_px = geometric_error * viewport_height / (2 * distance * tan(fov / 2))`. Pick the coarsest level whose error is below a threshold. Keep a small hysteresis band so chunks do not flicker between levels.
3. **Chunks stream in and out.** A chunk is loaded when its parent level is needed and unloaded when no longer visible. Loading runs off the render thread. Loading order: nearest first.
4. **Far levels are simplified or impostor.** Level 0 is the full scene. Higher levels use merged, simplified meshes, or billboards (impostors) for the far ring. Choice **[decide]** (Q25).
5. **Render-only.** LOD changes only what is drawn. Collision, activation, AI and the cell model stay as they are. The game never sees a chunk.
6. **Fog and far plane follow the LOD range.** Fog hides the last ring. There is no separate draw-distance setting: the user sets a quality level and the maximum LOD range.

### Data that must exist from M2

The render item (section 2.3) gets two fields from the first milestone: `chunkId` and `lodLevel`. The renderer does not use them until M7. This costs little and avoids reworking the item format later.

### Milestone placement

- M2: render items carry `chunkId` and `lodLevel`. Terrain keeps its existing quadtree.
- M7: object chunks with dynamic LOD. Replaces `ObjectPaging`. Retires the hard `viewing distance` cutoff.

### Risks

- Popping between levels if the error threshold or the hysteresis band is wrong. Test on a fixed camera path, frame by frame.
- Impostor quality at grazing angles and when the camera rotates.
- Chunk loading spikes when the player moves fast (for example a boat or a fast mount). Budget the loads per frame.
- `ObjectPaging` already handles Morrowind-specific cases (RefNum tracking, active grid, LOD name cache). Each case has to be carried over or replaced on purpose.

## 3. Migration: keep the GL path or drop it [decide, Q19]

- **Keep GL as a fallback.** The engine has two backends behind the RHI. Vulkan ships when it reaches parity. More work, lower risk, older GPUs keep working.
- **Drop GL.** One backend, less code. Players need Vulkan drivers. On macOS that means MoltenVK.

Recommendation: keep a working GL path until Vulkan renders a complete cell with the same features. Remove it in a later branch.

## 4. Milestones

Each milestone is checked on the user's build machine. The sandbox cannot run them. Each one adds one capability (principle 9).

1. **M0: RHI and window.** Create a Vulkan device and swapchain inside the SDL2 window. Clear the screen. Validation clean. `rhi-test` passes.
2. **M1: one mesh.** Load one NIF mesh through `nifrender`, draw it with one material. No lights.
3. **M2: a cell without effects.** Terrain, statics and actors with the forward path and basic lighting. No post-processing.
4. **M3: lighting and shadows.** Clustered lights, sun shadows, the ambient and GI terms from `gi.glsl`.
5. **M4: post chain.** Port `modern_graphics` as passes.
6. **M5: UI.** litehtml UI on the new UI pass (MyGUI is not used).
7. **M6: parity.** Water, sky, groundcover, animation, stereo, screenshots, and the rest of `mwrender`.
8. **M7: distant objects** (Voxy analogue). Separate design note.

M0 to M2 are the first realistic goal. They prove the RHI and the scene path before anything depends on them.

## 5. Risks

- **Size.** 372 files depend on OSG. This is a rewrite of the render path. Plan it as a multi-branch project.
- **No test environment here.** No Vulkan headers, no GPU, no build dependencies. Validation and visuals come from the user's machine.
- **Regressions.** Stereo, screenshots, water refraction, the transparent bin and the animation paths depend on OSG behaviour today.
- **Mid-range target.** 1080p at 120 FPS (8.33 ms) leaves a very small budget (`performance-and-tools.md`, A1). Keep the first version simple: CPU culling, batching, no ray tracing.
- **MyGUI.** Checked (`verification.md`): MyGUI 3.5.2 has a Vulkan platform, but OpenMW builds against 3.4.3 and the decision is to replace MyGUI, so this is no longer a risk to the plan.
- **Simplicity cost.** Small modules and text formats add a little overhead. Binary data stays binary on the hot path, and each text format is checked by a tool.

## 6. Decisions the user must make

- **Q19.** Keep the GL path as a fallback, or drop it when Vulkan is ready?
- **Q20.** Is macOS a target? If yes, MoltenVK is required.
- **Q21.** Bindless textures required, or a texture array?
- **Q22.** Resolved: separate UI pass, MyGUI replaced (see `OPEN_QUESTIONS.md`).
- **Q23.** Which milestone starts first? Recommendation: M0 to M2.
- **Q24.** Chunk grid: the existing cell grid (8192 units), or a separate grid? Recommendation: use the cell grid at level 0 and merge upward as a quadtree.
- **Q25.** Far levels: simplified meshes built offline, or impostors (billboards) rendered at run time? Recommendation: simplified meshes first, impostors only if needed.
- **Q26.** Is `viewing distance` removed as a setting, or kept as an upper bound for the LOD range?

## 7. Files that will change

- New: `components/rhi/`, `components/framegraph/`, `components/renderer/`, `components/nifrender/`, `components/uirender/`, and the tools `shaderc` and `packcheck`.
- Replaced: `apps/openmw/mwrender/` (rendering part), `components/fx/`, `components/sceneutil/` (rendering part), `components/myguiplatform/`, `components/nifosg/`.
- Changed: `files/shaders/` (entry points, SPIR-V), `files/settings-default.cfg`, `components/settings/categories/`.
- Unchanged: `components/esm*`, `components/nif` (parser), `components/bsa`, `components/vfs`, `apps/openmw/mwworld`, `mwmechanics`, `mwphysics`, `mwlua`.
