# Functional decomposition: down to the function

Status: design, branch `AINO-render-init`. Stage 0 deliverable. Atomic unit: one function. Every function of the planned system is listed once, with its module, its stage, its inputs and outputs, its failure cases and the level at which it is tested (L1, L2, L3 as in `development-plan.md`, section 3).

Signatures are proposals. They become final when the module's stage starts; a change is recorded here.

## 0. Conventions

- **ID:** `<module>.<n>`. IDs are not reused. A removed function keeps its ID with status `removed`.
- **Stage:** the stage in `development-plan.md`, section 1 (S1 to S8, S2a to S2c).
- **Status:** `designed` (not written), `exists` (already in the repo), `removed`.
- **Errors:** every function returns `Result<T>` (C++) or raises a message with `file:line` (Python tools). Exit codes for tools follow `performance-and-tools.md`, B1.
- **Pure:** a function that has no side effects and no GPU dependency is marked `pure`. These are the L1 tests.
- Units: sizes in bytes, time in milliseconds, angles in radians, positions in world units (1 unit = 1 cm in Morrowind).

## 1. Modules and stages

| Module | Stage | Language | Functions |
|---|---|---|---|
| `rhi` | S1 | C++ | 22 |
| `framegraph` | S1 | C++ | 9 |
| `renderer` | S2–S4 | C++ | 14 |
| `nifrender` | S2 | C++ | 6 |
| `sceneinput` | S2 | C++ | 5 |
| `uirender` | S6 | C++ | 6 |
| `ui-litehtml` (controller and settings window) | S6 | C++ | 7 |
| `textatlas` (FreeType glyph atlas) | S6 | C++ | 5 |
| `shaderc` | S2b | C++ (glslang) | 4 |
| `packcheck` | S2b | Python | 7 |
| `shaderpack` (loader) | S2b | C++ | 9 |
| `packsettings` (settings tab from manifest) | S2b | C++ | 4 |
| `texcomp` | S2a | C | 5 |
| `ktx2` (writer and reader) | S2a | Python (writer), C++ (reader) | 7 |
| `texconv` | exists, extended in S2a | Python | 17 (see 2.15) |
| `ntc` (debug path) | S2a / debug | C++ | 5 |
| `engine-glue` (`openmw`) | S1–S7 | C++ | 6 |

Total: 138 functions (IDs), of which 13 exist already. Functions marked `exists` are counted once.

## 2. Modules

### 2.1 `rhi` (S1)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| rhi.1 | `Device createDevice(DeviceDesc)` | validation flag, headless flag | `Result<Device>` | no Vulkan 1.2; no descriptor indexing; no driver | L2 |
| rhi.2 | `void destroyDevice(Device&)` | device | none | device busy | L2 |
| rhi.3 | `Result<DeviceInfo> queryDevice(Device&)` | device | name, vendor id, driver version, Vulkan version, feature flags | none | L2 |
| rhi.4 | `bool supportsFeature(DeviceInfo, Feature)` | info, feature enum | yes or no | none | pure |
| rhi.5 | `Result<Swapchain> createSwapchain(Device&, SwapchainDesc)` | device, SDL window handle, size, vsync | swapchain | surface lost; size zero | L2 |
| rhi.6 | `Result<void> resizeSwapchain(Swapchain&, w, h)` | swapchain, size | none | size zero | L2 |
| rhi.7 | `Result<Image> acquireImage(Swapchain&, Semaphore)` | swapchain, semaphore | image index | out of date | L2 |
| rhi.8 | `Result<void> present(Swapchain&, Queue&, image)` | swapchain, queue, image | none | out of date | L2 |
| rhi.9 | `Result<Buffer> createBuffer(Device&, BufferDesc)` | device, size, usage, host visible | buffer | out of memory | L2 |
| rhi.10 | `Result<Image> createImage(Device&, ImageDesc)` | device, size, format, mips, usage | image | unsupported format | L2 |
| rhi.11 | `Result<Sampler> createSampler(Device&, SamplerDesc)` | device, filter, address mode, anisotropy | sampler | anisotropy above limit | L2 |
| rhi.12 | `Result<Pipeline> createPipeline(Device&, PipelineDesc, PipelineCache&)` | device, shaders (SPIR-V), state, cache | pipeline | shader interface mismatch | L2 |
| rhi.13 | `Result<void> loadPipelineCache(PipelineCache&, path)` | cache, file | none | file corrupt (rebuilt, warning) | L2 |
| rhi.14 | `Result<void> savePipelineCache(PipelineCache&, path)` | cache, file | none | disk full | L2 |
| rhi.15 | `Result<CommandBuffer> beginCommands(Device&, FrameIndex)` | device, frame index | command buffer | none | L2 |
| rhi.16 | `Result<void> submit(Queue&, CommandBuffer&, waits, signals, Fence)` | queue, command buffer, sync | none | device lost | L2 |
| rhi.17 | `void waitIdle(Device&)` | device | none | none | L2 |
| rhi.18 | `Result<void> setBindlessTexture(Device&, slot, Image, Sampler)` | device, slot, image, sampler | none | slot out of range | L2 |
| rhi.19 | `uint32_t allocateBindlessSlot(Device&)` | device | slot index | table full | pure (free-list) |
| rhi.20 | `void freeBindlessSlot(Device&, slot)` | device, slot | none | double free (error) | pure |
| rhi.21 | `Result<void> stageUpload(Device&, Buffer dst, data, size, offset)` | device, target, data | none | staging full (waits) | L2 |
| rhi.22 | `void reportValidation(Device&, sink)` | validation messages | none | none | L2 |

