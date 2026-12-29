# Verification of decisions and claims

Status: review, branch `AINO-render-init`. Date of review: this stage. Each claim is checked against a published source where one exists. Status values:

- **Confirmed**: the source says the same.
- **Corrected**: the document said something else; it has been fixed.
- **Partly**: the source supports part of the claim; the rest is open.
- **Not checked**: no source found yet. It stays marked in the document it belongs to.
- **Design**: a decision or target, not a fact. It cannot be verified by a source; it is checked by measurement.

## 1. Graphics API and hardware

| Claim | Where | Status | Source |
|---|---|---|---|
| Descriptor indexing (bindless) is core in Vulkan 1.2 and needs non-uniform index marking | render-architecture 2.3, Q21, Q36 | Confirmed | [1], [2] |
| GL bindless textures are an extension (`ARB_bindless_texture`), not core | render-architecture 2.3, references 1 | Confirmed | [3], [4] |
| Multi-draw indirect is core in GL 4.3 | render-architecture 2.3, references 4 | Confirmed | [5], [6] |
| Vulkan `textureCompressionBC` requires sampling for BC1–BC7 incl. sRGB variants | texture-compression 1 | Confirmed | [7] |
| GTX 1660: OpenGL 4.6 | performance-and-tools (reference GPU), Q16 | Confirmed | [8] |
| GTX 1660: compute capability 7.5, no RT and no Tensor cores | texture-compression 3a | Confirmed | [9], [10] |
| GTX 1660 Vulkan 1.3 support is listed but experimental on Turing | performance-and-tools, references 7, Q36 | Confirmed | [11] |
| RTX 30 consumer GPUs (3050 to 3090 Ti) are compute capability 8.6 | texture-compression 3a (NTC gate) | Confirmed | [9] |
| Vulkan 1.3 needed for the NTC SDK path | texture-compression 3a | Confirmed (corrected: added to the gate) | [12] |

## 2. Texture compression

