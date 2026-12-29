# Shader packs: modes, format, loader, settings

Status: design, branch `AINO-render-init`. Part of the base for the render stack (`development-plan.md`, stages S1–S2b). Replaces `omwfx` (`custom-render-stack.md`, section 2.1). The look is defined by a pack, not by the engine (user decision, this stage).

## 1. Modes

The renderer runs in exactly one of three modes. The mode is a setting; switching it takes effect between frames (A8, `algorithms.md`).

| Mode | Id | What it is | Who maintains it |
|---|---|---|---|
| Vanilla | `none` | The engine's own minimal pipeline: forward lighting from the scene, no GI, no fog extras, no post chain. It reproduces the look of the original game as closely as the new renderer allows. | Engine |
| Built-in | `openmw-default` | Our shaders, packaged as a pack in the same format as third-party packs. | Project |
| Third-party | any other id | A pack in a directory the user installs. | Pack author |

Rules:
- `none` is always available. It is the fallback when a pack fails (section 6).
- `none` and `openmw-default` use the same loader and the same settings UI. The only difference is the content of the pack. `none` has no effects and no settings beyond the engine's own.
- The GL path (Q19) gets the same modes. A pack must declare which backend it supports (section 2.2).
- Packs do not replace the engine's game logic, UI or asset loading. They replace the look: lighting, sky, fog, post processing. Anything else is not a pack's job.

## 2. Pack format

A pack is a directory:

```
packs/<id>/
  pack.toml            manifest (text, required)
  shaders/             GLSL source files named in the manifest
  textures/            optional textures used by the pack (KTX2, see texture-compression.md)
  README.md            optional, for the user
```

### 2.1 Manifest (`pack.toml`)

Plain text, TOML. Sections:

```toml
[pack]
id = "openmw-default"
name = "OpenMW default"
version = "1.0.0"
api = 1                       # pack API version this pack targets
backends = ["vulkan", "gl43"] # backends the pack supports

[[pass]]
name = "sky"
vertex = "shaders/sky.vert"
fragment = "shaders/sky.frag"
reads = ["depth", "scene_color"]
writes = ["scene_color"]
scale = 1.0                   # resolution scale relative to the output

[[setting]]
key = "fog.density"
type = "float"                # bool | int | float | enum | colour
default = 0.02
min = 0.0
max = 0.2
step = 0.005
label = "Fog density"
group = "Fog"
restart = false               # true: the setting takes effect after a restart
```

Rules for the manifest:
- The file is the single source of truth for what the pack does. The loader reads nothing else to decide.
- `reads` and `writes` name engine resources (section 3). A pass that reads a resource no earlier pass writes, and that is not an engine resource, is an error.
- Every setting has a type, a default and a label. A setting without a default is an error.
- Unknown keys are an error (not ignored): a typo must be visible (Rule of Repair, `render-architecture.md`, section 0 principle 11 proposed in `references.md`).

### 2.2 Versioning

- `api` is the version of the pack interface. The engine accepts the same major version. A new major version is a new loader feature and must be listed here.
- A pack that does not list the running backend is not loaded; the reason is printed as `pack=<id> level=error reason=backend`.

## 3. Engine resources and uniforms

The pack gets only what the engine declares. Packs cannot reach into game objects (principle 6, `render-architecture.md`).

Engine resources (names are fixed in API 1):

| Name | Kind | Written by | Notes |
|---|---|---|---|
| `scene_color` | colour target | opaque and transparent passes | HDR |
| `depth` | depth | depth pre-pass | reversed-Z is decided in M2 |
| `gbuffer_normal` | colour | opaque pass | only if the pack asks for it |
| `shadow_map` | depth array | shadow pass | cascades |
| `output` | swapchain | final pass only | |
| `prev_frame` | colour | engine, after the frame | for temporal effects |

Uniform sets (names fixed in API 1): `frame` (time, frame index, jitter), `camera` (view, projection, position, near and far), `sun` (direction, colour, intensity), `world` (fog colour and distance from the game's weather and time of day), `lights` (cluster grid and light lists, from the renderer). A pack that uses a name not listed here is an error.

Settings reach the shader as uniforms named after the setting key, with `.` replaced by `_` (`fog.density` becomes `fog_density`).

## 4. Loader lifecycle

```
[ read pack.toml ]                       -> error: report line, go to section 6
        |
[ validate: keys, types, reads/writes ]  -> error: report every error, go to section 6
        |
[ check files exist ]                    -> error: report, go to section 6
        |
[ compile each shader with shaderc ]     -> cache hit: reuse; error: report file:line
        |                                   (cache key: source hash, defines, pack version, backend)
[ create pipelines (async) ]             -> the pack is shown as "compiling" until done
        |
[ activate between frames ]
        |
[ debug build only: watch files, repeat from the first step on change ]
```

Rules:
- Every check happens before the first frame that uses the pack (`algorithms.md`, A6).
- The same checks run offline in `packcheck` (`performance-and-tools.md`, B2). A pack is valid if `packcheck <dir>` exits 0.
- Pipelines are created asynchronously (`references.md`, section 4). The old pack stays active until the new one is ready.

## 5. Settings interface

The pilot for the new UI is the settings window (Q30, `css-ui.md`). Packs add one tab, generated from the manifest.

- The tab is a list of groups (`group` in the manifest). Each setting becomes one control: bool becomes a checkbox, int and float a slider with a numeric field, enum a drop-down, colour a colour field.
- The tab is generated from the manifest, not written by hand for each pack. The controller maps types to controls; the appearance comes from CSS (`css-ui.md`).
- Changing a setting marks it changed (A8). A setting with `restart = true` says so in the control.
- A pack can be selected in the same tab: a drop-down of the packs found in `packs/`, with `none` first.
- A pack that failed to load shows its error in the tab (the message from section 6), not only in the log.

## 6. Failure

- A pack that fails any step of section 4 is not activated. The engine falls back to `none`, shows a notice in the settings window, and writes one line: `pack=<id> level=error stage=<step> message=<text>`.
- The engine does not start with a broken pack silently. The notice stays until the user selects another pack or fixes the pack and reloads it.
- A runtime GPU error (pipeline or device lost) is reported as an error and falls back to `none` for the rest of the session.

This follows the Rule of Repair (`references.md`, section 5): fail noisily, and keep the game running.

## 7. Security

- Packs are GLSL and text. There is no native code, no scripting, no file access beyond the pack directory.
- A pack cannot write outside the render targets it declares.
- The loader reads files from the pack directory only (no `..` paths).

## 8. What is not in API 1

- Compute passes (need a second round of design, after M3).
- Ray tracing.
- Pack-defined engine resources.
- Hot reload in release builds.
- Pack-to-pack dependencies.

## 9. Relation to other documents

- `render-architecture.md`, 2.4: the pack layer is described there in outline; this document is the detail.
- `custom-render-stack.md`, section 3.1: the Iris analogue. The "Photon-like" look is the content of `openmw-default`, not of the engine.
- `texture-compression.md`: pack textures use the same KTX2 format as the game's textures.
- `performance-and-tools.md`: the quality presets of `performance-audit.md` are settings of the default pack.

## 10. Open points

- The exact list of engine resources in API 1 is fixed at the end of S2b, when the first pack has been written against it.
- Whether a pack can declare a fallback pass for a backend it does not support (for example GL without bindless) is decided with the first pack.
