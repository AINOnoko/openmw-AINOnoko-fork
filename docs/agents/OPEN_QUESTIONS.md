# Open questions

Questions that are not settled yet. Each entry says what is unknown, why it matters, and what would settle it. When a question is answered, move it to the "Resolved" section with the answer and the commit that settled it. Do not delete it.

Branch: `AINO-render-init` (base: `feature/global-illumination`). Details of the audit: `docs/agents/feature/global-illumination/REPORTS.md`, section 10.

## Blocking

### Q1. Does GI-lite work correctly in the game?

- Known: the build passes (`ninja -C build openmw`, reported in `docs/agents/feature/global-illumination/REPORTS.md`, section 17). Unknown: the GI effect and the settings window have not been checked in the game.
- Why it matters: the branch is not ready until the effect is seen on screen.
- To settle: run the built game (instructions in `BUILD.md`). Check that the uniforms `giUp`, `giHemisphereStrength` and `giShadowStrength` are set, and the settings window opens.
- Not possible in the current sandbox: the dependencies (OSG, Bullet, MyGUI, Boost, and others) are missing and there is no root access.

### Q2. Is the settings window still valid after the layout fix?

- Unknown: the layout parses as XML now (the duplicate `name` on `ScriptBox` was removed). It is not known whether MyGUI loads the whole window without errors, or whether the new GI controls use the same check-button skin as the other checkboxes.
- To settle: open the settings window in the game, go to the Lights sub-tab, and check that the GI checkbox and two sliders appear and work.

## Design

### Q3. Should `global illumination` default to `true`?

- Current default: `false`, so the shader path does not change the image.
- Why it matters: with `false` nobody sees GI-lite unless they turn it on.
- To settle: decide after the visual check in Q1. The user decides.

### Q4. Are the default strengths right? (hemisphere 0.35, shadow 0.5)

- Unknown: the values were chosen by reasoning, not by looking at scenes.
- To settle: compare screenshots of interiors and exteriors at several values.

### Q5. Should vertex-lit objects get the shadow term too?

- Current behaviour: vertex lighting applies only the hemisphere term. Per-pixel lighting applies both terms.
- Why it matters: some objects may look different depending on which lighting path they use.
- Options: leave it as it is and document it in the tooltip, or add a shadow term to the vertex path (it has no shadow input today).

### Q6. Is `giUp` correct for every camera?

- Current assumption: the view matrix has no scale, so the third row of the world-to-view matrix is the view-space direction of world up. This holds for an ordinary camera.
- To settle: look at the sky/ground contrast in a scene with the camera rolled or pitched. If it looks wrong, normalise `giUp` in the C++ code.

## Code quality

### Q7. Do the changed C++ files pass clang-format?

- Unknown: the GI changes in `lightmanager.cpp`, `lightmanager.hpp`, `renderingmanager.cpp`, `settingswindow.cpp` and `shaders.hpp` were written by hand, and `clang-format` was not run.
- To settle: run `clang-format --dry-run -Werror <file>` on each of them, or run `sh CI/check_clang_format.sh`. Fix the differences with `clang-format -i`.

### Q8. Do the shaders compile?

- Mostly settled: the build compiles the shaders (`docs/agents/feature/global-illumination/REPORTS.md`, section 17). `glslangValidator` and `glslc` are not installed in the sandbox, so no separate check was run.
- To settle: nothing more is needed unless a shader fails in the game. Otherwise validate `gi.glsl` and the two lighting files with `glslangValidator`.

## Documentation and process

### Q9. Should `BUILD.md` be translated?

- Current state: `BUILD.md` is in Russian only. The README files in six languages link to it.
- Options: keep Russian only, or translate into English first.
- The user decides.

### Q10. Which parts of the work go into this branch?

- Current state: GI-lite, the README translations, the build instructions and the agent materials are all in the base branch (archived report: `docs/agents/feature/global-illumination/REPORTS.md`). The user has allowed the README work to go into the current branch. The rule for other work is "new branch only after confirmation".
- To settle: the user decides whether to split the agent materials and build docs into their own branch before the merge.

### Q11. What is the merge target, and when?

- Unknown: the target branch for the merge has not been named.
- Process: section 10.3 of `AGENTS.md`. The merge needs explicit confirmation.

### Q12. Are the large registers still a problem for the model?

- Current state: `FILES.md` (about 190 KB) and `structure.md` (about 94 KB) are grep-only. The directory registers are small (under 7 KB each).
- Unknown: whether the model with a 64k context manages to navigate with them. The navigation has been checked only by reading the links, not by running the model.
- To settle: run a test task with the model. Measure how many tokens it reads to find a file.

### Q13. Is the "Qwen-oriented" `AGENTS.md` correct?

- Unknown: the file was written for a 64k-context model, but it has not been tested with the model.
- To settle: give the model a small task (for example, "find the file that handles the GI uniforms and list its functions") and check that it uses the registers as described.

### Q15. What does GI-lite cost per frame?

- Unknown: the cost has only been estimated from the shader code (about ten ALU operations per fragment, no texture fetches or passes). It has not been measured.
- Why it matters: the setting is meant to be cheap enough to leave on. If it is not, the cost needs to be cut, for example with a compile-time switch.
- To settle: build the branch, pick one scene (an interior and an exterior), and compare the frame time with `global illumination` set to `false` and `true`. Use the same camera position and the same settings otherwise.

### Q16. Which OpenGL version does the engine require?

