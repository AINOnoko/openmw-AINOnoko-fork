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

### Q4. Are the default strengths right? (hemisphere 0.35, shadow 0.5)

- Unknown: the values were chosen by reasoning, not by looking at scenes.
- To settle: compare screenshots of interiors and exteriors at several values.

- Decided (user): tune the strengths from screenshots. Needs a game build and scenes. Not done.

### Q5. Should vertex-lit objects get the shadow term too?

- Current behaviour: vertex lighting applies only the hemisphere term. Per-pixel lighting applies both terms.
- Why it matters: some objects may look different depending on which lighting path they use.
- Options: leave it as it is and document it in the tooltip, or add a shadow term to the vertex path (it has no shadow input today).

- Decided (user): add the shadow term to the vertex path. Needs a shadow input in the vertex shader. Not done: cannot compile here.

### Q6. Is `giUp` correct for every camera?

- Current assumption: the view matrix has no scale, so the third row of the world-to-view matrix is the view-space direction of world up. This holds for an ordinary camera.
- To settle: look at the sky/ground contrast in a scene with the camera rolled or pitched. If it looks wrong, normalise `giUp` in the C++ code.

## Code quality

### Q8. Do the shaders compile?

- Mostly settled: the build compiles the shaders (`docs/agents/feature/global-illumination/REPORTS.md`, section 17). `glslangValidator` and `glslc` are not installed in the sandbox, so no separate check was run.
- To settle: nothing more is needed unless a shader fails in the game. Otherwise validate `gi.glsl` and the two lighting files with `glslangValidator`.

## Documentation and process

### Q9. Should `BUILD.md` be translated?

- Former state: `BUILD.md` was in Russian only (the Russian text is in git history before this commit). The README files in six languages link to it.
- Options: keep Russian only, or translate into English first.
- The user decides.

- Decided (user): translate `BUILD.md` into English. Done: `BUILD.md` is now in English, commands and flags unchanged.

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

### Q27. Texture-set heuristics: which defaults and which meanings?

- Unknown: Morrowind has no metallic or roughness data. The converter uses roughness = 1 - gloss, roughness 0.8 when no gloss map exists, metallic 0, and treats the dark map as ambient occlusion. Dark maps may be lightmaps.
- Unknown: whether the bump maps use the OpenGL or the DirectX normal convention. The converter copies them unchanged.
- To settle: look at a few converted materials in the game (or a viewer) and compare with the current shader. Choose the defaults and the convention, then update `tools/texconv/texconv.py` and the feature document.
- The user decides the defaults.

- Decided (user): check the heuristics on real textures before keeping them. Needs the user's Morrowind data. Not done.

## Resolved

### Q7. Do the changed C++ files pass clang-format?

Answer (checked): clang-format 14.0.6 (the version in `CODESTYLE.md`). `lightmanager.{cpp,hpp}`, `renderingmanager.cpp` and `settingswindow.cpp` pass. `components/settings/categories/shaders.hpp` had one long line; it was wrapped with clang-format and now passes.

### Q3

Answer (user): keep `global illumination` default `false`.

### Q10

Answer (user): keep everything in `AINO-render-init`.

### Q19

Answer (user): drop GL when Vulkan is ready. Keep GL until then only as the working path (no new GL features). Record in `render-architecture.md`, section 3.

### Q20

Answer (user): no macOS target. Vulkan on Windows and Linux only.

### Q21

Answer (user): choose the more optimised option. Chosen: bindless textures (descriptor indexing, Vulkan 1.2 core). Reason: fewer descriptor-set switches across thousands of materials. Mid-range GPUs support it.

### Q22

Answer (user): UI drawn in its own pass, without MyGUI.

### Q23

Answer (user): milestones M0 to M2 first.

### Q24

Answer (user): chunk grid is the cell grid.

### Q25

Answer (user): simplified meshes for far levels, not impostors.

### Q26

Answer (user): remove `viewing distance` as a setting. The LOD range replaces it.

### Q28

Answer (user): run the new UI and the old one side by side until the transition is complete. The Lua API stays on the old UI until then.

### Q29

Answer (user): FreeType with our own glyph atlas. No HarfBuzz in this version.

### Q30

Answer (user): settings window is the pilot.

### Q31

Answer (user): no height (parallax) in the first renderer. Height is not extracted for now.


### Q17. Does the renderer layer replace OSG's draw path or sit in front of it?

- Answer (user): replace it. The renderer is to be Vulkan, and the whole rendering stack is rewritten, not only the post-processing. Details: `docs/agents/features/render-architecture.md`.

### Q18. What frame time and hardware are the targets?

- Answer (user): mid-range PC, 1080p, 60 FPS.
