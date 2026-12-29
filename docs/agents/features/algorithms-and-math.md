# Algorithms and mathematics: what to use and why

Status: design, branch `AINO-render-init`. Stage 0 deliverable, companion to `algorithms.md` (flow schemes A1–A9) and `functional-decomposition.md` (functions).

This document answers one question for each part of the renderer: **which algorithm, which formula, and what the alternative was**. Flow diagrams stay in `algorithms.md`.

## 0. Status of each entry

Each entry has one status:

- **Source checked**: a primary source was read in this session (listed in `verification.md`).
- **Known, not re-checked**: a standard technique, cited by author and year from memory. Check before S-stage start.
- **Proposal**: a choice made for this project. Its numbers are targets to measure, not facts.

Entries marked "known, not re-checked" are not yet verified against a fetched source. The user asked for external checks on every decision. That check is open for this document (section 12).

## 1. Conventions (apply everywhere)

- **Units:** 1 world unit = 1 cm (Morrowind and OpenMW). Distances in the shader are in world units. Time in seconds in the shader, in milliseconds in logs.
- **Coordinate system:** the game world is Z-up. Rendering uses Y-up (OpenGL convention, Q27 for normals). The conversion is one fixed matrix at the boundary (`sceneinput`, sin.4). Nothing else converts.
- **Matrices:** column-vector convention, `clip = P * V * M * p`. Stored column-major, as GLSL and Vulkan expect.
- **Depth:** the first version uses standard depth (0 near, 1 far) with a 32-bit float depth buffer. Reversed-Z is a later option, see section 9.
- **Colour:** all lighting and filtering in linear light. sRGB only at the input (albedo, emissive) and output (swapchain). Mip generation in linear light too; averaging sRGB values darkens mips.
- **Numerical type:** `float` (32-bit) in shaders and CPU culling. `double` is used only for the world-to-render origin shift if the world is large (not planned in S1).

## 2. Transforms and camera

| Item | Choice | Formula | Status |
|---|---|---|---|
| Projection | Infinite far plane is not used. Far plane = LOD range (`render-architecture.md`, 2.8) | `P` standard perspective, `f = far`, `n = near` | Known, not re-checked |
| Jitter for TAA (section 8) | Halton (2,3) sequence, 8 or 16 samples | `x_i = radical_inverse(i, 2)`, `y_i = radical_inverse(i, 3)` | Known, not re-checked |
| Shadow map projection | Orthographic per cascade | cascade bounds from the frustum slice | Proposal |

Vertical FOV from horizontal FOV (OpenMW stores the horizontal one in some places; check the setting used):

```
tan(fov_v / 2) = tan(fov_h / 2) / aspect
```

## 3. Culling

### 3.1 Frustum planes from a matrix

**Choice:** plane extraction from the rows of `M = P * V`, with the plane normals normalised. Gribb and Hartmann, 2001 ("Fast Extraction of Viewing Frustum Planes from the World-View-Projection Matrix"). Known, not re-checked.

For row vectors `r0..r3` of `M`: left = `r3 + r0`, right = `r3 - r0`, bottom = `r3 + r1`, top = `r3 - r1`, near = `r3 + r2` (OpenGL, `z` in [-1, 1]), far = `r3 - r2`. Normalise each plane by the length of its `xyz` part. Note: Vulkan has `z` in [0, 1], so near = `r2` alone, not `r3 + r2`. This is a known trap; the test must cover it.

### 3.2 Box and sphere tests

- **AABB vs plane:** use the positive vertex (the corner furthest along the plane normal). Test: `dot(n, p_pos) + d < 0` means outside. Cost: 6 dot products per box.
- **Sphere vs plane:** `dot(n, c) + d < -r` means outside.
- **Chunk bounds (A2):** distance from camera to the chunk box is the closest point on the box to the camera position: `q = clamp(cam, box_min, box_max)`, `d = |cam - q|`. Zero when the camera is inside.

### 3.3 Hierarchical culling (later, M6)

