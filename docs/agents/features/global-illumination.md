# Feature: Global Illumination (GI-lite)

Status: implemented in the base branch of `AINO-render-init` (archived report: `docs/agents/feature/global-illumination/REPORTS.md`). The build passes (`ninja -C build openmw`, section 17 of that report). Checked in the game on 2026-12-29: GI-lite renders, the runtime switch changes the image, and the settings controls work (Q1, Q2, Q8 resolved; see `docs/agents/OPEN_QUESTIONS.md`).

## 1. What it does

GI-lite changes only the sun's ambient term. It does not trace rays. It has two parts:

1. **Hemispherical ambient.** A surface that faces the sky gets more sun ambient light than a surface that faces the ground. The factor is chosen so that its average over all normal directions is 1.0. Overall ambient brightness is kept, and only the sky/ground balance changes.
2. **Shadowed ambient.** In the per-pixel path, sun ambient light is reduced in shadowed areas. The point-light ambient term is not changed.

No ray tracing, no extra render pass, no extra texture.

## 2. Settings

Section `[Shaders]` in `files/settings-default.cfg`, shown in the settings window on the Lights sub-tab.

| Setting key | Default | Range | Effect |
|---|---|---|---|
| `global illumination` | `false` | bool | Master switch. When `false`, both strengths are forced to 0 at runtime. |
| `global illumination hemisphere strength` | `0.35` | 0 to 1 | Size of the sky/ground difference. 0 gives flat ambient light. |
| `global illumination shadow strength` | `0.5` | 0 to 1 | How much shadows reduce sun ambient light. 0 means ambient ignores shadows. |

The settings are declared in `components/settings/categories/shaders.hpp`. The two strengths are clamped to [0, 1] by a sanitizer in that file, and again in `LightManager::setGlobalIllumination`.

The settings window controls (layout `files/data/mygui/openmw_settings_window.layout`) bind to the settings by `SettingCategory`, `SettingName` and `SettingType`. No C++ widget code is needed for them. The Reset button resets all three settings (`apps/openmw/mwgui/settingswindow.cpp`). The settings window's default geometry comes from `[Windows]` in `files/settings-default.cfg` (`settings y = 0.05`, `settings h = 0.9`): the height was raised from `0.8` so the Lights tab controls are not clipped at 1024x768.

Localisation keys in `files/data/l10n/OMWEngine/en.yaml` and `ru.yaml`: `GlobalIllumination`, `GlobalIlluminationTooltip`, `GlobalIlluminationHemisphereStrength`, `GlobalIlluminationHemisphereStrengthValue`, `GlobalIlluminationHemisphereStrengthTooltip`, `GlobalIlluminationShadowStrength`, `GlobalIlluminationShadowStrengthValue`, `GlobalIlluminationShadowStrengthTooltip`.

## 3. Math

Let `n` be the view-space unit normal, `up` the view-space world up (+Z), `h` the hemisphere strength and `s` the shadow strength.

```
sky     = 0.5 * dot(n, up) + 0.5                  // 0 = facing down, 1 = facing up
hemi    = mix(1 - h, 1 + h, sky)                  // average over the sphere = 1.0
shadowF = mix(1, shadowing, s)                    // shadowing: 1 = lit, 0 = shadowed
ambient *= hemi * shadowF                         // sun ambient only
```

Why the average is 1.0: over the sphere of directions, `dot(n, up)` is uniformly distributed on [-1, 1], so `sky` is uniformly distributed on [0, 1], and the mean of `mix(1 - h, 1 + h, sky)` is 1.0.

With `h = 0` and `s = 0` both factors are exactly 1.0, so the image does not change.

## 4. Data flow

1. **Settings** are read in `RenderingManager` when the light manager is created (`apps/openmw/mwrender/renderingmanager.cpp`). Both strengths are passed as 0 when the master switch is off.
2. **Light manager** (`components/sceneutil/lightmanager.{hpp,cpp}`):
   - `LightSettings` carries the two strengths into the constructor.
   - `setGlobalIllumination(h, s)` stores them, clamped to [0, 1].
   - Three uniforms are added to the light manager's state set: `giUp`, `giHemisphereStrength`, `giShadowStrength`.
   - Every frame, `giUp` is set to the third row of the world-to-view matrix. That row is the view-space direction of world +Z. The two strengths are copied from the node.