Note: `rhi.19` and `rhi.20` (slot free-list) are pure and tested in L1.

### 2.2 `framegraph` (S1)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| fg.1 | `Resource Graph::createTransient(ImageDesc, name)` | desc, name | resource handle | duplicate name | pure |
| fg.2 | `Resource Graph::importImage(Image, name, initialState, finalState)` | external image | resource handle | none | pure |
| fg.3 | `Pass& Graph::addPass(PassDesc)` | name, reads, writes | pass handle | duplicate name | pure |
| fg.4 | `std::vector<PassId> pruneUnused(Graph&)` | graph | pruned pass list (logged) | none | pure |
| fg.5 | `Result<std::vector<PassId>> topoSort(Graph&)` | graph | order | cycle, names reported | pure |
| fg.6 | `Lifetimes computeLifetimes(Graph&, order)` | graph, order | first and last use per transient | none | pure |
| fg.7 | `Result<AliasPlan> planAliasing(Lifetimes, desc list)` | lifetimes, descs | memory slot per resource | none | pure |
| fg.8 | `Barriers computeBarriers(Graph&, order)` | graph, order | barrier list per pass | unknown state | pure |
| fg.9 | `Result<void> execute(Graph&, CommandBuffer&, Rhi&)` | graph, command buffer, rhi | none | pass error stops the frame | L2 |

Functions fg.4 to fg.8 are pure; they are the core of the L1 tests.

### 2.3 `renderer` (S2–S4)

| ID | Function | Inputs | Output | Failure cases | Level | Stage |
|---|---|---|---|---|---|---|
| rend.1 | `Result<Renderer> create(Rhi&, RendererDesc)` | device, desc | renderer | none | L2 | S2 |
| rend.2 | `void cullFrustum(Frustum, span<RenderItem>, out visible)` | frustum, items | visible indices | none | pure | S2 |
| rend.3 | `Frustum extractFrustum(Mat4 viewProj)` | matrix | six planes | singular matrix | pure | S2 |
| rend.4 | `void sortOpaque(span<Key>)` | keys (pipeline, material, depth) | sorted | none | pure | S2 |
| rend.5 | `void sortTransparent(span<Key>)` | keys (depth) | back to front | none | pure | S2 |
| rend.6 | `std::vector<Batch> makeBatches(span<Key>)` | sorted keys | batches | none | pure | S2 |
| rend.7 | `DrawList buildDrawList(span<Batch>)` | batches | draw calls | none | pure | S2 |
| rend.8 | `Result<void> recordDepthPrepass(...)` | draw list, command buffer | none | none | L2 | S3 |
| rend.9 | `Result<void> recordOpaque(...)` | draw list, command buffer, lights | none | none | L2 | S3 |
| rend.10 | `LodLevel selectLod(LodState&, ChunkBounds, Camera, LodParams)` | chunk, camera, params, previous level | level (A2 in `algorithms.md`) | none | pure | S3 |
| rend.11 | `float errorPixels(float geometricError, float distance, float viewportHeight, float fov)` | error, distance, height, fov | pixels | distance zero (returns max) | pure | S3 |
| rend.12 | `Result<ClusterGrid> buildClusters(Camera, LightList)` | camera, lights | cluster grid | none | L2 | S4 |
| rend.13 | `Result<void> assignLights(ClusterGrid&, lights)` | grid, lights | per-cluster light lists | too many lights per cluster (clipped, warned) | L2 | S4 |
| rend.14 | `Result<void> recordShadowCascades(...)` | sun, camera, items | cascade maps | none | L2 | S4 |

