# References and comparison with our documents

Status: research, branch `AINO-render-init`. Part of Stage 0. Purpose: check our design against published sources, record what agrees, what differs, and what to change. Sources are cited inline. Facts that come from memory of a specification (not fetched in this session) are marked as such.

Scope of this pass: bindless and descriptor indexing, GL bindless, frame graphs, clustered shading, GPU-driven draws, NVIDIA Vulkan practice, Unix philosophy, a distant-terrain LOD mod (Voxy). Not covered yet: litehtml, FreeType atlases, Sodium and Iris internals, Photon. These are listed in section 6.

---

## 1. Bindless (Q21, GL path)

Sources:
- Vulkan descriptor indexing is core in Vulkan 1.2, and dynamic indexing needs the `descriptorIndexing` feature bit; non-uniform indices must be marked `nonuniformEXT` [1](https://www.khronos.org/registry/vulkan/specs/1.2-extensions/man/html/VK_EXT_descriptor_indexing.html), [2](https://www.vincentparizet.com/blog/posts/vulkan_bindless_descriptors/).
- Vendor support differs: most vendors support non-uniform indexing, Intel does not enable all of it [3](https://anki3d.org/resource-uniformity-bindless-access-in-vulkan/).
- Bindless texture handles in GL are `ARB_bindless_texture`, an extension, not core in any GL 4.x version. Intel is mostly absent [4](https://www.khronos.org/opengl/wiki/Bindless_Texture), [5](https://developer.download.nvidia.com/opengl/specs/GL_ARB_bindless_texture.txt).

Comparison:
- Our Q21 choice (bindless on Vulkan 1.2 core) is supported by these sources.
- Our `render-architecture.md` says the GL path uses texture arrays or atlases. This is correct. The earlier decision text did not say so; it is now recorded.
- **Gap:** Intel iGPUs are not a target (Q18 is mid-range PC), but the RHI must still report a clear error when descriptor indexing is missing, not fall back silently (Rule of Repair, section 5).

## 2. Frame graph

Sources:
- The frame graph design (Frostbite, GDC 2017) declares reads and writes per pass, prunes passes with no consumers, tracks lifetimes, aliases transient memory, and computes barriers from declared access [7](https://stoleckipawel.dev/posts/frame-graph-theory/), [8](https://logins.github.io/graphics/2021/05/31/RenderGraphs.html), [23](https://github.com/acdemiralp/fg). One blog cites 40 to 50 percent transient VRAM savings from aliasing in a deferred pipeline [7](https://stoleckipawel.dev/posts/frame-graph-theory/). That is a secondary claim, not measured by us.
- Imported resources (swapchain, history buffers) are separate from transient ones [8](https://logins.github.io/graphics/2021/05/31/RenderGraphs.html).
- A pass names only resources, not other passes. This is our own design rule (`render-architecture.md`, section 2.2); the sources above use the same model.

Comparison with `algorithms.md`, A4:
- Matches: dependency sort, lifetimes, aliasing, barriers from declarations.
- **Missing:** dead-pass pruning. A pass whose outputs no pass reads should be skipped. Our A4 has no such step. Add it, with a diagnostic listing pruned passes (the pruning is cheap and helps the water and SSR passes, which are often idle).
- **Missing:** imported versus transient resources is named in the text but not in A4. Add it.

## 3. Clustered shading (M3)

Sources:
- Clustered shading assigns view samples to 3D clusters by position and optionally normal; lights are assigned per cluster; the clustered forward variant needs a depth pre-pass to build the cluster grid [9](https://www.cse.chalmers.se/~uffe/clustered_shading_preprint.pdf), [10](https://efficientshading.com/2012/01/01/clustered-deferred-and-forward-shading/).
- Clustered forward handles transparency and MSAA more easily than deferred [11](https://gup.ub.gu.se/publication/161726).

Comparison:
- `render-architecture.md`, 2.3: clustered lighting in compute. Matches.
- `algorithms.md`, A1 has no depth pre-pass. Clustering needs one (per the paper). **Change:** add a depth pre-pass to A1 and to the pass list in 2.2.
- Transparency is a reason to choose forward. Our choice (forward path, `algorithms.md` A5, transparent sorted back to front) is consistent with the paper.

## 4. GPU-driven drawing (A5, M6)

Sources:
- Multi-draw indirect (MDI) with GPU-written draw commands and a count buffer reduces CPU draw cost [12](https://docs.vulkan.org/samples/latest/samples/performance/multi_draw_indirect/README.html), [13](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/07_GPU_Driven_Pipelines/04_multi_draw_indirect_mdi.html). The sample shows that culling can be done in compute and the result written into the indirect buffer; instance count 0 disables a draw [12](https://docs.vulkan.org/samples/latest/samples/performance/multi_draw_indirect/README.html).
- Verified in the check pass (this stage): the NVIDIA technical blog "Vulkan Dos and Don'ts" (developer.nvidia.com/blog/vulkan-dos-donts/) lists the points in the bullet below. The MDI bullet is not re-checked in this pass.
- NVIDIA recommends: fewer `vkQueueSubmit`, fewer `vkCmdBindPipeline`, group draws by shader, avoid tiny command buffers, create pipelines asynchronously, use a pipeline cache, use specialization constants instead of many shader permutations [14](https://developer.nvidia.com/blog/vulkan-dos-donts/).
- NVIDIA's device-generated commands are a later option, with extra memory and an extra step [15](https://developer.nvidia.com/blog/new-vulkan-device-generated-commands/).
- Multi-draw indirect is core in OpenGL 4.3 (checked in `verification.md`: the Khronos wiki lists glMultiDrawElementsIndirect as core since 4.3 [14](https://www.khronos.org/opengl/wiki/Indirect_Drawing)).

Comparison and changes:
- **Change (A5):** the GL path can use multi-draw indirect, because GL 4.3 has it in core (Q16 is GL 4.3). This gives the GL path a batching route without bindless. Vulkan uses the same idea with `vkCmdDrawIndexedIndirectCount`.
- **Change (A1, performance doc):** add a GPU culling option for M6 (compute writes draw commands). The CPU culling in A1 stays for M2–M5.
- **Change (performance doc):** add pipeline cache, asynchronous pipeline creation and specialization constants to section A3. Shader packs with many variants should use specialization constants (the shader-pack design in `custom-render-stack.md` relies on permutations today).
- **Change (performance doc):** "Don't submit small command buffers" and "minimise queue submits" are gate items for S1: the RHI records one command buffer per frame and one submit per frame, unless measured otherwise.

## 5. Unix philosophy

Sources:
- The rules: modularity, clarity, composition, separation, simplicity, parsimony, transparency, robustness, representation, least surprise, silence, repair, economy, generation, optimisation, diversity, extensibility [16](https://cscie2x.dce.harvard.edu/hw/ch01s06.html), [17](http://www.catb.org/esr/writings/taoup/html/philosophychapter.html), [18](https://legacy.nimbios.org/help/doku.php?id=unix_philosophy).
- Rule of Optimization: measure before tuning (Pike's rules, quoted in [16](https://cscie2x.dce.harvard.edu/hw/ch01s06.html)).
- Rule of Repair: fail noisily and as soon as possible [16](https://cscie2x.dce.harvard.edu/hw/ch01s06.html).

Comparison with `render-architecture.md`, section 0:

| Rule (Unix) | Our principle | Status |
|---|---|---|
| Modularity | 1, 2 | matches |
| Clarity | (not a principle) | **add**: code and documents are for the reader who maintains them |
| Composition | 4 | matches |
| Separation (policy from mechanism) | 5, 6 | matches; make it explicit for the shader packs (policy) and the RHI (mechanism) |
| Simplicity | 0 section title | matches |
| Parsimony | 9 | matches |
| Transparency | 3 | matches |
| Robustness | (none) | covered by 7 and 10 |
| Representation | 3 (text at the edges) | matches |
| Least surprise | (none) | **add** for UI and settings: same names as the old settings where possible |
| Silence | (none) | **add**: tools print only errors and the requested records (the performance doc's B1 rule 7) |
| Repair | (none) | **add**: fail with `file:line` and exit code 1; no silent fallback (see section 1) |
| Economy | (none) | minor; no change |
| Generation | (none) | `texconv` and `packcheck` are generators of checks; no change needed |
| Optimization | 9, performance doc | matches |
| Extensibility | 8 | matches |

Proposed additions to `render-architecture.md`, section 0, as principles 11 to 13:
- 11. **Silence and repair.** A tool prints only what the reader needs. An error stops the work and says where.
- 12. **Least surprise.** Settings keep their names and meanings across the transition, unless a change is recorded in `OPEN_QUESTIONS.md`.
- 13. **Clarity.** Code and documents are written for the next maintainer.

Note: the Unix rules are cultural guidance, not a standard. Rule of Diversity says the same. We use them as a design checklist, not as a rule that cannot be broken.

## 6. Distant terrain (Voxy analogue, M7)

Sources:
- Voxy is an LOD renderer for Minecraft. It keeps more detail near the edge of loaded chunks, adjusts foliage, water and lighting to make the transition less visible, can use shaders from packs for distant terrain, and builds shadows from saved terrain so that far ridges shade far valleys [20](https://github.com/derekschinke/voxy).
- It keeps a cache of terrain in its own storage and imports data from Distant Horizons databases [20](https://github.com/derekschinke/voxy).
- On Vulkan, Voxy shares the game's graphics device; on Macs with OpenGL 4.1 it builds terrain meshes on the CPU [20](https://github.com/derekschinke/voxy).

Comparison with `render-architecture.md`, 2.8, and `algorithms.md`, A2 and A3:
- **Gap: LOD transitions.** Our A2 switches levels with hysteresis but has no visual transition. Voxy adjusts foliage, water and lighting near the transition. **Change:** add a dither or blend zone at each LOD boundary, and state its width in the quality preset.
- **Gap: far shadows.** Voxy builds shadows from saved terrain so distant ridges shade distant valleys. Our M7 has no far shadow path. **Change:** add to M7 a note: far shadows come from the simplified meshes (a heightfield or a low-res shadow map), decided in the M7 design note.
- **Gap: disk cache.** Voxy keeps its own terrain cache. Our streaming (A3) rebuilds meshes on each load. **Change:** add an optional disk cache of simplified meshes, keyed by cell and LOD level and by the source file hashes, for M7.
- The LOD range replaces `viewing distance` (Q26); Voxy also uses an explicit render distance higher than the game's. This agrees.

## 7. NVIDIA GPU and Vulkan version (checked)

Sources:
- NVIDIA's Vulkan 1.3 driver notes list GeForce GTX 1660 (and 1660 Ti, 1660 Super) among the GPUs with Vulkan 1.3 support, but they state "Full support for Ampere and above and Experimental support for Turing" [21](https://drivers.windows10download.com/w10-nvidia-geforce-graphics-vulkan-1-3-driver-553-19-beta-64-bit-sdvvg), [22](https://drivers.softpedia.com/get/GRAPHICS-BOARD/NVIDIA/NVIDIA-GeForce-Graphics-Vulkan-1-3-Driver-553-40-Beta-64-bit.shtml).

**Correction to my earlier answer.** I said GTX 1660 is Vulkan 1.3 capable without checking the driver notes. The listing includes it, but NVIDIA marks Turing as experimental for Vulkan 1.3. So the GTX 1660 is a reference GPU that must be tested, not assumed. The performance document's reference line must say so, and I will correct it there.

Consequence for the design:
- `render-architecture.md`, 2.1 says "Vulkan 1.3 core only". On the reference GPU, that is an experimental driver path. **Recommendation:** require Vulkan 1.2 (where descriptor indexing is core) and use 1.3 features only when present. This is a decision for the user, recorded as a proposal in `development-plan.md`, section 6.5.

---

## 8. Changes made by this document

- Recorded here: sources, comparison, correction on GTX 1660.
- Recommended, not applied yet (need the user's decision or are for a later stage): Vulkan 1.2 minimum (section 7), principles 11–13 (section 5), depth pre-pass and pass pruning (sections 2 and 3), LOD transitions and far shadows (section 6).

## 9. Not covered yet

- litehtml: layout and text API, and the cost of relayout on every window change.
- FreeType: glyph atlas packing and cache policy.
- Sodium and Iris: their internals, which the design calls analogues.
- Photon: shader pass list and cloud and fog methods.

These are research tasks for the next pass. Until then, the corresponding parts of `css-ui.md` and `custom-render-stack.md` are unverified against outside sources.

## 10. Sources

1. https://www.khronos.org/registry/vulkan/specs/1.2-extensions/man/html/VK_EXT_descriptor_indexing.html
2. https://www.vincentparizet.com/blog/posts/vulkan_bindless_descriptors/
3. https://anki3d.org/resource-uniformity-bindless-access-in-vulkan/
4. https://www.khronos.org/opengl/wiki/Bindless_Texture
5. https://developer.download.nvidia.com/opengl/specs/GL_ARB_bindless_texture.txt
6. Frostbite FrameGraph (GDC 2017): NOT VERIFIED. The original slides were not fetched and the link is not recorded. The statements that cite it are secondary (sources 7 and 8).
23. https://github.com/acdemiralp/fg (an open-source frame graph; API example only).
7. https://stoleckipawel.dev/posts/frame-graph-theory/
8. https://logins.github.io/graphics/2021/05/31/RenderGraphs.html
9. https://www.cse.chalmers.se/~uffe/clustered_shading_preprint.pdf
10. https://efficientshading.com/2012/01/01/clustered-deferred-and-forward-shading/
11. https://gup.ub.gu.se/publication/161726
12. https://docs.vulkan.org/samples/latest/samples/performance/multi_draw_indirect/README.html
13. https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/07_GPU_Driven_Pipelines/04_multi_draw_indirect_mdi.html
14. https://developer.nvidia.com/blog/vulkan-dos-donts/
15. https://developer.nvidia.com/blog/new-vulkan-device-generated-commands/
16. https://cscie2x.dce.harvard.edu/hw/ch01s06.html
17. http://www.catb.org/esr/writings/taoup/html/philosophychapter.html
18. https://legacy.nimbios.org/help/doku.php?id=unix_philosophy
20. https://github.com/derekschinke/voxy
21. https://drivers.windows10download.com/w10-nvidia-geforce-graphics-vulkan-1-3-driver-553-19-beta-64-bit-sdvvg
22. https://drivers.softpedia.com/get/GRAPHICS-BOARD/NVIDIA/NVIDIA-GeForce-Graphics-Vulkan-1-3-Driver-553-40-Beta-64-bit.shtml
