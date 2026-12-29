# Performance audit of the design

Status: review, branch `AINO-render-init`. Note: the target was later changed to 120 FPS; the 60 FPS numbers below are kept as the history of this review, and the current budgets are in `performance-and-tools.md`, A1. Question checked: do our decisions, taken together, break the 60 FPS target (Q18) on the reference GPU (GTX 1660, `references.md`, section 7)? Method: read each decision against `performance-and-tools.md`, sum the stated budgets, and estimate the cost of the parts that have no budget. Numbers marked **estimate** are arithmetic from stated assumptions, not measurements.

## 0. Recalculation at 120 FPS (current target)

The sections 1 to 8 below were written for 60 FPS (16.67 ms, GPU 12 ms). They are kept as history. The current target is 120 FPS on GTX 1660 at 1080p (8.33 ms), with the GPU budget of 7.0 ms and the rows of `performance-and-tools.md`, A1. This section redoes the sum with those numbers.

| Pass (A1 row) | Cost, ms | Low | Medium | High |
|---|---|---|---|---|
| Depth pre-pass | 0.5 | yes | yes | yes |
| Shadow maps | 1.2 | yes | yes | yes |
| Cluster build and cull compute | 0.4 | yes | yes | yes |
| Opaque (forward) and lights | 2.2 | yes | yes | yes |
| GI terms | 0.3 | off | yes | yes |
| Sky, water, transparent | 0.8 | yes | yes | yes |
| SSAO and SSR | 0.5 | off | yes | yes |
| Post chain (fog, clouds, tonemap, AA) | 1.0 | yes | yes | yes |
| UI | 0.2 | yes | yes | yes |
| Everything else | 0.4 | yes | yes | yes |
| **GPU sum** | | **6.7** | **7.5** | **above 8.3 (not yet valued)** |
| GPU budget | | 7.0 | 7.0 | 7.0 |
| Margin | | 0.3 | **-0.5** | below -1.3 |

Reading (estimate: the sums are the stated A1 costs, not measurements):

- **Low fits, with 0.3 ms margin.** The margin is smaller than the 0.5 ms headroom that A1 asks for. Low runs at 120 FPS only if the rows are measured below their stated cost.
- **Medium is 0.5 ms over.** Either SSAO or SSR moves to half resolution, or the GI-lite and SSAO rows are reduced. The choice is open until the first measurement (Q32).
- **High cannot be on the GTX 1660 at 120 FPS** with the rows as stated. The High preset does not get the 120 FPS target. Whether High keeps a lower target is the user's decision (Q32).
- **The old unbudgeted rows are now in A1.** Depth pre-pass, clusters, SSAO and SSR have their own rows. Culling compute (M6) is still not budgeted.
- **The CPU render thread target is 2.5 ms, not 6 ms.** The main-thread game budget of 5.0 ms is outside this renderer (A1). Section 5 below still applies to it.
- **Compression and VRAM** (section 4) matter for bandwidth at 120 FPS as well. The BCn texture path (`texture-compression.md`) is still the first item on the list.

Required follow-up: measure the rows on GTX 1660 at the first milestone that has them (S2 for shadows and opaque, S4 for clusters), then choose the presets. Q32 stays open until then.

### 0.1 External reference points (checked in this step)

No public measurement exists for OpenMW on a GTX 1660 at 120 FPS, and no public measurement of this renderer exists (it is not written). What exists:

- **GTX 1660 in games (2019 reviews, not OpenMW):** TechSpot's 33-game test gives about 68 FPS average at 1080p Ultra, and the GTX 1060 6GB is about 12–15% behind. PC Gamer's review calls 1080p medium "good" but gives no single average. Single games vary widely (for example 85 FPS in Star Wars Battlefront II). Source: TechSpot 33-game test; PC Gamer GTX 1660 review.
- **Aggregate database (2026, one weak CPU):** 86 FPS average at 1080p Ultra over 87 games, with a Core2 Duo CPU that cuts FPS by half in the same tool. This says more about the CPU than the GPU, and says nothing about OpenMW.
- **Memory bandwidth:** the plain GTX 1660 has 6 GB GDDR5 at 8 Gbps on a 192-bit bus, 192 GB/s (TechPowerUp, IGN). One spec block in the PC Gamer review says GDDR6; the two other sources say GDDR5. Use 192 GB/s.
- **OpenMW user reports (Reddit, Nexus, 2022–2025):** 30–100 FPS depending on the city and the mods, with draw-call counts of 5,000–10,000 cited in a city. One user on a GTX 1080 saw 25–30 FPS in a dense city and about 60 elsewhere. The community attributes the drops to the scene graph and draw calls, not to the GPU's shading.

