# Register of features

Register of the features that this branch adds or changes. Each feature has its own document in `docs/agents/features/`. This is a manual register: update it by hand when a feature is added, changed in status, or removed.

| Feature | Status | Document | Main files |
|---|---|---|---|
| Global Illumination (GI-lite): hemispherical ambient light and shadowed sun ambient | Built, not verified in game | `docs/agents/features/global-illumination.md` | `files/shaders/lib/light/gi.glsl`, `components/sceneutil/lightmanager.cpp`, `apps/openmw/mwrender/renderingmanager.cpp`, `components/settings/categories/shaders.hpp` |
| Custom render stack: own renderer, shader packs, distant objects (Minecraft-mod analogues: Sodium, Iris, Voxy) | Architecture proposed (Vulkan, full replacement), not started | `docs/agents/features/custom-render-stack.md`, `docs/agents/features/render-architecture.md` | `apps/openmw/mwrender/postprocessor.cpp`, `components/fx/`, `components/shader/shadervisitor.cpp`, `components/sceneutil/lightmanager.cpp` |
| Full PBR texture sets (one folder per material, one file per role, layout v2) with a converter from Morrowind-style textures | Layout v2, converter tested on generated images | `docs/agents/features/texture-sets.md` | `tools/texconv/texconv.py`, `tools/texconv/test_texconv.py` |
| CSS-driven user interface on litehtml, replacing MyGUI | Proposed, not started | `docs/agents/features/css-ui.md` | `components/fontloader`, `components/myguiplatform`, `components/lua_ui`, `components/widgets`, `files/data/mygui/` |
| Flow schemes for the planned render stack, UI, streaming and texture conversion (A1 to A9) | Design, not implemented (A9 implemented) | `docs/agents/features/algorithms.md` | `tools/texconv/texconv.py` (A9) |
| Performance budgets (60 FPS, GTX 1660) and Unix-style tools (frametime, passtime, drawstat) | Design, not implemented | `docs/agents/features/performance-and-tools.md` | — |
| Functional decomposition: 138 functions across 17 modules, with stage, inputs, outputs, failure cases and test level | Design | `docs/agents/features/functional-decomposition.md` | `tools/texconv/texconv.py` (13 functions exist) |
| Algorithms and mathematics: choice and formulas for culling, LOD, sorting, clustered lights, PBR, post-processing, fog, clouds, GI, compression; each entry marked checked, unchecked or proposal | Design | `docs/agents/features/algorithms-and-math.md` | none yet (formulas in `texconv.py` and planned shaders) |

Status values: `Planned`, `Architecture proposed`, `Implemented, not compiled`, `Built, not verified in game`, `Verified`, `Removed`.
