# Development plan: stages, contracts, acceptance criteria

Status: design, branch `AINO-render-init`. This document is the working plan for the custom render stack, the CSS UI and the texture tools. It ties together the other documents:

| Topic | Document |
|---|---|
| Goal, principles, modules, milestones M0–M7 | `render-architecture.md` |
| Post-processing, shader packs, Photon-like look | `custom-render-stack.md` |
| Flow schemes (frame, LOD, streaming, graph, UI, texconv) | `algorithms.md` |
| Texture roles and conversion | `texture-sets.md` |
| UI on litehtml | `css-ui.md` |
| GI-lite (current, GL) | `global-illumination.md` |
| Performance budgets and Unix-style tools | `performance-and-tools.md` |
| Functional decomposition (138 functions) | `functional-decomposition.md` |
| Algorithms and formulas (with verification status) | `algorithms-and-math.md` |
| Open questions | `../OPEN_QUESTIONS.md` |

Rule (principle 9 in `render-architecture.md`): a stage adds one capability. Nothing from a later stage is written early.

---

## 1. Stages

| Stage | Content | Output | Needs the user's machine |
|---|---|---|---|
| S0 | Documentation and architecture: **closed** (threshold pass). Carry-over items are listed in `REPORTS.md`, "Threshold pass", and in `algorithms-and-math.md`, section 12 | this set of documents, registers | no |
| S1 | `rhi` and `rhi-test` (M0) | window with a Vulkan clear, validation clean | yes (GPU, driver) |
| S2 | `nifrender` and one mesh (M1) | one NIF drawn with one material | yes (Morrowind data) |
| S2a | Texture compression: `texcomp`, KTX2 writer, `texconv` writes KTX2 (`texture-compression.md`) | compressed materials, sizes in `REPORTS.md` | partly (L2 and L3 on the user's machine) |
| S2b | Shader pack base: loader, `none` mode, settings tab from the manifest, `packcheck` (`shader-packs.md`) | the `none` pack runs; a test pack loads and falls back on error | yes |
| S2c | Built-in pack `openmw-default` (our shaders as a pack) | the look is controlled by the pack, settings change it | yes |
| S3 | Cell without effects (M2) | terrain, statics, actors, basic lighting | yes |
| S4 | Lighting, shadows, GI terms (M3) | clustered lights, sun shadows, `gi.glsl` terms | yes |
| S5 | Post chain (M4) | `modern_graphics` as passes | yes |
| S6 | UI (M5): `uirender`, litehtml, settings window as pilot | settings window on the new UI | yes |
| S7 | Parity (M6) | water, sky, groundcover, animation, stereo, screenshots | yes |
| S8 | Distant objects (M7) | simplified far meshes, LOD range replaces `viewing distance` | yes |

Each stage ends with a gate (section 4). A stage that fails its gate is fixed before the next one starts.

S0 is the only stage that the agent can finish alone. Every other stage needs a build on the user's machine, or the user's game data, or both.

---

## 2. Module contracts

The headers below are the contracts. Final signatures are fixed in the stage that creates the module, and any change is recorded in this file.

Conventions (from `render-architecture.md` section 0):
- No global state. Dependencies are passed in.
- Plain structs at the boundaries. No inheritance in public headers.
- Errors are returned as values (`Result<T>` with a message string), not thrown across module boundaries.
- Logs are one line per event, `key=value`.

### 2.1 `rhi`

```cpp
namespace rhi {
    struct DeviceDesc { bool validation = false; bool headless = false; };
    class Device;                       // owns the Vulkan instance, device and VMA
    Result<std::unique_ptr<Device>> createDevice(const DeviceDesc&);

    struct SwapchainDesc { void* sdlWindow; uint32_t width, height; bool vsync; };
    class Swapchain;                    // acquire, present, resize
    struct BufferDesc { uint64_t size; uint32_t usage; bool hostVisible; };
    struct ImageDesc { uint32_t width, height, mips, layers; Format format; uint32_t usage; };
    // Handles are opaque integers wrapped in typed structs; no Vulkan type in the header.
}
```

Acceptance (S1): `rhi-test` opens the window, clears to a colour, closes cleanly, with validation layers reporting no errors.

### 2.2 `framegraph`

```cpp
namespace fg {
    struct Resource { uint32_t id; };   // created by the graph, or imported
    struct PassDesc {
        std::string name;               // unique, used in errors and logs
        std::vector<Resource> reads;
        std::vector<Resource> writes;
    };
    class Graph;
    Result<void> build(Graph&);         // topological order, lifetimes, barriers
    Result<void> execute(Graph&, rhi::CommandBuffer&);
}
```

Acceptance: a cycle is reported with the pass names. A graph with three passes runs in the order implied by its reads and writes, verified in a test with no GPU.

### 2.3 `renderer`

```cpp
namespace render {
    struct RenderItem {
        uint32_t meshId, materialId;    // indices into the caller's tables
        Mat4 transform;
        Aabb bounds;
        uint32_t passMask;              // opaque, alphaTest, transparent, sky
        uint32_t chunkId, lodLevel;     // present from M2, used from M7
    };
    struct Light { Vec3 position; float radius; Vec3 colour; uint32_t kind; };
    struct Frame {
        Mat4 view, projection;
        std::span<const RenderItem> items;
        std::span<const Light> lights;
    };
    class Renderer;
    Result<std::unique_ptr<Renderer>> create(rhi::Device&, const RendererDesc&);
    Result<void> drawFrame(Renderer&, const Frame&);
}
```

Acceptance: the renderer runs without the game. A test feeds a list of items and checks the draw count and the order from A5 (`algorithms.md`).

### 2.4 `nifrender`

```cpp
namespace nifrender {
    struct RenderMesh { std::vector<Vertex> vertices; std::vector<uint32_t> indices; };
    struct Loaded { std::vector<RenderMesh> meshes; std::vector<MaterialRef> materials; };
    Result<Loaded> loadNif(const vfs::Path&, const LoadOptions&);
}
```

Acceptance (S2): one NIF from the user's data produces meshes with the expected vertex and triangle counts, compared with the OSG loader on the same file.

### 2.5 `sceneinput`

Collects `RenderItem` and `Light` values from the game world. This is the only module that reads game objects. Its output is plain arrays (principle 6). It is tested with a fake world in S2.

### 2.6 `uirender`

```cpp
namespace uirender {
    struct Quad { float x, y, w, h; float u0, v0, u1, v1; uint32_t colour; uint32_t texture; };
    struct Clip { float x, y, w, h; };
    class Batch;                        // collects quads and clips, one call per frame
}
```

Used by the UI pass (`algorithms.md` A7). It draws the output of litehtml and of the glyph atlas. MyGUI is removed (Q22, Q28 for the transition).

### 2.7 `packcheck` and `shaderc`

Command-line tools, one file in, one file out (principle 4).

```
shaderc  <in.glsl> <out.spv> [--stage vert|frag|comp] [-D NAME=VALUE]...   exit 0/1
packcheck <pack-dir>                                                     exit 0/1
```

`packcheck` prints `file:line: message`, the same format as `texconv` (section 2.8).

### 2.8 `tools/texconv`

Implemented. Contract (see `texture-sets.md`):
- One role per file. Reports `level: material: message`. Exit 0 with no errors, 1 otherwise.

---

## 3. Verification levels

Each module is verified at three levels, in this order. A level is not skipped.

| Level | What | Where |
|---|---|---|
| L1 | Unit test of the module, no GPU, no game data | agent or CI |
| L2 | Module test program (`rhi-test`, graph tests, renderer tests with a list of items) | user's machine |
| L3 | Game check: the stage's acceptance (section 1) on the user's data | user's machine |

L1 for texconv already exists: 17 tests, all passing (16 at `a8c3227e45`, plus the mapping-base TOML regression).

---

## 4. Stage gates

A stage is done when all items are true:

1. L1 tests of the stage pass.
2. L2 tests pass on the user's machine, with validation layers clean.
3. The stage acceptance (section 1) is checked in the game and the result is written to `REPORTS.md`.
4. clang-format 14.0.6 passes on the changed C++ files (Q7).
5. The register is regenerated (`docs/agents/registers/generate.py`).
6. No open question blocks the stage. A question that blocks is resolved first.

Performance gate (Q15, Q18, updated): mid-range PC, GTX 1660, 1080p, 120 FPS (8.33 ms per frame). The user set this target after the 60 FPS version of the plan; see `performance-audit.md` and `performance-and-tools.md`, which must be redone for 120 FPS. The frame time is measured on the user's machine at each milestone from S3 on. For GI-lite, Q15 is the first measurement.

---

## 5. Closure of open questions

This table lists all questions from `OPEN_QUESTIONS.md`. "Document" means the question is closed by a written decision or design here. "Machine" means it can only be closed on the user's machine. "User" means it needs a decision from the user.

| Question | Status | Closed by | Action |
|---|---|---|---|
| Q1 GI-lite works in the game | Open | Machine | Run the game, check uniforms and window (`BUILD.md`). |
| Q2 Settings window valid | Open | Machine | Open Lights tab in the game. |
| Q4 GI strengths | Open | Machine | Compare screenshots; the user chooses the final values. |
| Q5 Shadow in vertex path | Decided in principle; the source is decided inside the `openmw-default` pack (user, this stage) | Pack design (S2c) | Not an engine change now. See section 6.1. |
| Q6 `giUp` for every camera | Open | Machine | Check a rolled or pitched camera. |
| Q8 Shaders compile | Open | Machine | Run `glslangValidator` on `gi.glsl` and the lighting files, or rely on the game build. |
| Q9 Translate `BUILD.md` | Done | Document | This commit. |
| Q11 Merge target and branch | Resolved | User | Work moves to `AINO-render-dev` after planning, with labels alpha, beta, rc, release, fix. |
| Q12 Large registers for the model | Open | Machine (model run) | Test task, measure tokens. |
| Q13 `AGENTS.md` correct for the model | Open | Machine (model run) | Small task, check register use. |
| Q15 GI cost per frame | Open | Machine | Measure frame time with GI off and on. |
| Q16 Minimum GL version | Resolved | User | GL 4.3 for the default path during transition. Below 4.3: vanilla path (Q43). |
| Q42 MyGUI during transition | Resolved | User | Kept beside litehtml until S6 ends (Q28). |
| Q44 LOD far distance | Resolved for now | User | 7168; final value by measurement. |
| Q27 Texture heuristics | Partly resolved | Machine | Normal convention: OpenGL (resolved). Roughness, metallic, AO defaults: check on real textures. |
| Q17–Q26, Q28–Q31 | Resolved | Earlier commits | Recorded in `OPEN_QUESTIONS.md`. |

No question is closed by a guess. A question that is "Machine" stays open until the result is in `REPORTS.md`.

---

## 6. Design decisions written in this stage

### 6.1 Q5: shadow term in the vertex path

User decision (this stage): the question of where the vertex-path shadow value comes from is decided in the `openmw-default` pack (S2c), not in the engine. The engine provides the same shadow inputs to all packs (`shader-packs.md`, section 3). The analysis below stays as the input to that decision.

Decision (user): add the shadow term to the vertex path.

Facts from the code (checked in review):
- `giShadowFactor(shadowing)` is called only in `lib/core/lighting_fragment_impl.glsl` (line 31). `lighting_vertex_impl.glsl` calls only `giHemisphereFactor` (line 29).
- The `shadowing` value is a parameter of the fragment `doLighting` (line 18). The vertex `doLighting` has no such parameter. So the vertex path has no shadow value at all, and `global-illumination.md`, section 4, does not describe one.

Design options, to be chosen before the code is written:
- A. Compute a per-vertex sun visibility in the caller of the vertex `doLighting` (cheap; coarse for large triangles).
- B. Pass the fragment's value through a varying from the vertex shader (not possible: the value is only known per fragment).
- C. Sample the shadow map in the vertex shader (exact on the same texel, costs a texture fetch per vertex).

Recommendation: A, because it costs nothing per fragment and matches the vertex path's purpose. This is a recommendation, not a decision; the choice goes to the user.

Acceptance: the same object, lit by the vertex path and by the per-pixel path, shows the same shadow in the game (Machine).

### 6.2 Texture set defaults (Q27, pending the user)

Current heuristics are in `texture-sets.md`, section 3. They stay until checked on real textures. The normal map convention (OpenGL or DirectX) is decided after the check. Until then, `normal` is copied unchanged, as the rule in `texture-sets.md` says.

---

## 6.2a Proposal: Vulkan minimum (decision for the user)

`render-architecture.md`, 2.1 says Vulkan 1.3 core only. NVIDIA lists Turing (the reference GTX 1660) as experimental for Vulkan 1.3 (`references.md`, section 7). Descriptor indexing, which the bindless design needs, is core from Vulkan 1.2.

Proposal: minimum Vulkan 1.2 with descriptor indexing required; Vulkan 1.3 features used only when present. This is a proposal, not decided. The user chooses.

## 6.3 Non-goals (for this plan)

- macOS (Q20).
- HarfBuzz and complex text shaping (Q29).
- Height and parallax mapping in the first renderer (Q31).
- Impostors for distant objects (Q25).
- Removing the GL path before Vulkan parity (Q19).

## 6.4 Risks

| Risk | Effect | Action |
|---|---|---|
| The GL default path has no bindless textures (GL 4.3 has no core equivalent of descriptor indexing) | The Q21 design does not apply to GL. | GL path uses texture arrays or atlases. Written into `render-architecture.md`, section 2.3. |
| Q16 (GL 4.3) cuts off machines below 4.3 | Users on old hardware lose the default path. | Release notes; decision on a fallback is the user's. |
| MyGUI removed (Q22) and litehtml does the layout | Layout cost and text width mismatch on every window. | Measure in S6; text width from the atlas (A7b in `algorithms.md`). |
| Frame budget (`performance-and-tools.md`) is not met on a GTX 1660 | Late redesign of passes. | First measurement at S3 revises the budget; passes can be cut by the compile-time switch. |
| Shader cache reused after a change in defines | Wrong shader runs. | Cache key includes defines and pack version, not only the source hash. |
| texconv heuristics wrong on real textures (Q27) | Wrong materials in game. | Check on the user's data in S2. |

## 7. Decisions recorded from the user

- **Q11.** Planning stage closes first. Then work moves to `AINO-render-dev`. Labels: alpha, beta, rc, release, fix.
- **Q16.** Default GL path needs GL 4.3. Machines below 4.3 lose the GL default path; the release notes must say so.
- **Q27.** Normal maps: OpenGL convention. Other heuristics still need a check on real textures.

## 8. What happens next

1. S0 documentation is complete when the user accepts this plan.
2. Q5 is handled in the `openmw-default` pack design (S2c).
3. S1 starts on the user's machine: the agent writes `rhi` with L1 tests where possible, and the user runs `rhi-test`.
4. The machine checks in section 5 are run by the user as each stage needs them. Results go to `REPORTS.md`.
