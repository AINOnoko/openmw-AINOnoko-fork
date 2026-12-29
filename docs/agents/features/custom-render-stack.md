# Feature: Custom render stack (stage 1 analysis)

Status: planned. Branch `AINO-render-init`. Stage 1 is analysis and design only. No code is changed in this stage.

## 1. Goal

Replace OpenMW's built-in shader effects and post-processing with a render stack written for this project. The target look is Photon-like, with full features. The stack has three layers, modelled on Minecraft mods:

| Layer | Minecraft analogue | What it does here |
|---|---|---|
| Renderer | Sodium | Own batching, sorting and state management for scene draws. |
| Shader packs | Iris | Own pack format, loader, passes and uniforms. Replaces `omwfx`. |
| Distant objects | Voxy | Voxel or LOD representation for far terrain and objects. |

Layers can be built in order. The shader-pack layer does not require the renderer layer, so it can come first.

## 2. What exists today (code facts)

### 2.1 Post-processing (`omwfx`)

- `apps/openmw/mwrender/postprocessor.{cpp,hpp}` (941 and 286 lines). Owns the frame buffers and the chain of passes. Created in `RenderingManager` (`renderingmanager.cpp` around line 357).
- `components/fx/` (about 4,000 lines in total). The `omwfx` language: lexer, parser (`technique.cpp`, 1118 lines), passes, uniforms, and widgets for the in-game shader HUD. Pass and state logic in `pass.cpp` (393 lines) and `stateupdater.cpp`.
- `apps/openmw/mwrender/pingpongcanvas.{cpp,hpp}` (386 and 94 lines). Draws full-screen passes between two buffers. Binds the depth, colour and material textures.
- Shipped effects: `files/data/shaders/*.omwfx`. This branch's base adds `modern_graphics.omwfx` (about 680 lines, 26 uniforms).
- Settings: `[Post Processing]` in `files/settings-default.cfg` (`enabled`, `chain`). The base branch sets `enabled = true` and `chain = bloomlinear, modern_graphics`.

Users of `PostProcessor` (grep of `apps/openmw/mwrender`): `renderingmanager`, `pingpongcanvas`, `pingpongcull`, `distortion`, `npcanimation`, `screenshotmanager`, `postprocessor` itself. Replacing it touches all of them.

### 2.2 Scene shaders

- `files/shaders/compatibility/` (38 files): one shader pair per object class (`objects`, `terrain`, `terrain_composite`, `groundcover`, `water`, `sky`, `bs/default`, `bs/nolighting`, `shadowcasting`, `depthclipped`, `gui`, `globalmap`, `ripples_*`, and others).
- `files/shaders/lib/` (27 files): `lib/core/` (12) holds the lighting implementation (`lighting_fragment_impl.glsl`, `lighting_vertex_impl.glsl`). `lib/light/` (6) holds the light helpers, including `gi.glsl`.
- `components/shader/shadermanager.cpp` (882 lines) and `shadervisitor.cpp` (906 lines) generate the variant for each object from its state. They decide which defines are set (for example `disableNormals`, `disableMaterials`) and which textures are bound.
- `components/sceneutil/lightmanager.{cpp,hpp}` (785 and 408 lines). Light sources, the light buffer (`PPLightBuffer`), and the GI uniforms.
- Shadows: `components/settings/categories/shadows.hpp`, `shadowcasting.*` and `depthclipped.*` shaders.

### 2.3 Scene graph and rendering

- OpenSceneGraph (OSG) draws the scene. OpenMW does not have its own renderer: the scene is OSG nodes with state sets, and the shaders above are applied through the `ShaderVisitor`.
- Render-to-texture helper: `components/sceneutil/rtt.{cpp,hpp}` (269 and 122 lines).
- Transparent geometry uses a separate bin (`PostProcessor::setupTransparentBin`, called from `renderingmanager.cpp`).
- Object classes that draw with their own render code: `mwrender/sky.cpp` (928 lines), `water.cpp` (779), `groundcover.cpp` (481), `terrainstorage.cpp` (145), `objects.cpp` (249), `camera.cpp` (454).

### 2.4 Settings

- `components/settings/categories/` holds one header per area: `shaders.hpp`, `postprocessing.hpp`, `shadows.hpp`, `terrain.hpp`, `groundcover.hpp`, `water.hpp`, `fog.hpp`, `camera.hpp` and others. A new setting is declared there, set in `files/settings-default.cfg`, and shown in the settings window (`files/data/mygui/openmw_settings_window.layout`).

