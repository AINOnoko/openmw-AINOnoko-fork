# Open questions

Questions that are not settled yet. Each entry says what is unknown, why it matters, and what would settle it. When a question is answered, move it to the "Resolved" section with the answer and the commit that settled it. Do not delete it.

Branch: `AINO-render-init` (base: `feature/global-illumination`). Details of the audit: `docs/agents/feature/global-illumination/REPORTS.md`, section 10.

## Blocking

## Design

### Q4. Are the default strengths right? (hemisphere 0.35, shadow 0.5)

- Unknown: the values were chosen by reasoning, not by looking at scenes.
- To settle: compare screenshots of interiors and exteriors at several values.

- Decided (user): tune the strengths from screenshots. Needs a game build and scenes. Not done.

### Q5. Should vertex-lit objects get the shadow term too?

Updated (user, this stage): the answer is decided inside the `openmw-default` pack, not in the engine. Owner: S2c (`shader-packs.md`). Not an engine change now.

- Current behaviour: vertex lighting applies only the hemisphere term. Per-pixel lighting applies both terms.
- Why it matters: some objects may look different depending on which lighting path they use.
- Options: leave it as it is and document it in the tooltip, or add a shadow term to the vertex path (it has no shadow input today).

- Decided (user): add the shadow term to the vertex path. Not done: cannot compile here. Gap found in review: `doLighting` in the vertex path (`lighting_vertex_impl.glsl`) has no `shadowing` parameter at all; the fragment path gets it from its caller. The source of the vertex value is not chosen yet (see `development-plan.md`, section 6.1).

### Q6. Is `giUp` correct for every camera?

- Current assumption: the view matrix has no scale, so the third row of the world-to-view matrix is the view-space direction of world up. This holds for an ordinary camera.
- To settle: look at the sky/ground contrast in a scene with the camera rolled or pitched. If it looks wrong, normalise `giUp` in the C++ code.

## Code quality

## Documentation and process

### Q9. Should `BUILD.md` be translated?

- Former state: `BUILD.md` was in Russian only (the Russian text is in git history before this commit). The README files in six languages link to it.
- Options: keep Russian only, or translate into English first.
- The user decides.

- Decided (user): translate `BUILD.md` into English. Done: `BUILD.md` is now in English, commands and flags unchanged.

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

## Render architecture (branch `AINO-render-init`)

## Resolved

### Q1. Does GI-lite work correctly in the game?

