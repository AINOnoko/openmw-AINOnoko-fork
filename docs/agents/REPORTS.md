# Report for branch `AINO-render-init`

Base: `feature/global-illumination` at `138cff494e`. The report of the base branch is archived in `docs/agents/feature/global-illumination/REPORTS.md`.

Goal: a custom render stack for OpenMW, in three layers, modelled on Minecraft mods:
- Sodium-like renderer (our own batching and state management instead of the current scene path).
- Iris-like shader packs (our own pack format and loader instead of `omwfx`).
- Voxy-like distant objects (voxel or LOD representation for far terrain and objects).

Stage 1 (this branch, analysis and documentation only): read the current renderer and post-processing code, record what depends on it, and write the design. No code changes yet.

## Commits

(none yet)

## Decisions made by the user

- Q17: full replacement of the render path, not a layer over OSG. Target API: Vulkan.
- Q18: mid-range PC, 1080p, 60 FPS.
- New branch from `feature/global-illumination`, name `AINO-render-init` (confirmed).
- Do not use the built-in shader features of OpenMW: `omwfx` and the `modern_graphics` chain are to be replaced.
- Target look: Photon-like, with full features (PBR, volumetric fog and clouds, global illumination, post-processing).
- Stage 1 is analysis and documentation first.

## Open items

- Stage 1 analysis is not started.
- The sandbox cannot build OpenMW or run it on a GPU. Code from this branch must be built and checked on the user's machine.

## Procedure at merge or fork

See `AGENTS.md`, section 10.

## Stage 1: analysis (in progress)