### 2.5 Build target

- OSG 3.6.x (Arch repository package `openscenegraph 3.6.5-36`, checked on archlinux.org), Qt 6, SDL2. The OpenGL version the engine requires is not stated in `README.md` or `BUILD.md`. Check it in the code before any decision that depends on it (see OPEN_QUESTIONS, Q16).

## 3. Coupling: what has to change for each layer

### 3.1 Shader-pack layer (Iris analogue)

- Replace `components/fx/` and the `omwfx` loader with a pack format of our own. The packs can keep the idea of a chain of named passes, but the parser and the uniforms are new.
- `PostProcessor` and `PingPongCanvas` stay as the frame-buffer owners until the renderer layer is replaced. Their pass-running code is the part to swap.
- Uniforms are fed from `StateUpdater` (sun, interior flag, time, and so on). Keep that interface so that a new pack reads the same values.
- The settings window (`Post Processing` and the shader HUD, `widgets.cpp`) needs a new source of pack options.

### 3.2 Renderer layer (Sodium analogue)

- The largest change. The scene path is OSG: state sets, `ShaderVisitor`, and the light manager. A custom renderer means either replacing OSG's draw path for the object classes, or sorting and batching in front of OSG. Both are large. Decide before any code is written (OPEN_QUESTIONS, Q17).
- Things that must keep working: the transparent bin, multiview (stereo) paths in `Stereo::`, the depth and colour copies used by water refraction, the sky, and `npcanimation`'s use of the post-processor.

### 3.3 Distant objects (Voxy analogue)

- No existing system. Far terrain is already a quadtree of cells (`components/terrain`, `terrainstorage`). Far objects are drawn by OSG at full detail until the view-distance limit.
- A voxel or LOD layer needs its own data model, its own build step from the ESM/NIF content, and a rule for when an object switches to it. The effort is comparable to the renderer layer.

## 4. Photon-like look: which parts exist and which do not

Taken from the base branch's report (`docs/agents/feature/global-illumination/REPORTS.md`, section 17) and the code above.

| Feature | Status in the base branch |
|---|---|
| Ambient and sun lighting | Present (`lib/core`, `lightmanager`). |
| Hemispheric ambient (GI-lite) | Present, not checked in the game. |
| Material buffer (roughness, metallic, specular, validity) | Present (`Tex_Material`). |
| ACES tonemapping, exposure | Present in `modern_graphics.omwfx`. |
| SSAO | Present in `modern_graphics.omwfx`. |
| SSR (material-gated) | Present in `modern_graphics.omwfx`. |
| TAA, FXAA, sharpening, DOF, motion blur | Present in `modern_graphics.omwfx`. |
| Full PBR | Not present. |
| HDR RGBA16F scene buffer | Not present. |
| Volumetric fog and clouds | Not present. |
| Ray-traced or path-traced GI | Not present, and not planned in stage 1. |

## 5. Risks

- The sandbox cannot build OpenMW or run it on a GPU. Every stage must be built and checked on the user's machine.
- The renderer layer changes behaviour that many other systems use (see 2.1 and 3.2). A regression can break the transparent bin, water, or stereo.
- The base branch enables post-processing by default. A new stack must not change the look until the user has chosen the new default.
- Performance is not measured. The target frame time is unknown (OPEN_QUESTIONS, Q18).

## 6. Proposed order

1. Stage 1 (this branch): analysis, this document, open questions.
2. Stage 2: shader-pack layer on top of the current frame buffers. Behaviour unchanged until a pack is selected.
3. Stage 3: renderer layer for the object classes, one class at a time, starting with sky and terrain.
4. Stage 4: distant objects.

Each stage gets its own design note in this directory and its own commit. Each one is checked on the user's build machine before the next starts.

## 7. Files

- `apps/openmw/mwrender/postprocessor.{cpp,hpp}`, `pingpongcanvas.{cpp,hpp}`, `pingpongcull.{cpp,hpp}`, `renderingmanager.cpp`
- `components/fx/` (the whole directory)
- `components/shader/shadermanager.{cpp,hpp}`, `shadervisitor.{cpp,hpp}`
- `components/sceneutil/lightmanager.{cpp,hpp}`, `rtt.{cpp,hpp}`
- `files/shaders/compatibility/`, `files/shaders/lib/`
- `files/data/shaders/*.omwfx`
- `files/settings-default.cfg`, `components/settings/categories/`

## 8. Open questions

See `docs/agents/OPEN_QUESTIONS.md`, Q16 to Q18.