Two-level grid first (chunk, then object). Hi-Z occlusion culling is an option for M6 only if the profile shows the overdraw cost. Source for the Hi-Z idea: Greene, Kass, Miller, 1993 ("Hierarchical Z-Buffer Visibility"). Known, not re-checked.

GPU-driven culling (compute shader producing indirect draws) is a candidate for M6 with multi-draw indirect (OpenGL 4.3 core, confirmed in `references.md`). It is not needed for S2.

## 4. Level of detail

### 4.1 Screen-space error (A2)

The geometric error `e` of a level is projected to pixels:

```
error_px = e * H / (2 * d * tan(fov_v / 2))
```

Derivation: a sphere of radius `e` at distance `d` covers `e / (d * tan(fov/2))` of half the viewport height in normalised units; multiply by `H/2` to get pixels. This is the same form as in the Hoppe progressive meshes and later CDLOD / chunked LOD work. Known, not re-checked for the exact form.

**Why this and not a distance table:** the error is what the player sees. A table by distance cannot change with resolution or FOV. Setting `viewing distance` (removed, Q26) is replaced by the LOD budget.

### 4.2 Hysteresis

Two thresholds, `T_fine` and `T_coarse` with `T_coarse < T_fine`. A chunk goes finer only when its error passes `T_fine * (1 + h)`, and coarser only when below `T_coarse`. This is the standard hysteresis band against level flicker. Proposal for values `h = 0.1`, `T_fine = 1.5 px`, `T_coarse = 0.75 px`, to tune by measurement.

### 4.3 LOD range from the budget

The far distance `D_far` is the distance where the coarsest level still has `error_px` below 1 pixel for the largest chunk. Solving the A2 formula for `d`:

```
D_far = e_max * H / (2 * 1 * tan(fov_v / 2))
```

`e_max` is the largest geometric error among the chunks of a cell. It is not known yet: no `e` values exist until the chunk builder (S3) runs. Once they exist, plug in the measured `e_max`, `H` = 1080 and the real `fov_v`. Q-open: 7168 or higher (`development-plan.md`). The formula is the method; the number is decided by measurement.

### 4.4 Streaming priority (A3)

Priority of a request is `error_px` (A3 in `algorithms.md`). Proposal for tie-breaks and eviction: an age decay `score = error_px / (1 + age_frames / 60)`, with LRU as the final tie-break. Tuned in S3.

## 5. Sorting and batching (A5)

### 5.1 Sort keys

- **Opaque:** 64-bit key built from `pipeline id (16 bits) | material id (24 bits) | front-to-back depth (24 bits)`. Sorted by radix sort (LSD, 8-bit digits, 8 passes for 64 bits) or `std::sort` for small lists. Radix is chosen when the list is above about 10 000 items, otherwise `std::sort`. Proposal; the threshold is a measurement.
- **Depth as integer:** `depth_key = floatBitsToUint(d)` works for positive floats, which keeps order. Known, standard trick.
- **Transparent:** back to front, per object (not per triangle). Order errors are accepted (see `render-architecture.md`).

### 5.2 Batching

Batch = consecutive items with the same pipeline and material. With bindless (Q21), material is an index into a buffer, not a bind call, so batches break only on pipeline change. Target: fewer than 200 pipeline changes per frame. Proposal, measured in S2.

## 6. Lighting

### 6.1 Clustered lights

Screen space is split into tiles (`16 x 16` pixels, proposal). Depth is split into `N` slices with a logarithmic mapping, so slices are thinner near the camera:

```
slice(z) = floor( N * log(z / near) / log(far / near) )      for z in [near, far]
```