- Answered from code (branch `AINO-render-init`):
  - Desktop builds request no GL version. SDL creates the context with the driver's default (`components/sdlutil/sdlgraphicswindow.cpp`). The explicit version and ES profile are used only for Android and GL4ES builds.
  - Most scene shaders are `#version 120` (GLSL 1.20, compatibility profile). About 40 files, including `compatibility/*`.
  - Some shaders need `#version 330` (for example `lib/core/lighting_fragment.glsl`, `core/gui.*`, and the `omwfx` file `modern_graphics.omwfx`, `glsl_version = 330`).
  - Compute shaders need GL 4.3 (`core/lighting/cluster.comp`, `core/lighting/cull.comp`, `core/ripples_simulate.comp`). The clustered-lighting path is off by default (`clustered lighting = false`, `files/settings-default.cfg`, line 490). `ripples.cpp` uses the ripples compute shader: whether that path is gated is not checked yet.
- Remaining: the minimum for a default install is GL 2.1 or 3.0 compatibility, depending on what `ShaderVisitor` picks. Not checked.
- Consequence for the design: the default renderer must still work on GLSL 1.20. A new layer can require GL 4.3 only as an optional path.

## Render architecture (branch `AINO-render-init`)

### Q19. Keep the GL path as a fallback, or drop it when Vulkan is ready?

- Options: keep GL behind the RHI until Vulkan reaches parity, or remove GL when Vulkan ships.
- Recommendation: keep GL until parity. Details: `docs/agents/features/render-architecture.md`, section 3.
- The user decides.

### Q20. Is macOS a target?

- If yes, Vulkan runs there through MoltenVK, and the macOS build must be tested on a Mac.
- The user decides.

### Q21. Are bindless textures required?

- Options: bindless (descriptor indexing) or a texture array.
- Unknown: the mid-range GPU limits for each option. Measure on the user's hardware (Q18).

### Q22. How is the UI rendered?

- Options: write a Vulkan platform for MyGUI, or render the UI in its own pass.
- Unknown: whether MyGUI's current platform interface fits Vulkan without changes. Check the MyGUI version in `CI/deps_versions.*` before deciding.

### Q23. Which milestone starts first?

- Recommendation: M0 to M2 (RHI and window, one mesh, one cell without effects) in one branch.
- The user decides.

### Q24. Chunk grid: the cell grid or a separate grid?

- Options: use the existing cell grid (8192 units) at level 0 and merge upward as a quadtree, or define a separate chunk grid.
- Recommendation: the cell grid at level 0. It matches how the game loads data and how `ObjectPaging` already works.
- The user decides.

### Q25. Far levels: simplified meshes or impostors?

- Options: meshes simplified offline, or billboards (impostors) rendered at run time.
- Recommendation: simplified meshes first. Impostors only if the simplified meshes are too costly at mid-range hardware (Q18).
- Unknown: the cost of each on the user's machine. Measure in M7.
- The user decides.

### Q26. Is `viewing distance` kept?

- Options: remove it as a setting and let the LOD range decide, or keep it as an upper bound.
- Why it matters: it is in the user's settings window, and it sets fog and the far plane.
- The user decides.

### Q27. Texture-set heuristics: which defaults and which meanings?

- Unknown: Morrowind has no metallic or roughness data. The converter uses roughness = 1 - gloss, roughness 0.8 when no gloss map exists, metallic 0, and treats the dark map as ambient occlusion. Dark maps may be lightmaps.
- Unknown: whether the bump maps use the OpenGL or the DirectX normal convention. The converter copies them unchanged.
- To settle: look at a few converted materials in the game (or a viewer) and compare with the current shader. Choose the defaults and the convention, then update `tools/texconv/texconv.py` and the feature document.
- The user decides the defaults.

## Interface and textures (branch `AINO-render-init`)

### Q28. Lua UI (`openmw.ui`): keep it for mods, or let it break?

- Facts: `components/lua_ui` is built on MyGUI widgets. Mods depend on it through the Lua API.
- Options: (a) keep the same API on the new UI, so existing mods still work; (b) break it in this version and publish a new API; (c) keep the MyGUI-based Lua UI until the new UI is complete.
- Why it matters: decides how much work the UI rewrite is, and whether existing mods keep working.
- The user decides.

### Q29. Font stack for the new UI

- Facts: `components/fontloader` uses MyGUI's TrueType resources. Replacing MyGUI requires our own text rendering.
- Options: FreeType with our own glyph atlas (recommended), or FreeType plus HarfBuzz for complex scripts.
- The user decides.

### Q30. Pilot window

- Recommendation: the settings window (large, self-contained, uses forms, sliders and tabs).
- The user decides.

### Q31. Which PBR roles are required in the first renderer?

- Facts: `docs/agents/features/texture-sets.md`, layout v2. Roughness, metallic and ao always exist. Height, subsurface and porosity exist only when a mapping file provides them.
- Unknown: whether the first renderer uses height (parallax or displacement). That decides whether height data is worth producing.
- The user decides.

## Resolved

### Q17. Does the renderer layer replace OSG's draw path or sit in front of it?

- Answer (user): replace it. The renderer is to be Vulkan, and the whole rendering stack is rewritten, not only the post-processing. Details: `docs/agents/features/render-architecture.md`.

### Q18. What frame time and hardware are the targets?

- Answer (user): mid-range PC, 1080p, 60 FPS.