| Claim | Where | Status | Source |
|---|---|---|---|
| BC4 block is 8 bytes (0.5 byte per texel); BC5 and BC7 are 16 bytes (1 byte per texel) | texture-compression 2, performance-audit | Confirmed | [13], [14] |
| BC5 is for two-channel normal maps; BC4 for one channel | texture-compression 2 | Confirmed | [13] |
| bc7e is Apache 2.0 and the best BC7 encoder in the bc7enc family | texture-compression 1, 4 | Confirmed | [15], [16] |
| bc7enc is MIT or public domain | texture-compression 1 | Confirmed | [16] |
| KTX2 is the Khronos container: 12-byte identifier, VkFormat in header, level index, little-endian | texture-compression 3 | Confirmed | [17], [18] |
| KTX2 supports Zstandard and ZLIB supercompression; we use none in API 1 | texture-compression 3, 7 | Confirmed | [17] |
| NTC SDK, Inference on Load: minimum Shader Model 6 (GTX 1000 validated), Turing recommended | texture-compression 1 | Corrected (the earlier text said NTC's minimum is RTX 20; that is the compression minimum, not the load minimum) | [12] |
| NTC compression minimum is Turing (RTX 20) | texture-compression 1, 3a | Confirmed | [12] |
| NTC SDK latest release listed is v0.10.1 beta | texture-compression 1 | Corrected (the earlier text said 0.9.2) | [19] |
| Inference on Sample costs 0.5–0.85 ms at 1080p to 1440p on RTX 40- and 50-class GPUs | texture-compression 1 | Confirmed (independent benchmark; NVIDIA's own figures are not fetched) | [20] |
| NTC saves disk and transfer, not VRAM, in Inference on Load | texture-compression 6, 3a | Confirmed (by mode description) | [20], [21] |
| Mip chain adds about one third of the base size | texture-compression 2, performance-audit | Design (arithmetic: sum of 1/4^n) | — |
| Size estimates in the audit and the compression doc (16 MiB uncompressed, 2–3 MiB compressed per 512² material) | performance-audit 4, texture-compression 2 | Design (arithmetic from the block sizes above; not measured on real Morrowind textures) | — |
| Vulkan BC support is per GPU; coverage database gpuinfo lists it | texture-compression 1 | Partly (the database exists; the coverage per card is to check in S2a) | [22] |
| BPTC (BC7) core in GL 4.2; RGTC (BC4, BC5) core in GL 3.0 | texture-compression 1 | Not checked (from memory) | — |

## 3. Engines and libraries

| Claim | Where | Status | Source |
|---|---|---|---|
| litehtml: `document::createFromString(html, container)`, `render(max_width)`, `draw(hdc, x, y, clip)` | algorithms A7, css-ui | Confirmed (the master CSS is a default argument) | [23] |
| litehtml mouse input: `on_mouse_over`, `on_lbutton_down`, `on_lbutton_up`, `on_lbutton_double_click`, `on_mouse_leave`, each returns bool and calls `redraw_box` | algorithms A7 | Corrected (the earlier text used `findElementAt`, which does not exist) | [23] |
| litehtml has no drawing or font library; the app implements `document_container` | css-ui 2 | Confirmed | [24] |
| litehtml license is BSD-3 | css-ui 2 | Not checked (the license file was not opened) | — |
| litehtml has no text input, focus rings or drag (must be written in C++) | css-ui 6 | Not checked against the docs; kept as our assumption | — |
| MyGUI 3.5.2 has a Vulkan platform | render-architecture 5 (risk) | Confirmed (corrected: the risk is now closed, since MyGUI is replaced; OpenMW builds against 3.4.3) | [25] |
| Dear ImGui has OSG and Vulkan backends | — (not used; considered and not chosen) | Confirmed; not part of the design | [26] |
| Voxy: distant terrain shares the game device on Vulkan; CPU meshes on Mac OpenGL 4.1; shadows from saved terrain; transitions adjust foliage, water and lighting | references 6 | Confirmed | [27] |
| Frame graph: declared reads and writes, pass pruning, transient aliasing, barriers from declarations | algorithms A4, references 2 | Confirmed (secondary sources; the Frostbite slides were not fetched) | [28], [29], [30] |
| The 40–50% transient VRAM saving from aliasing | references 2 | Partly (one blog cites it; not measured by us) | [29] |
| Clustered shading: cluster assignment, light lists, depth pre-pass for clustered forward | render-architecture 2.3, algorithms A1, references 3 | Confirmed | [31], [32] |
| NVIDIA practice: fewer submits, fewer pipeline binds, pipeline cache, specialization constants | performance-and-tools A3, references 4 | Confirmed | [33] |
| Unix rules (modularity, silence, repair and others) | render-architecture 0, references 5 | Confirmed | [34], [35] |

## 4. Our own numbers (design, to be measured)

| Claim | Where | Status |
|---|---|---|
| 120 FPS = 8.33 ms per frame | performance-and-tools A1 | Design (arithmetic) |
| GPU rows sum to 7.5 ms against a 7.0 ms target | performance-and-tools A1 | Design (arithmetic on our own rows) |
| CPU render 2.5 ms; CPU game 5.0 ms | performance-and-tools A1 | Design (target; not measured; no source) |
| VRAM target 3.5 GiB of 6 GB on GTX 1660 | performance-and-tools A2 | Design (arithmetic on the card's VRAM) |
| Current viewing distance 7168 | render-architecture 2.8 | Confirmed in the repo (`files/settings-default.cfg`) |
| Full-scene copy about 1 MB per frame at 10,000 items | performance-audit 5 | Design (arithmetic) |

## 5. Corrections made in this review

1. NTC minimum: the earlier text said "RTX 20 series". The SDK says Turing for compression and Shader Model 6 for Inference on Load. The gate (RTX 30+) is the user's decision and stays.
2. NTC needs Vulkan 1.3 in the SDK. The gate now requires it (Vulkan 1.2 is the engine minimum, so NTC is an extra requirement).
3. NTC SDK version: 0.10.1 beta, not 0.9.2.
4. litehtml mouse API: `on_*` functions, not `findElementAt`.
5. MyGUI Vulkan risk: closed (MyGUI is replaced, and 3.5.2 has a Vulkan platform, which OpenMW does not build against).
6. `render-architecture.md` still described MyGUI options after Q22 was resolved. Updated.
7. `texture-compression.md` said the Vulkan spec guarantees BC coverage on NVIDIA. It guarantees BC sampling only when the feature is on. Updated.

## 6. Not checked yet

- BPTC and RGTC core versions in GL (texture-compression 1).
- litehtml BSD-3 license and missing text input features.
- Frostbite slides (only secondary blogs were read).
- NVIDIA's own NTC benchmark figures (only third-party reviews).
- Vulkan BC coverage per GPU (gpuinfo).
- All performance targets (design; measured in S3 and later).

## 7. Sources

1. https://www.khronos.org/registry/vulkan/specs/1.2-extensions/man/html/VK_EXT_descriptor_indexing.html
2. https://www.vincentparizet.com/blog/posts/vulkan_bindless_descriptors/
3. https://www.khronos.org/opengl/wiki/Bindless_Texture
4. https://developer.download.nvidia.com/opengl/specs/GL_ARB_bindless_texture.txt
5. https://www.khronos.org/opengl/wiki/Indirect_Drawing
6. https://www.khronos.org/news/press/khronos-releases-opengl-4.3-specification-with-major-enhancements
7. https://docs.vulkan.org/refpages/latest/refpages/source/VkPhysicalDeviceFeatures.html
8. https://www.filehorse.com/download-nvidia-opengl-driver/ (NVIDIA OpenGL 4.6 list, including GTX 1660)
9. https://developer.nvidia.com/cuda/gpus
10. https://gpu101.com/nvidia-geforce-gtx-1660-turing-without-ray-tracing/
11. https://drivers.windows10download.com/w10-nvidia-geforce-graphics-vulkan-1-3-driver-553-19-beta-64-bit-sdvvg
12. https://github.com/NVIDIA-RTX/RTXNTC
13. https://www.khronos.org/opengl/wiki/Bindless_Texture (block sizes) and https://deepwiki.com/microsoft/DirectXTex/5-block-compression (BC4 8 bytes, BC5 16 bytes, BC7 16 bytes)
14. https://learn.microsoft.com/en-us/windows/uwp/graphics-concepts/bc7-format (BC7 16 bytes per 4x4 block)
15. https://docs.rs/rustbcx/latest/rustbcx/ (bc7e: Apache 2.0)
16. https://github.com/richgel999/bc7enc (MIT or public domain; bc7e is the better encoder)
17. https://registry.khronos.org/KTX/specs/2.0/ktxspec.v2.html
18. https://github.com/KhronosGroup/KTX-Specification/blob/main/ktxspec.adoc
19. https://github.com/NVIDIA-RTX/RTXNTC/releases
20. https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent and https://pbxscience.com/nvidias-neural-texture-compression-benchmarked-vram-use-falls-85/
21. https://deepwiki.com/NVIDIA-RTX/RTXNTC
22. https://vulkan.gpuinfo.org/listoptimaltilingformats.php (named in a Vulkan talk; not opened)
23. https://github.com/litehtml/litehtml/blob/master/doc/using.md
24. https://github.com/litehtml/litehtml
25. https://github.com/MyGUI/mygui/releases/tag/v3.5.2
26. https://github.com/ocornut/imgui
27. https://github.com/derekschinke/voxy
28. https://stoleckipawel.dev/posts/frame-graph-theory/
29. https://logins.github.io/graphics/2021/05/31/RenderGraphs.html
30. https://github.com/acdemiralp/fg
31. https://www.cse.chalmers.se/~uffe/clustered_shading_preprint.pdf
32. https://efficientshading.com/2012/01/01/clustered-deferred-and-forward-shading/
33. https://developer.nvidia.com/blog/vulkan-dos-donts/
34. https://cscie2x.dce.harvard.edu/hw/ch01s06.html
35. http://www.catb.org/esr/writings/taoup/html/philosophychapter.html

## 5. Check pass (this stage): results

Done after the algorithms document was written. Secondary copies are marked as such; a claim marked "secondary" is not verified against the primary paper.

| Claim | Where | Status | Source |
|---|---|---|---|
| Frustum planes from rows of P*V (Gribb-Hartmann 2001); normalise by the xyz length | algorithms-and-math 3.1 | Confirmed (secondary copy of the paper's formulas) | Gribb-Hartmann PDF as linked from a public code sample |
| Vulkan clip depth [0,1]: near plane is row 2 alone | algorithms-and-math 3.1 | Known consequence of Vulkan clip space; spec text not fetched | — |
| Exponential clustered slicing `Z_k = near (far/near)^(k/N)`; log form `floor(N log(z/near)/log(far/near))` | algorithms-and-math 6.1 | Confirmed (two write-ups citing Olsson et al. 2012) | Mmzala "Clustered Shading"; Forward+ notes |
| Toksvig factor `f_t = |Na| / (|Na| + s(1 - |Na|))` | algorithms-and-math 7.4 | Confirmed; year 2004 (brief dated 2006) | NVIDIA "Mipmapping Normal Maps" |
| Height-correlated Smith visibility `V = 0.5 / (NoL sqrt(...) + NoV sqrt(...))` | algorithms-and-math 7.1 | Confirmed | Filament documentation citing Heitz 2014 |
| ACES fit `(x(2.51x+0.03))/(x(2.43x+0.59)+0.14)`; fit is pre-exposed (input x 0.6 for original ACES) | algorithms-and-math 8.1 | Confirmed | Narkowicz 2016 post |
| TAA neighbourhood clamp, min/max of 3x3, YCoCg box | algorithms-and-math 8.2 | Confirmed | Karis 2014 slides (copy) |
| Dual-filter bloom: 13-tap down, 9-tap tent up, Karis average | algorithms-and-math 8.3 | Confirmed (secondary) | Jimenez 2014 as cited in two write-ups |
| Froxel integral `(S - S e^{-sigma_t D}) / sigma_t` | algorithms-and-math 9.2 | Confirmed (secondary read of slides) | Hillaire 2015 slides, via a blog summary |
| Height-fog closed form | algorithms-and-math 9.1 | Confirmed (see 5.2) | Inigo Quilez, "Fog" |
| Cloud approach (Schneider 2015), SH irradiance weights (Ramamoorthi-Hanrahan 2001) | algorithms-and-math 9.3, 10 | Not checked | — |
| NVIDIA Vulkan recommendations (submits, pipeline binds, pipeline cache, specialization constants) | references section 4 | Confirmed | NVIDIA technical blog "Vulkan Dos and Don'ts" |
| Frostbite FrameGraph (GDC 2017) | references 6 | **Not verified** (slides not fetched; the 2015 volumetric paper is a different source) | — |
| 6–8x texture compression ratio | `texture-compression.md`, section 2 | **Corrected**: per role 4x (BC7, BC5) and 8x (BC4); set ratio 4–5x estimate; 6–8x is an upper bound, not measured | — |

### 5.1 Benchmarks and bandwidth (this stage)

| Claim | Where | Status | Source |
|---|---|---|---|
| GTX 1660 average about 68 FPS at 1080p Ultra in 2019 game tests | performance-audit 0.1 | Confirmed (games, not OpenMW); the figure is from the TechSpot review, not PC Gamer's | TechSpot GTX 1660 review (mega benchmark) |
| GTX 1660 memory: 6 GB GDDR5, 8 Gbps, 192-bit, 192 GB/s | performance-audit 0.1 | Confirmed (two sources; one review says GDDR6, wrong) | TechPowerUp GTX 1660 Super review; IGN |
| OpenMW city frame rates 30–100 FPS; draw calls 5,000–10,000 in cities | performance-audit 0.1 | Reported by users, not measured by us | Reddit r/Morrowind (2025); r/OpenMW (2022); Nexus mod 58277 |
| 120 FPS on GTX 1660 with OpenMW | performance-and-tools A1 | **No public data** | — |

### 5.2 Remaining items of algorithms-and-math (threshold pass)

| Claim | Where | Status | Source |
|---|---|---|---|
| Height fog: `(a/b) exp(-ro.y b)(1 - exp(-t rd.y b))/rd.y` for `d(y)=a e^{-b y}` | algorithms-and-math 9.1 | Confirmed | Inigo Quilez, "Fog" (iquilezles.org/articles/fog) |
| Cloud approach: Perlin-Worley 128^3, Worley FBM 32^3, curl 2D | algorithms-and-math 9.3 | Confirmed | Schneider 2015 course slides (advances.realtimerendering.com) |
| SH cosine-lobe weights A0 = pi, A1 = 2.094395, A2 = 0.785398 | algorithms-and-math 10 | Confirmed | Ramamoorthi-Hanrahan 2001 (paper and thesis chapter) |
| Normal error threshold 3 degrees | algorithms-and-math 11.2 | Project proposal, not a source claim | — |