### 2.4 `nifrender` (S2)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| nif.1 | `Result<NifFile> readNif(vfs::Path)` | path | parsed NIF (reuses the `nif` parser) | not found; bad version | L2 |
| nif.2 | `Result<std::vector<MeshData>> extractMeshes(NifFile)` | NIF | vertices, indices per shape | unsupported shape type (skipped, warned) | pure |
| nif.3 | `Result<std::vector<MaterialDesc>> extractMaterials(NifFile)` | NIF | material parameters (alpha, texture slots) | missing texture slot | pure |
| nif.4 | `Result<RenderMesh> uploadMesh(Rhi&, MeshData)` | device, mesh data | GPU buffers | out of memory | L2 |
| nif.5 | `Result<Material> bindMaterial(Rhi&, MaterialDesc, TextureCache&)` | device, desc, cache | material with bindless slots | texture missing (default texture used, warned) | L2 |
| nif.6 | `Result<LoadedModel> loadModel(vfs::Path, Rhi&, TextureCache&)` | path, device, cache | model (meshes, materials, skeleton) | any step | L3 |

### 2.5 `sceneinput` (S2)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| sin.1 | `void collectCellItems(const MWWorld::CellStore&, out vector<RenderItem>)` | cell | items | none | L3 |
| sin.2 | `void collectActorItems(const MWWorld::Ptr&, out vector<RenderItem>)` | actor | items (skeleton posed) | no skeleton | L3 |
| sin.3 | `void collectLights(const MWWorld::CellStore&, out vector<Light>)` | cell | lights | none | L3 |
| sin.4 | `CameraState readCamera(const MWRender::Camera&)` | camera | view, projection, position | none | L3 |
| sin.5 | `SceneFrame buildFrame(sin.1..sin.4 output)` | items, lights, camera | frame (plain arrays) | none | pure |

Functions sin.1 to sin.4 touch game objects; they are tested in L3 only. sin.5 is pure.

### 2.6 `uirender` (S6)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| ui.1 | `void beginBatch(Batch&)` | batch | none | none | pure |
| ui.2 | `void pushQuad(Batch&, Quad)` | quad | none | none | pure |
| ui.3 | `void pushClip(Batch&, Clip)` / `popClip` | clip | none | unbalanced pop | pure |
| ui.4 | `Result<void> flushBatch(Batch&, Rhi&, CommandBuffer&)` | batch | GPU draw | texture slot missing | L2 |
| ui.5 | `void boxToQuads(const litehtml::position&, Style, out Batch&)` | litehtml box | quads for borders and background | none | pure |
| ui.6 | `void textRunToQuads(TextRun, TextAtlas&, out Batch&)` | text run | glyph quads | atlas miss (rasterized then retried) | pure (given atlas) |

### 2.7 `ui-litehtml` (controller and settings window) (S6)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| uic.1 | `Result<Document> loadWindow(path, ctx)` | `files/ui/<name>.html`, master CSS | litehtml document | parse error (reported with line) | L2 |
| uic.2 | `void bindSettings(Document&, SettingsModel)` | document, settings values | updated text and attributes | unknown id | L2 |
| uic.3 | `bool renderIfDirty(Document&, width)` | document, width | true if re-rendered | none | L2 |
| uic.4 | `void drawWindow(Document&, Batch&)` | document | calls `document_container` (ui.5, ui.6) | none | L2 |
| uic.5 | `bool onMouse(Document&, MouseEvent, redraw)` | document, event | redraw flag (calls litehtml `on_*`) | none | L2 |
| uic.6 | `void applySettingsChange(Setting, Value)` | key, value | writes settings store (A8) | key unknown | L3 |
| uic.7 | `void onWindowClose(Window&)` | window | settings saved | save error | L3 |