- New document: `docs/agents/features/custom-render-stack.md`. It maps the current post-processing (`omwfx`, `PostProcessor`, `PingPongCanvas`), the scene shaders and the light manager, and lists which parts of the Photon-like look exist in the base branch.
- New open questions: Q16 (GL version), Q17 (renderer layer: replace OSG's draw path or sit in front of it), Q18 (target hardware and frame time).
- Register updated: `docs/agents/registers/features.md`.
- Nothing is built or run. The analysis reads the code only.

## Stage 2: render architecture (proposal)

- New document: `docs/agents/features/render-architecture.md`. Layers (RHI, frame graph, renderer, shader packs, scene and assets, UI), milestones M0 to M7, risks, and the decisions the user must make.
- Q16 answered from code: desktop builds request no GL version; scene shaders are GLSL 1.20; some are 3.30; compute shaders (GL 4.3) are used only by the optional clustered lighting and the ripples path.
- Measured in the code: 372 files include OSG headers; 8 files call `gl*` directly.
- New open questions: Q19 (keep the GL fallback), Q20 (macOS and MoltenVK), Q21 (bindless textures), Q22 (MyGUI platform), Q23 (first milestone).
- Nothing is implemented or built.

## Design principles for the render stack

- The user asked for modularity and simplicity in the Unix way. The principles are section 0 of `docs/agents/features/render-architecture.md`: one job per module, narrow interfaces, text at the edges and binary inside, small tools that compose, no hidden global state, each layer testable alone, replace rather than patch.
- Modules and their test programs are listed in section 2 of the same document. Offline tools (`shaderc`, `packcheck`) are separate executables.

## Chunks and dynamic LOD (proposal)

- Requested by the user: replace the draw-distance cutoff with chunks that carry dynamic LOD.
- Found in code: terrain already has a quadtree LOD (`components/terrain`), and objects already have chunks (`apps/openmw/mwrender/objectpaging.cpp`, 1234 lines). The proposal unifies them: one chunk model, LOD by screen-space error, streaming, render-only LOD.
- Added to `docs/agents/features/render-architecture.md`, section 2.8. Render items get `chunkId` and `lodLevel` from M2. Object chunks with dynamic LOD are part of M7.
- New open questions: Q24 (chunk grid), Q25 (simplified meshes or impostors), Q26 (whether `viewing distance` stays).

## Role-based texture sets and converter

- Specification: `docs/agents/features/texture-sets.md`. One folder per material: `albedo.png`, `normal.png`, `orm.png` (AO, roughness, metallic), `emissive.png`, `detail.png`, `decal.png`, and `material.toml`.
- Converter: `tools/texconv/texconv.py` (Python, Pillow). Maps Morrowind slots (base, bump `_n`, dark, gloss, glow, detail, decal) to roles. Optional mapping file for non-standard names. `--dry-run`, `--max-size`. Output lines are `level: material: message`.
- Tests: `python3 -m unittest tools/texconv/test_texconv.py`, 13 tests, all pass. They use generated images. No game assets were used, because the sandbox has none.
- Registers: `tools/` added to the tools category in `generate.py`, which previously had no rule for it.
- Not checked: the normal-map convention (OpenGL or DirectX) against the shader; the roughness and metallic defaults; whether the dark map is an ambient-occlusion map. Open as Q27 in the feature document.
- Not in v1: NIF-based slot mapping, block compression, mipmaps.

## Full PBR texture set (v2) and CSS UI (proposal)

- Texture layout is now v2: separate files, one per role (`albedo`, `opacity` only when the base is not opaque, `normal`, `roughness`, `metallic`, `ao`, `emissive`, and map-only `height`, `subsurface`, `porosity`). The packed `orm.png` of v1 is gone. Converter `tools/texconv` is at version 2 and passes 16 tests.
- Converter: roughness, metallic and ao are always written, with defaults recorded in `material.toml`. Map-only roles come from the mapping file, never from a naming convention.
- UI: decided to use litehtml (BSD-3, C++17, no drawing or font library, no JavaScript) and to replace MyGUI for all windows. Specification: `docs/agents/features/css-ui.md`.
- Facts found: 61 layouts, 166 source files include MyGUI headers, `components/fontloader` and the Lua UI (`components/lua_ui`) are built on MyGUI.
- New open questions: Q28 (Lua UI API), Q29 (font stack), Q30 (pilot window), Q31 (PBR roles for the first renderer).

## Walk through the open questions

- Decided by the user (recorded in `docs/agents/OPEN_QUESTIONS.md`, section Resolved): GL dropped once Vulkan is ready; no macOS; bindless textures (chosen for optimisation); UI as a separate pass without MyGUI; M0 to M2 first; chunk grid equals the cell grid; simplified meshes for far levels; `viewing distance` removed; Lua UI runs side by side during the transition; FreeType without HarfBuzz; settings window as the pilot; no parallax in the first renderer; GI default stays `false`; everything stays in `AINO-render-init`.
- Decided, not done: shadow term in the vertex path (Q5), translation of `BUILD.md` into English (Q9), tuning the GI strengths from screenshots (Q4), checking the texture heuristics on real Morrowind textures (Q27).
- Checked: Q7. clang-format 14.0.6 passes on the changed C++ files. `shaders.hpp` was reformatted (one line wrapped).
- Still open and not decidable here: Q1, Q2, Q8, Q15 (need a game build), Q6 (needs a camera test), Q12, Q13 (need the model to run), Q11 (merge target, later), Q16 (partly answered; the minimum GL version of a default install is unknown).

## Flow schemes (design)

- New document `docs/agents/features/algorithms.md`: nine flow schemes in plain text. A1 frame loop, A2 LOD selection with hysteresis, A3 chunk streaming, A4 frame graph build, A5 sorting and batching, A6 shader pack loading, A7 UI load, frame and input, A8 settings propagation, A9 texture conversion (implemented).
- Every scheme names its owning module and the section of the architecture it follows. Text schemes were chosen so they read in any viewer.

## Stage 0 documentation

- `BUILD.md` translated into English (Q9). Commands, flags and file names are unchanged; the content was checked line by line against the Russian text.
- New `docs/agents/features/development-plan.md`: stages S0–S8, module contracts (`rhi`, `framegraph`, `renderer`, `nifrender`, `sceneinput`, `uirender`, `packcheck`, `shaderc`, `texconv`), verification levels L1–L3, stage gates, a closure table for every open question, the Q5 design (shadow term in the vertex path).
- Open after this stage: Q1, Q2, Q4, Q6, Q8, Q12, Q13, Q15, Q27 need the user's machine or model run; Q11 and Q16 need the user's decision.

## Decisions recorded after planning

- Q11: after planning, work moves to `AINO-render-dev`; labels alpha, beta, rc, release, fix. The branch is not created yet.
- Q16: default GL path needs GL 4.3. Consequence: machines below 4.3 lose the GL default path.
- Q27: normal maps use the OpenGL convention. Other texture heuristics still need a check on real textures.

## Performance and Unix way (design)

- New `docs/agents/features/performance-and-tools.md`: frame budget 16.67 ms split CPU 6 ms / GPU 12 ms, per-pass GPU targets, VRAM target 3.5 GB of 6 GB on GTX 1660, measures and the reason for each, stage gate on median and 99th percentile, Unix rules for tools and log records, tool list (frametime, passtime, rendercap, drawstat, shaderc, packcheck, texconv).
- Budgets are targets, not measurements. The first measurement on the reference GPU revises them.

## Research pass: sources compared with our documents

- New `docs/agents/features/references.md`: bindless (Vulkan 1.2 core, GL bindless is an extension), frame graph (pass pruning, aliasing), clustered shading (depth pre-pass), GPU-driven draws (MDI, core in GL 4.3), NVIDIA practice (pipeline cache, specialization constants), Unix rules versus our principles, Voxy (LOD transitions, far shadows, disk cache), GTX 1660 Vulkan status.
- Correction: GTX 1660 is listed for Vulkan 1.3, but NVIDIA marks Turing experimental. The earlier claim "Vulkan 1.3 capable" is withdrawn in `performance-and-tools.md`.
- Applied: pass pruning and depth pre-pass in `algorithms.md` A4 and A1; pipeline cache, specialization constants and submit rule in the performance doc; Vulkan 1.2 minimum as a proposal in `development-plan.md`, section 6.2a; MDI on the GL path in `render-architecture.md`.
- Not applied, awaiting the user: principles 11–13 (silence, least surprise, clarity).
- Not covered yet: litehtml, FreeType, Sodium and Iris internals, Photon.

## Performance audit of the design

- New `docs/agents/features/performance-audit.md`. Finding: the budgeted rows sum to 12.0 ms, but the passes listed in the design (depth pre-pass, cluster and cull compute, SSAO, SSR) have no budget. The Photon-like look has no quality presets. Uncompressed PNG textures without mipmaps are the largest VRAM risk (estimate: one cell with 300 materials at 512² takes about 4.7 GiB without compression). The CPU budget covers rendering only. The far LOD has no limit.
- Recommended: quality presets, budget rows for every pass, block compression before S3, a total CPU budget. Decisions for the user are listed in section 8 of the audit.

## Shader packs, texture compression, 120 FPS target (design)

- New `docs/agents/features/shader-packs.md`: three modes (`none`, `openmw-default`, third-party), pack format (`pack.toml`, passes, settings with types and defaults), engine resources and uniform names (API 1), loader lifecycle, settings tab generated from the manifest, failure rule (fall back to `none`, report), security.
- New `docs/agents/features/texture-compression.md`: research with sources (BCn, NTC modes and costs, bc7e and bc7enc), decision per role (BC7, BC5, BC4), KTX2 container (proposal), `texcomp` plus `texconv` composition, tests and acceptance.
- Target changed to 120 FPS on GTX 1660 (8.33 ms). The GPU rows in `performance-and-tools.md` sum to 7.5 ms against a 7.0 ms target. The default preset does not fit on paper; this is recorded as a known gap.
- Plan: S2a (texture compression), S2b (pack base), S2c (`openmw-default` as a pack) added.

## User decisions (this stage)

- Q33: KTX2 container (`texture-compression.md`, section 3).
- Q34: pack failure falls back to `none` with a notice (`shader-packs.md`, section 6).
- Q35: NTC added to the converter in Inference on Load mode only; Inference on Sample stays out (`texture-compression.md`, section 6).
- Q32: scope of 120 FPS by preset postponed until the first measurement on the GTX 1660.

## NTC gate

- NTC only on NVIDIA RTX 30 series and newer (`texture-compression.md`, section 3a). Compression refuses on other GPUs; the runtime uses NTC only on passing GPUs and BCn elsewhere.
- Consequence: the GTX 1660 reference card cannot test NTC. NTC tests need an RTX 30+ machine.

## Question round (user answers)

- Q36 Vulkan 1.2 minimum; 1.3 optional.
- Q37 principles 11–13 added to `render-architecture.md`.
- Q38 opacity as a separate BC4 file.
- Q39 Q5 decided inside the `openmw-default` pack (S2c), not in the engine.
- Still open and not answerable here: Q1, Q2, Q4, Q6, Q8, Q12, Q13, Q15, Q27 (need the user's machine or a model run).
- The RTX 30+ scope for NTC (includes RTX 40 and 50) is still unconfirmed.
- NTC scope confirmed (user): RTX 30 series and newer, including RTX 40 and RTX 50.

## Verification pass (sources for every decision)

- New `docs/agents/features/verification.md`: each claim with a status (confirmed, corrected, partly, not checked, design) and its sources.
- Corrected: NTC minimum (compression Turing; load SM6; GTX 1000 validated); NTC needs Vulkan 1.3 (added to the gate); NTC SDK version 0.10.1 beta; litehtml mouse API (`on_*` functions, not `findElementAt`); MyGUI Vulkan risk closed; stale MyGUI options in `render-architecture.md`; BC coverage wording.
- Not checked: GL core versions of BPTC and RGTC; litehtml license and input features; Frostbite slides; NVIDIA's own NTC benchmarks; per-GPU BC coverage; all performance targets.
- Q40 (user): --force for NTC compression; bypasses the converter device gate only, warns, marks output; runtime gate unchanged (texture-compression.md, 3a).
- Q41 (user): NTC on GTX 1660 only in debug mode (texture-compression.md, 3b). Test steps written; the code is not written yet.

## Functional decomposition

- New `docs/agents/features/functional-decomposition.md`: 138 function IDs across 17 modules (rhi, framegraph, renderer, nifrender, sceneinput, uirender, ui-litehtml, textatlas, shaderc, packcheck, shaderpack, packsettings, texcomp, ktx2, texconv, ntc, engine-glue). Each row: ID, signature, inputs, output, failure cases, test level. 13 functions exist (texconv).
- Traceability table maps each algorithm A1–A9 to its functions.
- Six gaps listed (streaming budget, mesh and texture cache, shader cache I/O, frame timers, GPU culling, settings store) so they are not assumed to exist.

## Algorithms and mathematics

- New `docs/agents/features/algorithms-and-math.md`: choice and formula per area (conventions, transforms, culling, LOD, sorting, clustered lights, PBR/GGX, normal maps, exposure, TAA, bloom, height fog, volumetric fog, clouds, GI, compression sizes).
- Each entry is marked: source checked, known but not re-checked, or proposal. Only block sizes (BC4/5/7) are source-checked in this session.
- Section 12 lists 12 items to verify against fetched sources before the matching stage starts.
- Open point: the "6–8x" compression ratio is not in `texture-compression.md`; the block arithmetic gives 4x for BCn alone.

## Planning decisions (user, this stage)

- Q42: MyGUI kept beside litehtml during the transition; removal decided at the end of S6.
- Q43: machines below GL 4.3 keep the vanilla OpenMW rendering path.
- Q44: LOD far distance 7168 for now; final value by measurement on GTX 1660.
- Fixes: NTC gate marked as the user's rule (Q35); Vulkan 1.3 on Turing marked experimental; Frostbite source marked NOT VERIFIED; two new documents linked in `development-plan.md`.

## Check pass (this stage)

- `algorithms-and-math.md`: section 12 rewritten as a results table. Confirmed: plane extraction, clustered slicing, Toksvig, Smith visibility, ACES (pre-exposure note added), TAA clamp, bloom chain, froxel integral. Not checked: height fog, clouds, SH weights, normal-error threshold.
- `performance-audit.md`: section 0 added with the 120 FPS sums. Low 6.7 ms (margin 0.3); Medium 7.5 ms (over by 0.5); High not reachable on GTX 1660 with the stated rows. Estimate only.
- `verification.md`: section 5 added with this pass's results and two open rows (Frostbite, 6–8x).
- `references.md`, section 4: NVIDIA recommendations confirmed; MDI bullet not re-checked.

## Threshold pass (before S1)

- Verified: height fog (Quilez), cloud approach (Schneider 2015: Perlin-Worley, Worley FBM, curl), SH weights (Ramamoorthi-Hanrahan). `algorithms-and-math.md` 9.1, 9.3, 10 now marked confirmed; the plain-FBM cloud proposal is flagged as simpler than the source.
- Budget: default preset is Low until measured (Low 6.7 ms of 7.0 ms; Medium 7.5 ms). Rule written in `performance-and-tools.md`, A1.
- Not done: S1 code, branch `AINO-render-dev`. S1 needs the user's machine for L2.
- S0 closed (documentation). Carry-over, not blocking S1: Q32 (presets, measurement), Q1, Q2, Q4, Q6, Q8, Q12, Q13, Q15, Q27 (machine), the MDI bullet in `references.md` 4, Frostbite FrameGraph (`references` 6, unverified), the compression ratio (6–8× not supported).

## Algorithm diagrams

- `docs/agents/features/diagrams/`: 11 SVG flow diagrams (A1, A2, A3, A4, A5, A6, A7a–c, A8, A9), generated by `gen.py` with no external tools. Overlap check passes; layout not inspected visually.
- Errors found and fixed while drawing: A1 UI step pointed to A8 (now A7); A3 priority wording in `algorithms-and-math.md` 4.4 now matches A3 (`error_px`); default roughness in `algorithms-and-math.md` is 0.8 (code), not 0.7.
- A7c: litehtml has no hit test, so the diagram shows our own hit test.

## All algorithm diagrams

- 21 SVG diagrams in `docs/agents/features/diagrams/`: A1–A9 (with A7 split into a, b, c) from `algorithms.md`, and M1–M10 from `algorithms-and-math.md` (culling, clustered lights, TAA, exposure, volumetric fog, clouds, probe GI, texture format choice, NTC gates in the converter and at runtime).
- All generated by `gen.py`; the overlap check passes for all 21. Not inspected visually; the README lists this limit.

## Response to the external audit (`AINO-render-init-audit.md`)

- Scope check: the audit's HEAD `0d3cc8b31e` (fork `AINOnoko/openmw-AINOnoko-fork`, with GI-lite, MRT, `modern_graphics`, `setup.sh`) is not in this workspace. The workspace branch is `AINO-render-dev` with the agent documents only. Audit findings about code (F-1, F-6 to F-10) were not verified here; they need that branch.
- Fixed in this workspace:
  - F-4 (texconv): a `base:` entry in the mapping wrote the TOML key twice. Reproduced, fixed in `write_manifest`, regression test added (17 tests pass).
  - F-13 (algorithms-and-math 7.5): the metallic and AO rows did not match the code; corrected.
  - 6–8x (F-13 part): the figure is in `texture-compression.md`. My earlier claim that it was absent was wrong. Corrected to per-role 4x / 8x, set ratio 4–5x estimate, 6–8x an upper bound.
  - F-14: broken cross-references in `algorithms.md` (`custom-render-stack.md` 2.4 → `shader-packs.md`), `functional-decomposition.md` (2.13 → 2.15), `performance-and-tools.md` B2 example (`texconv --in/--out`, not `--dry-run textures/`).
  - `verification.md`: height fog, clouds and SH rows now point to the confirmed section 5.2.
- Open from the audit (not done here): F-12 (append-only feature documents with superseded sections, e.g. `development-plan.md` 6.2a, 4, 5; `references.md` 8; `performance-and-tools.md` header), F-16 (OPEN_QUESTIONS hygiene), F-15 (counters without "as of" commit).
