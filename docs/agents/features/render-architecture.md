# Architecture: Vulkan render stack (proposal)

Status: proposal, branch `AINO-render-init`. Nothing is implemented. Decisions marked **[decide]** are open (see `docs/agents/OPEN_QUESTIONS.md`).

Decided by the user:
- Full replacement, not a layer on top of OSG (Q17).
- Target: Vulkan. Replace the whole rendering path, not just post-processing.
- Target hardware: mid-range PC, 1080p, 60 FPS (Q18).
- Look: Photon-like with full features (see `custom-render-stack.md`, section 4).

## 1. Scope: what the change touches

The current path is OpenSceneGraph (OSG) over OpenGL. Measured in this branch:

| Area | Evidence |
|---|---|
| OSG headers | 372 source files include `<osg/...>`. |
| Direct GL calls | 8 files in `apps/` and `components/` call `gl*` functions directly: `engine.cpp`, `distortion.cpp`, `luminancecalculator.cpp`, `npcanimation.cpp`, `opaqueblit.cpp`, `pingpongcanvas.cpp`, `ripples.cpp`, `water.cpp` (grep `gl[A-Z]...(`, `.cpp` files). |
| Scene loading | `components/nifosg`, `components/sptosg`, `components/terrain`, `components/esmterrain`: NIF and terrain data become OSG nodes. |
| UI | `components/myguiplatform`: MyGUI renders through its own GL platform. |
| Post-processing | `apps/openmw/mwrender/postprocessor.cpp`, `components/fx/`. |
| Shaders | `files/shaders/` (GLSL 1.20 to 4.40). |
| Stereo | `components/stereo`, multiview paths in the shaders. |
| Vulkan | No existing code, no dependency, no CMake option. |

So "rewrite the stack" means: a new renderer, a new scene representation (replacing OSG nodes for the parts we draw), a new UI backend for MyGUI, new shader compilation, and new loaders that produce our data instead of OSG nodes. The loaders (`nif`, `esm`, `bsa`, `vfs`) can stay. Everything that consumes `osg::Node` must change.

## 2. Layers

```
Game logic (mwworld, mwmechanics, mwphysics, mwlua: unchanged)
        |
Scene description: render items, lights, camera (new, engine-side)
        |
Renderer (Sodium-like): culling, sorting, batching, material binding
        |
Frame graph: passes, transient resources, automatic barriers
        |
RHI (render hardware interface): Vulkan backend
        |
Vulkan 1.3 driver (or MoltenVK on macOS  [decide, Q20])
```

### 2.1 RHI (new, `components/rhi/`)

- A thin C++ layer over Vulkan: device, queue, swapchain, buffer, image, sampler, pipeline, descriptor set, command buffer, fence, semaphore.
- Vulkan 1.3 core only: dynamic rendering, synchronization2, descriptor indexing (core in 1.2), multiview (core in 1.1).
- Memory through VulkanMemoryAllocator (VMA). Validation layers on in debug builds.
- No Vulkan types leave `components/rhi/`. The renderer and passes use our handles.
- Window surface: SDL2 already provides `SDL_Vulkan_CreateSurface` (`components/sdlutil`).

### 2.2 Frame graph (new, `components/framegraph/`)

- A pass declares the resources it reads and writes. The graph orders passes, allocates transient images, and inserts barriers.
- Passes: shadow maps, depth prepass, opaque, transparent, sky, water, SSAO, SSR, post chain, UI, present.
- The current `PingPongCanvas` pattern becomes a graph node, not a separate system.

### 2.3 Renderer (Sodium analogue, new, `components/renderer/`)

- Input: render items (mesh, material, transform, bounds, pass mask). Output: draw commands.
- Culling on the CPU first. GPU-driven culling is a later step.
- Sort by pipeline, then material, then depth. Batch by mesh buffer.
- Instancing for groundcover and repeated statics.
- Bindless textures (descriptor indexing) so that materials do not need one descriptor set each. **[decide]** is this required on mid-range hardware, or is a texture array enough? (Q21)
- Lights: clustered lighting. The GL path has a compute version (`core/lighting/cluster.comp`), off by default. The Vulkan version can be compute from the start.

### 2.4 Shaders and packs (Iris analogue)