### 2.8 `textatlas` (FreeType glyph atlas) (S6)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| ta.1 | `Result<Glyph> rasterize(FT_Face, codepoint, size)` | face, code point, size | bitmap and metrics | glyph missing (fallback glyph) | L1 (with a font file in testdata) |
| ta.2 | `Rect packShelf(Atlas&, w, h)` | atlas, size | rectangle or none | atlas full | pure |
| ta.3 | `Result<void> addPage(Atlas&)` | atlas | new page | GPU out of memory | L2 |
| ta.4 | `Result<Glyph> getGlyph(Atlas&, FT_Face, codepoint, size)` | atlas, face, code point, size | cached or new glyph | none | L2 |
| ta.5 | `float measure(Atlas&, string, size)` | text | width in pixels (same as layout) | none | pure (given atlas metrics) |

### 2.9 `shaderc` (S2b)

Command-line tool. One file in, one file out (`performance-and-tools.md`, B2).

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| sc.1 | `Result<Source> loadSource(path)` | file | text | not found | L1 |
| sc.2 | `Result<Source> applyDefines(Source, defines)` | source, `-D` list | source with defines | malformed define | pure |
| sc.3 | `Result<Spirv> compile(Source, Stage, glslang opts)` | source, stage | SPIR-V | compile error (file:line) | L1 |
| sc.4 | `Result<void> writeSpirv(Spirv, path)` | SPIR-V, path | file | disk | L1 |

Cache key (used by `shaderpack.7`): hash of source, defines, pack version, backend. Not a function of `shaderc` itself.

### 2.10 `packcheck` (S2b)

Python command-line tool. Output: `file:line: message`, exit 0 or 1.

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| pc.1 | `Manifest parseManifest(path)` | `pack.toml` | manifest dict | TOML syntax error with line | L1 |
| pc.2 | `list checkKeys(Manifest)` | manifest | errors for unknown keys | unknown key (error) | L1 |
| pc.3 | `list checkTypes(Manifest)` | manifest | errors for setting types and missing defaults | missing default (error) | L1 |
| pc.4 | `list checkFiles(Manifest, dir)` | manifest, directory | errors for missing shader files, `..` paths | missing file | L1 |
| pc.5 | `list checkResources(Manifest)` | manifest | errors for reads with no earlier writer, unknown engine names | cycle or unknown name | L1 |
| pc.6 | `list checkUniforms(Manifest, dir)` | manifest, shader files | errors for uniform names not in API 1 | unknown name | L1 |
| pc.7 | `int main(argv)` | pack directory | exit code | usage error (2) | L1 |

### 2.11 `shaderpack` (loader) (S2b)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| sp.1 | `Result<Manifest> readManifest(dir)` | pack directory | manifest | as pc.1 | L2 |
| sp.2 | `Result<void> validate(Manifest, dir)` | manifest | none | as pc.2 to pc.6 (shared code with `packcheck`) | L1 |
| sp.3 | `Result<Pack> compileShaders(Pack, shaderc, cache)` | pack, compiler, cache | SPIR-V per pass | compile error | L2 |
| sp.4 | `Result<Pipelines> createPipelines(Pack, Rhi&, async)` | pack, device | pipelines | as rhi.12 | L2 |
| sp.5 | `Result<void> activate(PackRegistry&, Pack, Pipelines)` | registry, pack | new active pack | none | L2 |
| sp.6 | `void reportError(PackRegistry&, id, stage, message)` | error | log line `pack=<id> level=error stage=<s> message=<m>` and UI notice | none | L2 |
| sp.7 | `std::string cacheKey(Pass, defines, packVersion, backend)` | inputs | hash | none | pure |
| sp.8 | `Result<void> fallbackToNone(PackRegistry&)` | registry | `none` active | none (none always loads) | L2 |
| sp.9 | `Result<void> watchFiles(Pack, callback)` | pack | debug builds only | none | L2 (debug) |

