# Register of registers

Registers are generated or hand-written files that describe other files. They live in `docs/agents/registers/`. Every project file belongs to exactly one category, and each category has its own register.

## Directory registers (generated, the finest level)

| Register | What it describes |
|---|---|
| `registers/tree/index.md` | Root of the directory registers. Lists the top-level directories. |
| `registers/tree/<dir path>/index.md` | One register per directory, at every depth. Lists its subdirectories (with links) and its files. |

To find a file, walk down the tree one level at a time, opening one small register per step. Example: `tree/apps/index.md` -> `tree/apps/openmw/index.md` -> `tree/apps/openmw/mwrender/index.md`.

## General registers

| Register | What it describes |
|---|---|
| `registers/FILES.md` | Every project file, grouped by category. |
| `registers/structure.md` | Directory decomposition of the project, down to level 5. Every file is listed under its directory node. |

## Category registers (generated, indexes)

Each category register lists the directories that hold files of its category, with a link to each directory register.

| Register | Category |
|---|---|
| `registers/engine.md` | Game engine (`apps/openmw/`) |
| `registers/editor.md` | Editor OpenMW-CS (`apps/opencs/`) |
| `registers/tools.md` | Tools and launcher |
| `registers/tests.md` | Tests and benchmarks |
| `registers/components.md` | Shared components (`components/`) |
| `registers/shaders.md` | Shaders (`files/shaders/`) |
| `registers/data.md` | Data and resources (`files/`) |
| `registers/third-party.md` | Third-party libraries (`extern/`) |
| `registers/build-ci.md` | Build, CI and infrastructure |
| `registers/docs.md` | Project documentation |
| `registers/agents.md` | Agent materials (`AGENTS.md`, `docs/agents/`) |

## Agent-material registers (hand-written)

| Register | What it describes |
|---|---|
| `registers/instructions.md` | Instructions for agents |
| `registers/reports.md` | Branch reports |
| `registers/registers.md` | The registers themselves |
| `registers/features.md` | Features of this branch, with their status and documents |

## Rules

- Generated registers (directory registers, category registers, `FILES.md`, `structure.md`) are produced by one script. After you add, rename, or delete any file, run this from the repository root:

  ```
  python3 docs/agents/registers/generate.py
  ```

- `FILES.md` is large. Search it with grep and never read it whole.
- Hand-written registers (`instructions.md`, `reports.md`, `registers.md`) and this file are edited by hand when the set of agent materials changes.
- To add a category, add it to `CATEGORIES` and to the path rules in `generate.py`, run the script, and add the new register to the table above.