Answer (checked on the user's PC, GTX 1660 SUPER, OpenGL 4.6.0, Morrowind data, temp config, 2026-12-29): yes. The game runs, the shaders compile without errors, and toggling `global illumination` in the settings window changes the rendered scene at runtime: mean luminance 88.7 with GI on vs 92.7 with GI off, and 60.2% of pixels change by more than 5/255. This confirms that `giUp`, `giHemisphereStrength` and `giShadowStrength` reach the shaders. Details in `docs/agents/REPORTS.md`.

### Q2. Is the settings window still valid after the layout fix?

Answer (checked, 2026-12-29): yes. The settings window opens without MyGUI layout errors. The GI checkbox uses the same `MW_Button` skin as the other checkboxes, and the Lights tab shows the checkbox and both sliders; the checkbox toggles GI at runtime. A separate problem was found and fixed: at 1024x768 with the old default geometry (`[Windows] settings y = 0.1`, `h = 0.8`), `Shadowed Ambient Strength`, Reset and OK were clipped below the window. `SettingsWindow` geometry is applied by `WindowManager::trackWindow` from `[Windows]` in `files/settings-default.cfg`, so changing the layout's `Window` size or `MinSize` had no effect. Fixed by setting `settings y = 0.05` and `settings h = 0.9` in `files/settings-default.cfg` and rebuilding `defaults.bin` (`ninja -C build openmw`). Verified at 1024x768: the GI checkbox, both sliders, Reset and OK are visible.

### Q8. Do the shaders compile?

Answer (checked, 2026-12-29): yes. `glslangValidator` on `gi.glsl` exits 0, and the game compiles and renders the shaders without errors on the NVIDIA GTX 1660 SUPER (OpenGL 4.6.0) and on llvmpipe (OpenGL 4.6). No shader compilation errors appear in the logs.

### Q41. Can the game use NTC on the GTX 1660?

Answer (user): yes, in debug mode, for testing. Recorded in `texture-compression.md`, section 3b: compiled only in debug builds, switched by `texture.ntc_debug` or `--ntc-debug`, visible in settings and logs, Inference on Load only. The release rule (RTX 30+) is unchanged.

### Q40. `--force` for NTC compression

Answer (user): add `--force`, which forces NTC compression on any GPU. Recorded in `texture-compression.md`, section 3a. Scope as written there: the flag bypasses only the converter's device gate, prints a warning, marks the output as forced, and does not change the runtime gate. Open point for the user: whether `--force` should also allow the game to use the forced NTC files on unsupported GPUs (not decided; the current design says no).

### Q36. Minimum Vulkan version

Answer (user): Vulkan 1.2 minimum. 1.3 features only when present. Recorded in `render-architecture.md`, section 2.1.

### Q37. Principles 11–13

Answer (user): add all three (silence and repair, least surprise, clarity). Recorded in `render-architecture.md`, section 0.

### Q38. Opacity storage

Answer (user): a separate BC4 file, one role per file. Recorded in `texture-compression.md`, section 2.

### Q39. Where Q5 is decided

Answer (user): inside the `openmw-default` pack design, not in the engine now. Recorded in `development-plan.md`, section 6.1.

### Q32. Scope of the 120 FPS target by preset

Answer (user): decision postponed until the first measurement on the GTX 1660. Until then 120 FPS is the target for the default preset, and no preset is proven to reach it. (See `performance-and-tools.md`, A1, and `performance-audit.md`.)

### Q33. Container for compressed textures

Answer (user): KTX2. Recorded in `texture-compression.md`, section 3.

### Q34. What happens when a user pack fails to load

Answer (user): fall back to `none` and show a notice in the settings window. Recorded in `shader-packs.md`, section 6.

### Q35. Neural compression (NTC)

Answer (user): add NTC now, as a converter option, in Inference on Load mode only. Inference on Sample is not added. Recorded in `texture-compression.md`, section 6.

Updated (user): NTC works only on NVIDIA RTX 30 series and newer. The converter refuses NTC on other GPUs; the game uses NTC only on those GPUs and BCn elsewhere. Recorded in `texture-compression.md`, section 3a. Confirmed (user): RTX 30 series and newer, including RTX 40 and RTX 50.

### Q11

Answer (user): the merge is not done now. After the documentation and planning stage, work moves to branch `AINO-render-dev`. Commit and release labels follow the readiness stage: `alpha`, `beta`, `rc`, `release`, `fix`. The branch is created when the planning stage is closed, not before.

### Q16

Answer (user): minimum OpenGL version for the default path during the transition is GL 4.3. Consequence (agent reading, to confirm with the user): machines below GL 4.3 lose the GL default path. The user did not say what happens to them; the release notes must state it. Nothing was decided about a GL 2.1 fallback.

### Q27

Answer (user): normal maps use the OpenGL convention (Y up). The converter copies normals unchanged, as `texture-sets.md` already says. The remaining heuristics (roughness, metallic, AO) are still to be checked on real textures on the user's machine.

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
- Updated (user, later): target is 120 FPS on GTX 1660 (8.33 ms per frame). The 60 FPS budgets are withdrawn; see `performance-and-tools.md`, A1.

### Q42. Keep MyGUI during the transition?

- Answer (user): yes. The old UI runs beside litehtml until the transition ends (Q28). The removal point is decided at the end of S6 by the settings-window pilot.
- Consequence: `uirender` and the MyGUI backend both stay in the tree until S6 closes. MyGUI 3.5.2 is not used for new windows.

### Q43. What happens to machines below GL 4.3?

- Answer (user): they keep the vanilla OpenMW rendering path (the existing OSG pipeline). They do not get the new renderer or its features.
- Consequence: the vanilla OSG path stays in the tree while GL is still a backend. Release notes must say which GPUs get which path. This answer replaces the open point in Q16.

### Q44. Far distance for LOD

- Answer (user): 7168 units for now (as in `settings-default.cfg`). The final value is decided by measurement on GTX 1660 (`algorithms-and-math.md`, 4.3).
