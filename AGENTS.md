# AGENTS.md

You work on OpenMW, an open-source engine for Morrowind (C++20, CMake). This file is your operating manual. Read it fully once, then follow it.

Your context window is small (about 64k tokens). Protect it.

## 1. Context budget

- Never read `FILES.md` or `structure.md` whole. They are about 190 KB and 94 KB. Directory registers are under 7 KB each, so read those.
- Search first, then read a small window:
  - `grep -n "mwrender" docs/agents/registers/engine.md | head -20`
  - `sed -n 120,160p apps/openmw/mwrender/renderingmanager.cpp`
- Pipe large outputs through `head`, `cut -c1-200`, or `tail`.
- Read a source file in ranges of about 150 lines. Use `grep -n` to find the line first.
- Do not paste large outputs into your reasoning. Keep only the facts you need.

## 2. Find things in the registers

Use the directory registers. They are small, one per directory.

| Question | Where to look |
|---|---|
| Where is a file? | Start at `docs/agents/registers/tree/index.md`. Open the subdirectory that leads to the file. Repeat until you reach its directory register. |
| What is in a directory? | `docs/agents/registers/tree/<dir>/index.md`. |
| Which category is a file in? | `grep -rn "<file>" docs/agents/registers/*.md \| head` |
| Which directories belong to a category? | `docs/agents/registers/<category>.md`: `engine`, `editor`, `tools`, `tests`, `components`, `shaders`, `data`, `third-party`, `build-ci`, `docs`, `agents`. Each row links to a directory register. |
| Full tree, down to level 5, one line per directory | `docs/agents/registers/structure.md` (about 94 KB, use `grep`, never read whole). |
| Search every file name | `grep -n "<name>" docs/agents/registers/FILES.md \| head` (about 190 KB, use `grep`, never read whole). |
| Index of all registers | `docs/agents/REGISTERS.md` (short, safe to read). |
| Earlier work on this branch | `docs/agents/REPORTS.md` (read the first 60 lines, then search). |

Example: to find where `mwrender/renderingmanager.cpp` is, open `tree/index.md`, then `tree/apps/index.md`, then `tree/apps/openmw/index.md`, then `tree/apps/openmw/mwrender/index.md`. Each step is a short file.

Never edit a generated register by hand. Run the generator instead (see section 6).

## 3. Project map

| Path | Contents |
|---|---|
| `apps/openmw/` | Game engine. Subsystems: `mwrender` (rendering), `mwgui` (UI), `mwmechanics`, `mwworld`, `mwphysics`, `mwsound`, `mwscript`, `mwlua`, `mwclass`, `mwdialogue`. |
| `apps/opencs/` | Editor (OpenMW-CS). |
| `apps/launcher/`, `apps/wizard/` | Launcher and installation wizard. |
| `apps/openmw_tests/`, `apps/components_tests/`, `apps/opencs_tests/` | GoogleTest unit tests. |
| `apps/esmtool/`, `apps/bsatool/`, `apps/niftest/`, and others | Command-line tools. |
| `components/` | Shared code: `esm3`, `esm4`, `nif`, `nifosg`, `bsa`, `vfs`, `sceneutil`, `shader`, `settings`, `lua`, `terrain`, `resource`, and others. |
| `files/` | Data and resources: `shaders/` (GLSL), `data/` (MyGUI layouts, l10n, scripts), `settings-default.cfg`. |
| `extern/` | Third-party code. Do not edit it. |
| `CI/`, `cmake/`, `.gitlab-ci.yml` | Build and CI. |
| `CODESTYLE.md`, `CONTRIBUTING.md` | Human rules. Read the relevant section when you write code. |

## 4. Working rules

1. Read the code before you change it. Check `REPORTS.md` for decisions already made.
2. Stay in scope. Do not fix unrelated bugs or reformat unrelated code. Mention them in the report instead.
3. Branches: do not commit to `master`. Do not create a new branch without explicit user confirmation. Work in the current branch, `feature/global-illumination`.
4. Commit with a short imperative message, then push to `origin` with the current branch name.
5. Ask the user when the task is ambiguous, when it would change behaviour the user has not mentioned, or when a choice cannot be undone. Do not guess.
6. Say what you did not verify. The sandbox cannot build OpenMW (missing dependencies), so state clearly when code is not compiled.