What this changes:

- The GPU budget (7.0 ms) is not the first risk for OpenMW cities. The community reports point to draw calls and the CPU side (render thread 2.5 ms, game 5.0 ms). The GPU-side rows are unlikely to be the only limit.
- Bandwidth at 192 GB/s makes texture compression (BCn) and reduced G-buffer traffic more important than in the 2019 reviews suggest. This supports the BCn plan.
- No external number can replace the first measurement on the user's GTX 1660 (S2, `frametime` and `passtime`, A1). The 120 FPS target is still unmeasured.

## 1. Short answer (60 FPS version, history)

Yes, the design as written puts the frame budget at risk, in three places:

1. **The GPU budget (12 ms) does not cover the passes we list.** `render-architecture.md`, 2.2 lists depth pre-pass, SSAO and SSR. The budget has no row for them, and no row for the clustering compute and culling compute. The named rows sum to 12.0 ms without them.
2. **The Photon-like look (Q-goal in `custom-render-stack.md`, section 4) is expensive by design.** Volumetric fog and clouds are typically the most costly post effects. The post row gives them 2.5 ms, shared with tonemap and AA.
3. **VRAM and bandwidth: texture sets are uncompressed.** `texture-sets.md` (section 2 and "What is not in v2") says PNG, no mipmaps, and block compression later. That is the largest single risk to memory and to texture bandwidth.

Two smaller risks: the CPU budget covers rendering only, and the far-distance LOD has no upper limit yet.

## 2. Budget sum versus the passes in the design

| Pass or cost (source) | In budget? | Stated or proposed cost |
|---|---|---|
| Shadow maps (`performance-and-tools.md`, A1) | yes | 2.0 ms |
| Depth pre-pass (`algorithms.md`, A1; `references.md`, section 3) | **no** | not budgeted |
| Cluster build and light assignment, compute (`render-architecture.md`, 2.3) | **no** | not budgeted |
| Culling compute, M6 (`references.md`, section 4) | **no** | not budgeted |
| Opaque forward + lights | yes (with clusters) | 4.0 ms |
| GI terms | yes | 0.5 ms |
| Sky, water, transparent | yes | 2.0 ms |
| SSAO (`render-architecture.md`, 2.2) | **no** | not budgeted |
| SSR (`render-architecture.md`, 2.2) | **no** | not budgeted |
| Post chain: fog, clouds, tonemap, AA | yes | 2.5 ms |
| UI | yes | 0.5 ms |
| Everything else | yes | 0.5 ms |
| **Sum of budgeted rows** | | **12.0 ms** |
| **Sum with the unbudgeted rows** | | **12.0 + depth + clusters + SSAO + SSR + cull (not yet valued)** |

The unbudgeted rows are not small in practice. A depth pre-pass over the whole opaque scene costs about the same as one opaque pass at low shading cost. SSAO and SSR are each typically a fraction of a millisecond on this class of card, but together with the depth pre-pass they take up the margin the budget keeps as headroom (about 1 ms). The conclusion does not depend on the exact figures: the budget has no room for these rows.

**Conclusion:** the budget must be redone once the passes are fixed, and the headroom is not enough. Until a measurement exists, the budget is a target and the design is not proven to meet it.

## 3. The Photon-like look versus 60 FPS (history; see section 0 for 120 FPS)

`custom-render-stack.md`, section 4 sets Photon-like as the look. The parts of that look that are costly on a GTX 1660 are volumetric fog, volumetric clouds, SSR and GI. Each is a per-pixel or per-step cost:
- Volumetric clouds are a ray march through a volume; they usually need a reduced resolution and temporal reuse to be cheap.
- Volumetric fog is a froxel pass; it is cheap only at a low froxel resolution.
- SSR is a screen-space march; its cost depends on the number of rays.

The design does not say which of these run at full resolution, at half, or at reduced rate. Without that decision the 2.5 ms post row cannot be met with all of them on.

**Recommendation (decision for the user):** three quality presets with a stated cost for each:

| Preset | Contents | Target |
|---|---|---|
| Low | forward, shadows, GI off, no SSR, no volumetric clouds | 60 FPS at 1080p on GTX 1660 |
| Medium (default) | Low plus SSAO, GI-lite, fog at reduced froxel resolution | 60 FPS at 1080p on GTX 1660 |
| High | Medium plus SSR, clouds at reduced resolution with temporal reuse | 60 FPS on a stronger GPU; 30 FPS or more on GTX 1660 |