Source checked (formula, via two write-ups that cite Olsson, Billeter and Assarsson 2012: Mmzala's "Clustered Shading" and the Forward+ notes). The paper itself was not opened.

Light assignment: each light's sphere or cone is tested against cluster AABBs on the CPU or in a compute pass. Output: a list per cluster. Cap: 32 lights per cluster (proposal); above that, the lowest-contribution lights are dropped and a warning is logged (`rend.13`).

### 6.2 Light falloff

Inverse-square with a smooth window, so lights end exactly at their radius `r`:

```
att(d) = saturate(1 - (d / r)^4)^2 / (d^2 + 1)
```

Source: Karis, 2013 (UE4 "Real Shading in Unreal Engine 4"). Form not re-fetched in this step. The `+1` avoids the singularity at `d = 0`; with world units in centimetres the term is small compared to `d^2` for normal lights.

## 7. Physically based shading

### 7.1 BRDF

Cook-Torrance microfacet specular with GGX distribution, Smith height-correlated visibility, and Schlick Fresnel. Diffuse is Lambert, divided by pi. Source checked: the height-correlated Smith `V` below matches Filament's documentation, which cites Heitz 2014 ("Understanding the Masking-Shadowing Function in Microfacet-Based BRDFs"). GGX `D` is the standard form in the same sources.

```
alpha = roughness^2
D(h)  = alpha^2 / ( pi * ( (n·h)^2 * (alpha^2 - 1) + 1 )^2 )                   GGX
V(v,l)= 0.5 / ( NdotL * sqrt( NdotV^2 (1 - alpha^2) + alpha^2 )
              + NdotV * sqrt( NdotL^2 (1 - alpha^2) + alpha^2 ) )               Smith, height-correlated
F(v,h)= F0 + (1 - F0) * (1 - v·h)^5                                             Schlick
F0    = 0.04 for dielectrics; = albedo for metals (metallic = 1)
f     = D * V * F + (1 - F) * (1 - metallic) * albedo / pi
```

Clamp `NdotV` and `NdotL` to a small epsilon (`1e-4`) to avoid NaN at grazing angles.

### 7.2 Why GGX and not Blinn-Phong

Blinn-Phong has no physical energy bound and cannot take a roughness map consistently. GGX has a long tail that matches measured data. The cost is one square root and a few multiplications more than Blinn-Phong. On a GTX 1660, this is not the bottleneck (the bottleneck is overdraw and bandwidth), so the cost is accepted.

### 7.3 Energy

Single-scattering GGX loses energy at high roughness. Compensation (multi-scatter, Fdez-Agüera 2019, "A Multiple-Scattering Microfacet Model") is an option for later. For S3 it is off. Known, not re-checked.

### 7.4 Normal maps

- Convention: OpenGL, Y up (Q27).
- Decoding from BC5: `n.xy = 2 * tex.rg - 1`, `n.z = sqrt(max(0, 1 - n.x^2 - n.y^2))`. BC5 stores two channels, so the third is rebuilt.
- Tangent frame: per-vertex tangent from UV derivatives (per-pixel derivatives are an alternative, cost is higher). Proposal: per-vertex, computed at load time in `nifrender`.
- Normal mapping after mip filtering: where the normal map averages to a shorter vector, specular must be widened (Toksvig, 2004, "Mipmapping Normal Maps"; NVIDIA technical brief, 2006). Source checked: the Toksvig factor is `f_t = |Na| / (|Na| + s (1 - |Na|))`, where `s` is the shininess exponent. Form used in the proposal: with `n_len = |n_avg|` and specular power `p = 2 / alpha^2 - 2`, the scaled power is `p' = p * n_len / (n_len + p * (1 - n_len))`, then `alpha' = sqrt(2 / (p' + 2))`. The energy-normalisation step of the widened highlight is a separate formula in the same brief and is not part of this proposal.

### 7.5 Material heuristics from Morrowind textures

Morrowind does not provide roughness, metallic, height, subsurface, or porosity (`texture-sets.md`). The values are heuristics or come from the mapping file. Formulas used now in `texconv.py` (`build_material`) are proposals, not measured. Their check is Q27: each heuristic is tested on game textures before S2 is closed.

| Role | Heuristic (proposal) | Check |
|---|---|---|
| roughness | `1 - gloss`, if a gloss map exists; otherwise `0.8` (the constant `DEFAULT_ROUGHNESS` in `texconv.py`, as in the code) | visual, per material class |
| metallic | `0.0` always (code: `DEFAULT_METALLIC`); no heuristic in the code yet, so there is nothing to check until one is designed | none |
| ao | luminance of the dark map (suffix `_dk`) when present, no mapping needed; else `1.0` | visual |

## 8. Post-processing

### 8.1 Exposure and tone mapping

- Exposure: automatic exposure from the average luminance of the previous frame, adapted with an exponential moving average: `E_t = E_{t-1} + (E_target - E_{t-1}) * (1 - exp(-dt / tau))`. Proposal: `tau = 1.0 s` (brighter), `tau = 0.3 s` (darker), to match eye adaptation. Average luminance from a log-average (geometric mean) over a downsampled buffer: `L_avg = exp(mean(log(L + eps)))`.
- Tone mapping: a fitted ACES curve (Narkowicz, 2016 post; source checked). The fit is pre-exposed: input 1 maps to about 0.8 output. For the original ACES curve, multiply the input by 0.6 first. Set the exposure step accordingly. Fit:

```
f(x) = (x * (2.51 x + 0.03)) / (x * (2.43 x + 0.59) + 0.14)
```

Reinhard (`x / (1 + x)`) is the fallback for debug output.

### 8.2 TAA

Temporal accumulation with jittered projection (Halton, section 2), reprojection with the previous frame's motion vectors, and neighbourhood clamping. Source checked: Karis, 2014 ("High Quality Temporal Supersampling"), slides read: clamp to the min and max of the 3x3 neighbourhood, with the box shaped in YCoCg. Variance clipping (Salvi, 2016) is the alternative, not chosen yet.

```
history' = lerp(history_reprojected_clamped, current, alpha)     alpha ≈ 0.1
```

Clamp `history` to the min and max of the 3x3 neighbourhood of the current frame. Without this clamp, ghosting appears on moving objects.

TAA is optional at the preset level, and it changes the cost. Its benefit is measured in S4; if it cannot be measured to be worth its cost on GTX 1660, it is off by default.

### 8.3 Bloom

Dual-filter downsample and upsample chain (Jimenez, 2014, SIGGRAPH "Next Generation Post Processing in Call of Duty: Advanced Warfare"). Source checked by two secondary write-ups: 13-tap downsample, 9-tap tent upsample, Karis average for anti-flicker on the first level. Five levels, proposal.

## 9. Atmosphere: fog, volumetric fog, clouds

### 9.1 Height fog (S3)

Exponential density with height: `rho(h) = rho0 * exp(-k * h)`. The optical depth from the camera along a ray is closed form. Optical depth from the camera along a ray of length `s`, starting at height `h0`, with the ray's vertical component `dy` (per unit length):

```
tau(s) = rho0 * exp(-k * h0) * (1 - exp(-k * dy * s)) / (k * dy)     for dy != 0
tau(s) = rho0 * exp(-k * h0) * s                                      for dy = 0
T(s)   = exp(-tau(s))
```

Accumulated in-scattering: `L_fog = L_inscatter * (1 - T)`. Source checked: Inigo Quilez, "Fog" (iquilezles.org/articles/fog). His density `d(y) = a e^{-b y}` gives `fogAmount = (a/b) exp(-ro.y b) (1 - exp(-t rd.y b)) / rd.y`, the same integral as above with `rho0 = a`, `k = b`, `h0 = ro.y`, `dy = rd.y`. The `dy = 0` case is the limit (the `s` form).

### 9.2 Volumetric fog (S4)

Froxel grid (frustum voxels) with the same logarithmic depth slicing as clustered lights (6.1). Per froxel: density and in-scattering. Accumulate front to back along depth, per froxel column:

```
T_slice = exp(-sigma_t * dz)
S_acc   = S_acc + S_slice * T_acc * (1 - T_slice) / sigma_t
T_acc   = T_acc * T_slice
```

Phase function: Henyey-Greenstein (`g` ~ 0.3 for haze, proposal):

```
p(theta, g) = (1 - g^2) / ( 4 pi (1 + g^2 - 2 g cos(theta))^(3/2) )
```

Source checked: Hillaire, 2015 ("Physically Based and Unified Volumetric Rendering in Frostbite", SIGGRAPH), slides read through a secondary copy. The energy-conserving integral per slice is `(S - S e^{-sigma_t D}) / sigma_t`, which is the accumulation above. The grid size 160 x 90 x 64 is a project proposal, not from the paper. This is the volumetric paper, not the Frostbite FrameGraph in `references.md` [6], which remains unverified.

Grid size: 160 x 90 x 64 froxels (proposal, about 0.9 M cells). Memory: 4 channels x 16-bit float = 7.4 MB per frame. Cost measured in S4.

### 9.3 Clouds (S4)

Slab cloud layer raymarched in the sky shader. Density from fractal Brownian motion (FBM) of value or Perlin noise: sum of octaves with halved amplitude and doubled frequency. Sampling: 32 steps outside, 8 steps refined near the layer (proposal). Light: one march toward the sun per step, or a precomputed light term (proposal, cheaper).

Source checked: Schneider, 2015 (Guerrilla Games, "The Real-time Volumetric Cloudscapes of Horizon Zero Dawn", SIGGRAPH 2015 course). The paper's base shape is a Perlin-Worley noise in a 128^3 3D texture, detail is Worley FBM in a 32^3 texture, and a 2D curl-noise texture distorts it. Our proposal above describes plain Perlin FBM, which is simpler and costs less to write, but it is not what the source does. The texture-based version is the one to build if the cost allows; choose at S4 by measurement.

## 10. Global illumination

Existing GI-lite (`global-illumination.md`) changes only the sun ambient term. It is kept as the first step (Q3, default `false`; strength by screenshot, Q4).

The next step is a choice between three methods. The decision is recorded here, to be taken in S4 by measurement:

| Method | Cost on GTX 1660 | Quality | Decision |
|---|---|---|---|
| Irradiance probes, SH L2, grid aligned with chunks (Q24) | low; update slowly, a few probes per frame | diffuse only, no contact shadows | **preferred first** |
| Screen-space horizon-based AO (SSAO / GTAO) | medium | contact shadows, local | add with probes |
| Ray-traced GI (RT cores) | not available: GTX 1660 has no RT cores (Turing without RT, verified in `references.md`) | high | **excluded** for the GTX 1660 target |

Spherical harmonics: order 2 (9 coefficients per colour channel) is the proposal. Irradiance from SH L2 is evaluated with the cosine lobe convolution weights (Ramamoorthi and Hanrahan, 2001, "An Efficient Representation for Irradiance Environment Maps"). Source checked: the weights are `A0 = pi`, `A1 = 2 pi / 3` (2.094395), `A2 = pi / 4` (0.785398), applied per band as `E = sum A_l * L_lm * Y_lm`. The paper's numbers were read from the paper and a second copy of the thesis chapter.

Probe update: one probe per frame or a few per frame, filtered in time, to keep cost bounded. Proposal.

## 11. Texture compression and quality

### 11.1 Block formats (sizes checked)

| Format | Block | Bytes | Use | Status |
|---|---|---|---|---|
| BC7 | 4x4 | 16 | colour (albedo, emissive) | Source checked (Microsoft Learn, DirectXTex) |
| BC5 | 4x4 | 16 | normals (two channels) | Source checked |
| BC4 | 4x4 | 8 | one channel (roughness, metallic, ao, opacity) | Source checked |

Bits per pixel: BC7 and BC5 are 8 bpp, BC4 is 4 bpp.

### 11.2 Encoder quality measure

PSNR for colour: `PSNR = 10 * log10( MAX^2 / MSE )` with `MAX = 255` and `MSE` over all channels. Thresholds: 40 dB best, 35 dB fast (proposal, not verified; listed in `verification.md`). For normals, the error is measured as the angle between the original and the decoded normal (mean angle), not PSNR. Proposal: threshold 3 degrees mean.

### 11.3 Mip generation

Box filter in linear light (section 1). Normal maps: renormalise after averaging (`n = normalize(sum)`), then the Toksvig correction in 7.4. Known.

### 11.4 Sizes and memory (arithmetic, not measurement)

Per 1024 x 1024 texture with full mip chain (about 4/3 of base): uncompressed RGBA8 = 4 MiB base, about 5.3 MiB with mips. BC7 = 1 MiB base, about 1.33 MiB with mips. The reduction from BCn alone is 4x per colour or normal role and 8x per one-channel role. The saving for a set is therefore between 4x and 8x and depends on the role mix. The figure "6 to 8 times" in `texture-compression.md` is an upper bound, not a measured ratio. Source for block sizes: section 11.1.

## 12. Verification results and open items

Checked in this step (secondary copies where noted; see `verification.md`):

| # | Item | Result |
|---|---|---|
| 1 | Gribb-Hartmann plane extraction (3.1) | Confirmed (secondary copy). Vulkan `near = r2` follows from the [0,1] depth range; spec text not fetched. |
| 2 | Olsson-Assarsson clustered slicing (6.1) | Confirmed by two write-ups; `Z_k = near (far/near)^(k/N)` and the log form agree. |
| 3 | Karis 2013 falloff and GGX form, Heitz 2014 Smith (6.2, 7.1) | Smith height-correlated form confirmed (Filament docs). Falloff not re-fetched. |
| 4 | Toksvig normal-map correction (7.4) | Confirmed: `f_t = |Na| / (|Na| + s (1 - |Na|))` (NVIDIA brief). Year corrected to 2004. |
| 5 | Narkowicz ACES fit (8.1) | Confirmed. Pre-exposure note added (input x 0.6 for the original ACES). |
| 6 | Karis 2014 TAA clamp (8.2) | Confirmed (slides). |
| 7 | Jimenez 2014 dual filter (8.3) | Confirmed by two secondary write-ups. |
| 8 | Height-fog closed form (9.1) | Confirmed (Quilez, "Fog"). |
| 8b | Hillaire 2015 froxel integral (9.2) | Confirmed (secondary read of the slides). Grid size is a proposal. |
| 9 | Schneider 2015 cloud approach (9.3) | Confirmed: Perlin-Worley 128^3, Worley FBM 32^3, curl noise. Our plain-FBM proposal is simpler and is flagged as different. |
| 10 | Ramamoorthi-Hanrahan 2001 SH weights (10) | Confirmed: A0 = pi, A1 = 2.094395, A2 = 0.785398. |
| 11 | Mean-angle normal error, 3 degree threshold (11.2) | Proposal only. |
| 12 | 6–8x compression ratio | Corrected: the figure **is** in `texture-compression.md` (section 2, "about 6 to 8 times"). Per role it is 4x for BC7 and BC5 and 8x for BC4; the set ratio depends on the role mix. Arithmetic for the 12-role set gives about 5.6x (audit). The 6–8x figure is an overestimate unless measured. |

Still open: item 11 (3 degree threshold) is a project proposal, not a source claim. Keep it as a target to measure.

## 13. Summary: decisions

| Area | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| BRDF | GGX + height-correlated Smith + Schlick | Blinn-Phong | physical bound, roughness map |
| Culling | plane extraction, positive vertex | per-triangle | cost |
| LOD | screen-space error, hysteresis | distance table | resolution and FOV independent |
| Light assignment | clustered, log slicing | tiled only (no depth slicing) | depth-sparse scenes |
| Fog | closed-form height fog, then froxel volumetric | ray march per pixel | cost |
| Clouds | slab FBM raymarch | 2D cloud texture | scalable with sun angle |
| GI | probes SH L2 first, SSAO second | ray traced GI | no RT cores on the target |
| Tone | fitted ACES | Reinhard | contrast and hue |
| AA | TAA optional, off by default | MSAA | deferred with many lights; cost measured |
| Colour space | linear light everywhere | sRGB blending | correct mips and lighting |
| Normals | OpenGL convention, BC5 rebuild of z | three-channel | fewer bytes |

---

## Diagrams

Flow diagrams for the algorithms in this document: `diagrams/M1-frustum-culling.svg` to `diagrams/M10-ntc-runtime-gate.svg` (index in `diagrams/README.md`).