## 5. Code rules (from `CODESTYLE.md`)

Formatting:
- 4 spaces. No tabs. Lines up to 120 characters.
- Allman braces: the opening brace is on its own line. Lambda bodies are the only exception.
- `int* p`, `int& r`: the `*` and `&` go with the type.
- Always use braces or a line break after `if`, `for`, `while`. Never write `if (x) return 0;` on one line.
- Break lines before binary operators and ternaries.
- No `} // namespace X` comments.

Naming:
- Classes and enums: `CamelCase`. Functions, local variables, parameters: `camelBack`.
- Members: `mName`. Static members: `sName`. No trailing underscore.
- New enums: `enum class Mode { LoadAll, ... }` with `CamelCase` enumerators. Do not copy the old `Prefix_Name` style.
- Namespaces: `MW...` in `apps/openmw`, `CSM...` or `CSV...` in OpenMW-CS, plain names in `components/`.
- Write acronyms as words: `Npc`, not `NPC`. Exceptions: `ESM`, `VFS`.
- Use `std::format` for strings and `std::string_view` for read-only string parameters.

Language:
- C++20. `nullptr`, `override`, `std::clamp`. Use `osg::PI`, not `M_PI`.
- No global variables.
- Use `std::make_unique` or `std::make_shared`. OSG objects are created with `new` and held in `osg::ref_ptr`.
- Rule of Zero: let members manage resources.
- Log with `Log(Debug::Warning) << ...`. Do not use `std::cout` in engine code.
- Include order: the matching header first, then system headers, then project headers.

Tests:
- GoogleTest. Suite names end with `Test`: `VFSPathNormalizedTest`.
- Test names start with `should`: `TEST(VFSPathNormalizedTest, shouldSupportConstructorFromStringView)`.

Shaders and CMake use 4 spaces too (`.editorconfig`).

## 6. Checks you must run

Formatting. Install clang-format if it is missing (`pip install clang-format` works without root). Then check the files you changed:

```
clang-format --dry-run -Werror <file>
clang-format -i <file>          # fix it
```

Full check: `sh CI/check_clang_format.sh`.

After you add, rename, or delete a file, regenerate the registers from the repository root:

```
python3 docs/agents/registers/generate.py
```

This rewrites the directory registers, the category registers, `FILES.md` and `structure.md`. It takes about two seconds. Commit the regenerated files with your change.

Build and tests: the full build needs OSG, Bullet, MyGUI, Boost and more. The sandbox does not have them, so you usually cannot build. Use `BUILD.md` and `CI/before_script.linux.sh` for the real commands. The test binaries are `openmw-tests`, `components-tests` and `openmw-cs-tests`.

## 7. Report

After every change, update `docs/agents/REPORTS.md`:
- Add the commit hash and a short list of changed files.
- Record decisions and why they were made.
- Move unfinished items into "Open items".
- Keep the report in English.

## 8. Language rules

- Agent files (`AGENTS.md`, everything under `docs/agents/`, the generator, registers) are in English.
- Human documents (`README*.md`, `BUILD.md`, `CONTRIBUTING.md`, `CODESTYLE.md`) keep their language.
- Code comments and identifiers are in English.

## 9. Current branch: `feature/global-illumination`

- Done: GI-lite. Hemispheric ambient light and shadow-modulated ambient light. The shader library is `files/shaders/lib/light/gi.glsl`. Settings are in `files/settings-default.cfg` and in the in-game settings window (Lights tab). The C++ side is in `components/sceneutil/lightmanager.{hpp,cpp}` and `apps/openmw/mwrender/renderingmanager.cpp`.
- Not compiled. Not tested in the game.
- Known issue: `files/data/mygui/openmw_settings_window.layout` has a duplicate `name` attribute on `ScriptBox`. It already existed in `master`. Do not change it without a task that needs it.
- Done: README in six UN languages (Russian main), build sections, `BUILD.md`.
- Details: `docs/agents/REPORTS.md`.