- Source stays GLSL. Compile to SPIR-V at build time with glslang (or shaderc at runtime for packs).
- A shader pack is a directory with a manifest: passes, inputs, outputs, uniforms, settings. Replaces `omwfx`.
- Keep the existing `files/shaders/lib/` for lighting, GI and fog logic. Port the entry points, not the maths.
- Hot reload in debug builds: recompile a changed pack without restarting.

### 2.5 Scene and assets (replaces OSG nodes)

- NIF and terrain loaders produce our `RenderMesh` and `RenderItem` data. `nifosg` is rewritten or replaced by `nifrender`.
- Animation: skinning on the GPU, skeleton data from `nif` (unchanged).
- Transparent and alpha-tested geometry keep their current semantics (`removedalphafunc`, the transparent bin).
- Water, sky and ripples are passes in the frame graph, not OSG state sets.

### 2.6 UI (MyGUI)

- MyGUI supports pluggable render platforms. Write a Vulkan platform for it, or render the UI in its own pass with a simple textured-quad pipeline. **[decide]** (Q22)
- Fonts and textures come from `components/fontloader`, `resource`. Unchanged.

## 3. Migration: keep the GL path or drop it [decide, Q19]

Two ways:
- **Keep GL as a fallback**: the engine has two backends behind the RHI. The Vulkan path can be shipped when it reaches parity. More work, lower risk, and older GPUs keep working.
- **Drop GL**: one backend, less code. The game then needs Vulkan drivers. On macOS this means MoltenVK.

Recommendation: keep a working GL path until Vulkan renders a complete cell with the same features. Remove it in a later branch.

## 4. Milestones

Each milestone is checked on the user's build machine. The sandbox cannot run them.

1. **M0: RHI and window.** Create a Vulkan device and swapchain inside the existing SDL2 window. Clear the screen. Validation clean.
2. **M1: one mesh.** Load one NIF mesh through `nifrender`, draw it with one material. No lights.
3. **M2: a cell without effects.** Terrain, statics, and actors, with the forward path and basic lighting. No post-processing.
4. **M3: lighting and shadows.** Clustered lights, sun shadows, the ambient and GI terms from `gi.glsl`.
5. **M4: post chain.** Port `modern_graphics` (TAA, tonemapping, SSAO, SSR) as passes.
6. **M5: UI.** MyGUI on Vulkan. Menus and HUD.
7. **M6: parity.** Water, sky, groundcover, animation, stereo, screenshots, and the rest of `mwrender`.
8. **M7: distant objects** (Voxy analogue). Separate design note.

Milestones M0 to M2 are the first realistic goal. They prove the RHI and the scene path before anything else is built on them.

## 5. Risks

- **Size.** 372 files depend on OSG. This is a rewrite of the render path, not a feature. Plan it as a multi-branch project.
- **No test environment here.** No Vulkan headers, no GPU, no build dependencies. Validation and visuals must come from the user's machine.
- **Regressions.** Stereo, screenshots, water refraction, the transparent bin and the animation paths all depend on OSG behaviour today.
- **Mid-range target.** 1080p at 60 FPS on a mid-range GPU leaves a small budget. Keep the first version simple: CPU culling, batching, no ray tracing.
- **MyGUI.** Its Vulkan support, if any, must be checked before M5. Not checked yet.

## 6. Decisions the user must make

- **Q19.** Keep GL as a fallback, or drop it when Vulkan is ready?
- **Q20.** Is macOS a target? If so, MoltenVK is required and must be tested there.
- **Q21.** Bindless textures required, or a texture array?
- **Q22.** MyGUI: write a Vulkan platform, or render the UI in a separate pass?
- **Q23.** Which milestone starts first? Recommendation: M0 to M2 in one branch.

## 7. Files that will change

- New: `components/rhi/`, `components/framegraph/`, `components/renderer/`, `components/nifrender/` (or a rewrite of `components/nifosg/`).
- Replaced: `apps/openmw/mwrender/` (rendering part), `components/fx/`, `components/sceneutil/` (rendering part), `components/myguiplatform/`.
- Changed: `files/shaders/` (entry points, SPIR-V), `files/settings-default.cfg`, `components/settings/categories/`.
- Unchanged: `components/esm*`, `components/nif` (parser), `components/bsa`, `components/vfs`, `apps/openmw/mwworld`, `mwmechanics`, `mwphysics`, `mwlua`.