### 2.12 `packsettings` (S2b, pilot in S6)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| ps.1 | `std::vector<SettingDesc> settingsFor(Manifest)` | manifest | setting descriptions | none | pure |
| ps.2 | `ControlKind controlFor(SettingType)` | type | checkbox, slider, drop-down, colour | none | pure |
| ps.3 | `Value clampValue(SettingDesc, Value)` | desc, value | value in range | out of range (clamped, logged) | pure |
| ps.4 | `void renderSettingsTab(Document&, vector<SettingDesc>)` | document, descriptions | generated controls | none | L2 |

### 2.13 `texcomp` (S2a, C)

Native command-line tool. Input: raw RGBA8 with header on stdin. Output: BCn blocks on stdout.

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| tc.1 | `int readHeader(FILE*, Header*)` | stdin | width, height, format | bad header | L1 |
| tc.2 | `void encodeBc7(const uint8_t* rgba, w, h, quality, out)` | pixels, quality | BC7 blocks (wraps bc7e) | none | L1 |
| tc.3 | `void encodeBc5(...)` | pixels | BC5 blocks | none | L1 |
| tc.4 | `void encodeBc4(...)` | pixels | BC4 blocks | none | L1 |
| tc.5 | `int main(argc, argv)` | format, quality flags | exit code | unknown format (2) | L1 |

### 2.14 `ktx2` (S2a)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| kx.1 | `bytes header(vkFormat, w, h, levels)` | format, size, levels | 80-byte header | unsupported format | L1 |
| kx.2 | `list levelIndex(level sizes, header_end)` | sizes | offsets and lengths, smallest first | none | L1 |
| kx.3 | `bytes mipChain(image, format)` | base image | all levels (box filter; linear light for colour) | non-power-of-two (handled) | L1 |
| kx.4 | `void write(path, format, levels, blocks)` | file | file on disk | disk | L1 |
| kx.5 | `Result<KtxInfo> read(path)` | file | header, levels | bad identifier | L1 |
| kx.6 | `bool isBc(format)` | format | yes or no | none | pure |
| kx.7 | `int levelCount(w, h)` | size | number of levels to 4×4 | none | pure |

Checks in L1: `kx.5` reads back what `kx.4` writes (round trip).

### 2.15 `texconv` (exists; S2a extends it)

| ID | Function | Status | Notes |
|---|---|---|---|
| tx.1 | `class Report` | exists | collects `level: material: message` |
| tx.2 | `index_sources(directory)` | exists | lowercase stem index |
| tx.3 | `read_map(path)` | exists | mapping file |
| tx.4 | `find_slots(material, sources, by_name, mapping)` | exists | role to file |
| tx.5 | `load_rgba(path)` | exists | image as RGBA |
| tx.6 | `fit(image, size)` | exists | resize to size |
| tx.7 | `clamp_size(size, max_size)` | exists | downscale rule |
| tx.8 | `build_material(...)` | exists | derives roles (roughness from gloss, AO from dark, etc.) |
| tx.9 | `toml_string(value)` | exists | TOML escaping |
| tx.10 | `write_manifest(...)` | exists | `material.toml` |
| tx.11 | `material_names(sources)` | exists | material list |
| tx.12 | `convert(in_dir, out_dir, map_path, max_size, dry_run)` | exists | top level |
| tx.13 | `main(argv)` | exists | CLI |
| tx.14 | `write_role_file(role, image, target, format)` | S2a | PNG (raw) or KTX2 via `ktx2` |
| tx.15 | `plan_formats(role, quality)` | S2a | BC7, BC5 or BC4 per role (`texture-compression.md`, section 2) |
| tx.16 | `run_texcomp(image, format, quality)` | S2a | calls `texcomp` by pipe; error on exit code 1 |
| tx.17 | `ntc_gate(device_info, force)` | S2a | RTX 30+ check; `--force` bypass with warning (texture-compression 3a) |

Existing tests: `test_texconv.py`, 17 tests, pass (16 at commit `a8c3227e45`, plus one regression test).

