# AGENTS.md

Read this file first. It explains the project, the rules for agents, and where the other agent materials are.

## 1. Project

- Project: OpenMW, an open-source engine for the game Morrowind (C++20, CMake).
- Repository in this workspace: a fork, `AINOnoko/openmw-AINOnoko-fork`, of the upstream `OpenMW/openmw`.
- Remote: `origin` (SSH). Default branch: `master`.
- Current working branch: `feature/global-illumination`.
- Main areas: `apps/openmw` (engine), `apps/opencs` (editor), `components/` (shared code), `files/` (data and shaders), `extern/` (third-party code), `CI/` and `cmake/` (build).
- Build instructions: `BUILD.md` (human-facing, in Russian). Build commands were taken from the CI scripts. They have not been run in this workspace.

## 2. Where the agent materials are

All other materials for agents are in `docs/agents/`. Start here:

| Path | Purpose |
|---|---|
| `docs/agents/REGISTERS.md` | Index of all registers. Entry point for finding files. |
| `docs/agents/registers/FILES.md` | Every project file, grouped by category. |
| `docs/agents/registers/structure.md` | Directory decomposition of the project, down to level 5. |
| `docs/agents/registers/<category>.md` | Files of one category (engine, editor, tools, tests, components, shaders, data, third-party, build-ci, docs, agents). |
| `docs/agents/README.md` | Rules for branch reports. |
| `docs/agents/REPORTS.md` | Report for the current branch: what was done, decisions, open items. |

## 3. Rules

1. Read `docs/agents/REGISTERS.md` and `docs/agents/REPORTS.md` before you change anything.
2. Do not create a new git branch without explicit confirmation from the user. Work in the current branch.
3. Do not commit to `master`.
4. After each change, update `docs/agents/REPORTS.md` with what you did and why.
5. After you add, rename, or delete a file, run `python3 docs/agents/registers/generate.py` from the repository root. Then update the manual registers if the change affects them.
6. Commit with a clear message. Push the current branch to `origin` after committing. This has been the workflow so far.
7. All files that agents read must be written in English. Human-facing files (`README*.md`, `BUILD.md`, `CONTRIBUTING.md`, `CODESTYLE.md`) may stay in their own language.
8. When a branch is merged or forked, move `docs/agents/REPORTS.md` into `docs/agents/<branch-name>/REPORTS.md` and leave an empty `docs/agents/REPORTS.md` in place. A branch name with a slash creates nested directories.

## 4. Quick facts for the current branch

- Done: GI-lite (hemispheric ambient lighting and shadow-modulated ambient). Shader library `files/shaders/lib/light/gi.glsl`. Settings in `files/settings-default.cfg` and in the in-game settings window. Not yet compiled or tested in-game.
- Done: README in six UN official languages, Russian as the main file. Build section in every README. `BUILD.md` for Windows, macOS, Debian/Ubuntu, Fedora, Arch.
- Details and commit list: `docs/agents/REPORTS.md`.