3. **Settings changes at runtime.** `RenderingManager::processChangedSettings` (around the `Shaders` branch) calls `setGlobalIllumination` again when one of the three keys changes. The change takes effect without a restart.
4. **Shaders** (`files/shaders/lib/light/gi.glsl`) declare the uniforms and the two functions `giHemisphereFactor(viewNormal)` and `giShadowFactor(shadowing)`.

## 5. Where the code is called

| File | Use |
|---|---|
| `files/shaders/lib/core/lighting_fragment_impl.glsl` | `doLighting`: `ambientLight *= giHemisphereFactor(viewNormal) * giShadowFactor(shadowing);`. This is the per-pixel path with the shadow term. |
| `files/shaders/lib/core/lighting_vertex_impl.glsl` | `directionalLighting`: `ambientLight *= giHemisphereFactor(viewNormal);`. The vertex path has no shadow input, so only the hemisphere term applies. |
| `files/shaders/CMakeLists.txt` | Lists `lib/light/gi.glsl` as a shader file. |

Callers of `doLighting` (per-pixel): `compatibility/objects.frag`, `terrain.frag`, `groundcover.frag`, `bs/default.frag`. Callers of `directionalLighting` (vertex): `compatibility/objects.vert`, `terrain.vert`, `groundcover.vert`.

Point-light ambient is added after the GI step in the per-pixel path, and it is not touched in either path. The cell's ambient colour is part of the sun ambient term, so GI does change it.

## 6. Behaviour when the feature is off

- The master switch is `false` by default, so the shaders run the same operations with strengths 0. Both factors are 1.0, so the image is unchanged.
- The cost is still paid (a few operations per pixel, three uniforms per frame). Removing it would need a shader variant per setting; this is not done (see `docs/agents/REPORTS.md`, section 12).

## 7. Known limitations

- Checked in the game (2026-12-29): the shaders compile, the runtime switch changes the image, and the settings window works after the default settings-window height fix (Q1, Q2, Q8 resolved).
- The vertex path has no shadow term. Objects lit per vertex do not get shadowed ambient light (Q5).
- `giUp` assumes the view matrix has no scale. This holds for an ordinary camera. Check it in a rolled or pitched camera view (Q6).
- `giHemisphereFactor` requires a unit-length normal. All current callers pass one. A new caller must do the same.
- The sun ambient term only. This term carries the cell's ambient colour: `RenderingManager::updateAmbient` sets the sun light's ambient to `mAmbientColor`, plus the night-eye boost. GI therefore also scales the night-eye boost. Point-light ambient is added after the GI step and is not modified.

## 8. Performance

From the code, not measured. About ten arithmetic operations per pixel, no texture fetches, no passes, no loops, no branches. Measurement is open (Q15).

## 9. How to change it safely

- Change a default: edit `files/settings-default.cfg` and the default in `shaders.hpp` together. Keep the tooltips in both `en.yaml` and `ru.yaml` correct.
- Add a setting: declare it in `shaders.hpp`, add it to `settings-default.cfg`, add the layout control with `SettingCategory`/`SettingName`/`SettingType`, add the keys to both YAML files, add it to the reset list in `settingswindow.cpp`, and add its name to the `processChangedSettings` list in `renderingmanager.cpp`.
- Change the shading: edit `gi.glsl` only, and keep `giHemisphereFactor` averaging to 1.0 if you want brightness preserved.
- After any change, run `clang-format` on the C++ files (see `CODESTYLE.md`) and `python3 docs/agents/registers/generate.py` if files were added.

## 10. Files

- `components/settings/categories/shaders.hpp`
- `files/settings-default.cfg`
- `components/sceneutil/lightmanager.hpp`
- `components/sceneutil/lightmanager.cpp`
- `apps/openmw/mwrender/renderingmanager.cpp`
- `apps/openmw/mwgui/settingswindow.cpp`
- `files/data/mygui/openmw_settings_window.layout`
- `files/data/l10n/OMWEngine/en.yaml`
- `files/data/l10n/OMWEngine/ru.yaml`
- `files/shaders/lib/light/gi.glsl`
- `files/shaders/lib/core/lighting_fragment_impl.glsl`
- `files/shaders/lib/core/lighting_vertex_impl.glsl`
- `files/shaders/CMakeLists.txt`

## 11. Open questions

See `docs/agents/OPEN_QUESTIONS.md`: Q3 (default value), Q4 (strengths), Q5 (vertex shadow), Q6 (`giUp`), Q7 (clang-format), Q15 (cost). Q1 (game run), Q2 (settings window) and Q8 (shader compile) are resolved.