### 2.16 `ntc` (debug path) (S2a and debug)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| ntc.1 | `bool debugAllowed(BuildConfig, Settings)` | build type, `texture.ntc_debug` | true only in debug builds | release build: always false | pure |
| ntc.2 | `Result<NtcSet> loadNtc(path, Rhi&)` | path, device | NTC data | library refuses | L2 |
| ntc.3 | `Result<Bcn> transcodeToBcn(NtcSet, Rhi&)` | NTC data | BCn images (Inference on Load) | Vulkan 1.3 missing | L2 |
| ntc.4 | `bool useNtc(DeviceInfo, Settings)` | device, settings | true if gate passes or debug allowed | none | pure |
| ntc.5 | `void logNtcUse(material, device)` | material, device | line `ntc=debug material=<id> gpu=… driver=…` | none | L2 |

### 2.17 `engine-glue` (`openmw`) (S1–S7)

| ID | Function | Inputs | Output | Failure cases | Level |
|---|---|---|---|---|---|
| eg.1 | `int main(argc, argv)` (renderer selection by setting) | arguments | exit code | none | L3 |
| eg.2 | `void frameLoop(RenderState&)` | state | one frame (A1 in `algorithms.md`) | device lost | L3 |
| eg.3 | `void buildSceneFrame(RenderState&)` | state | scene frame (calls sin.1–sin.5) | none | L3 |
| eg.4 | `void logFrame(FrameStats)` | stats | record line (`frame=… cpu_ms=…`) | none | L3 |
| eg.5 | `void applyChangedSettings(SettingsDiff)` | diff | between frames (A8) | restart needed (message) | L3 |
| eg.6 | `void shutdown(RenderState&)` | state | ordered teardown | none | L3 |

## 3. Traceability: algorithms to functions

| Algorithm (`algorithms.md`) | Functions |
|---|---|
| A1 frame loop | eg.2, eg.3, rend.10, rend.2, rend.4–rend.7, rend.8, rend.9, fg.4–fg.9, ui.4, rhi.7, rhi.8, rhi.16 |
| A2 LOD selection | rend.10, rend.11 |
| A3 streaming | nif.1, nif.2, nif.4, rhi.21 (budget logic in renderer, not listed separately; to be added in S3) |
| A4 frame graph | fg.1–fg.9 |
| A5 sorting and batching | rend.4–rend.7 |
| A6 shader pack loading | sp.1–sp.9, sc.1–sc.4, pc.1–pc.7 |
| A7 UI | uic.1–uic.7, ui.1–ui.6, ta.1–ta.5 |
| A8 settings propagation | uic.6, eg.5, ps.3 |
| A9 texture conversion | tx.1–tx.17, kx.1–kx.7, tc.1–tc.5 |

## 4. Gaps this decomposition shows

These are missing functions. They are listed so that no one assumes they exist.

1. **Streaming budget (A3).** No function for the per-frame upload budget and the request queue. Add in S3: `enqueueRequest`, `drainQueue(budget)`, `unloadUnused(frameIndex)`.
2. **Mesh cache and texture cache.** `nif.5` uses a `TextureCache`, but its functions are not listed. Add in S2: `getTexture`, `evict`, `memoryUsed`.
3. **Shader cache.** `sp.7` gives the key; the read and write functions for the cache are not listed. Add in S2b: `cacheLookup`, `cacheStore`.
4. **Frame statistics.** `eg.4` writes a line; the timers that fill `FrameStats` are not listed. Add in S1 with the first frame: `beginSection`, `endSection`.
5. **Depth pre-pass and culling compute (M6).** Listed as passes in the audit, but the GPU culling functions are not yet designed.
6. **Settings store.** `uic.6` and `eg.5` use it; the store itself (`get`, `set`, `diff`) is in the existing settings component and is not listed here.

## 5. Counts

| Status | Functions |
|---|---|
| `exists` (texconv, tx.1 to tx.13) | 13 |
| `designed` | 125 |
| `removed` | 0 |

## 6. Open points

- Signatures for `rhi` and `renderer` are placeholders; the final shape comes with S1 and S2.
- Whether `shaderc` is a separate executable or a library call from `shaderpack` is decided in S2b. This table assumes a separate executable (Unix composition, `performance-and-tools.md`, B1).
- The `texcomp` encoder wrap (tc.2) depends on the bc7e build; its license terms are in `verification.md`.