Without a preset split, the design promises 60 FPS for a look that the reference card probably cannot deliver with every effect on.

## 4. VRAM and bandwidth from uncompressed textures (largest risk)

Facts from our documents:
- Output is one PNG per role per material (`texture-sets.md`, section 2). Twelve roles are possible.
- No mipmaps (`texture-sets.md`, section 6, "not in v2").
- Block compression is "a later change of container" (`texture-sets.md`, section 2).

Estimate (uncompressed RGBA8 per role, one full mip chain adds a third):

| Resolution per role | 12 roles, with mips | 300 materials in one cell |
|---|---|---|
| 512 × 512 | about 16 MiB per material | about 4.7 GiB |
| 1024 × 1024 | about 64 MiB per material | about 19 GiB |

With block compression (BC7 for colour, BC5 for normals, BC4 for single channels), the same materials are about one sixth of that size (estimate, from 1 byte per pixel for BC7 and BC5 and 0.5 byte for BC4). The 3.5 GiB VRAM target (`performance-and-tools.md`, A2) is reached by a single cell without compression. So the next step ("block compression") is not optional; it is required before the first in-game test.

Also: loading only the roles the shader uses reduces the bandwidth. Packs that ignore a role should not load it.

## 5. Other risks

- **CPU budget covers rendering only.** The 6 ms main-thread budget does not include the game's own main-thread work (AI, physics, scripts, scene update). OpenMW already spends a large part of the frame there. A total CPU budget must be set, and it is not yet. The render budget alone can pass while the frame is still too long.
- **LOD has no far limit.** Q26 removed `viewing distance`, but the far plane and the LOD range still need a maximum. Without one, more chunks are drawn at distance than today (the current cutoff is 7168 units, `render-architecture.md`, 2.8). `render-architecture.md`, line 189 still asks this question; it is answered in `OPEN_QUESTIONS.md` as Q26 but the answer is not carried over (see section 7).
- **Streaming hitches.** Pipelines and shaders compiled on first use cause hitches. The pipeline cache and asynchronous creation (`references.md`, section 4) are in the design, but the first-start cost is not measured.
- **Two UIs during transition (Q28).** Two UI paths cost more CPU and GPU than one. The cost is small if the UIs redraw only when they change, which is in A7. This must be checked when both run.
- **Full scene copy per frame.** The scene description (A1, step 3) copies render items each frame. At 10,000 items of about 100 bytes each, that is about 1 MB per frame. It is cheap, but only if it does not allocate (`performance-and-tools.md`, A3).
- **GL path during transition.** Keeping the GL path (Q19) means its performance is not improved while Vulkan is built. The GL path is the one players use now; its regression must be measured too.
- **Vulkan on Turing is experimental (`references.md`, section 7).** If the experimental driver path is slower than GL on the reference card, the first Vulkan milestones will look worse than the GL path. This must be measured early (S1), not at S5.

## 6. What is fine

- Bindless (Q21): no per-material descriptor change; good for the CPU budget.
- Clustered lighting in compute: cost grows with clusters, not with lights times pixels.
- Transient aliasing in the frame graph: lower VRAM for the post chain.
- GI-lite at about ten ALU operations per fragment: cheap, and Q15 will confirm it.
- LOD with hysteresis: fewer triangles and no flicker.
- Vertex-path shadow (Q5): small cost, design still open.

## 7. Required changes

1. `performance-and-tools.md`: add rows for depth pre-pass, cluster and cull compute, SSAO and SSR, with values to be measured; state that the sum must close within 16.7 ms (or the preset target) before S3.
2. `performance-and-tools.md`: add a total CPU budget (render plus game) with a note that it is to be measured.
3. `custom-render-stack.md`, section 4: add the quality presets of section 3 above, with the target for each.
4. `texture-sets.md` and the plan: block compression (BC7, BC5, BC4) and mipmaps move before S3, not "later". Loading only the roles a shader uses is added.
5. `render-architecture.md`, line 189: remove the question about `viewing distance`, since Q26 answered it. Add a far LOD limit as a value to choose in M7.
6. `development-plan.md`, section 6.4: add the risks of this audit (budget, presets, VRAM, Turing experimental).

These are design changes. None of them is applied yet, because the user has to decide on the presets (section 3) and on the far limit (section 5).

## 8. Decisions needed from the user

- Do all quality presets have to reach 60 FPS, or only Medium?
- Is the far LOD limit kept at 7168 (the current cutoff), or set higher?
- Is block compression accepted before the first in-game test?
