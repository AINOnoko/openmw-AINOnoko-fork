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
