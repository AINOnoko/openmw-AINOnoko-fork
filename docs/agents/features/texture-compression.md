# Texture compression: research, format, tool

Status: design, branch `AINO-render-init`. Part of Stage 0 and the base for S2a (`development-plan.md`). User decision (this stage): textures are compressed. The converter writes the project format.

## 1. Research

Findings, with sources:

- Block compression (BCn) is the standard GPU format. Decoding is in the sampler, so there is no CPU cost at runtime. BC7 is the high-quality colour format; BC5 is the two-channel format for normals; BC4 is the single-channel format [1](https://research.nvidia.com/labs/rtr/neural_texture_compression/), [2](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent).
- The "last word" in research is neural texture compression (NTC). NVIDIA's NTC compresses all material channels together with a small per-material network. Its modes are: Inference on Load (decode to BCn at load, same runtime cost as BCn, saves disk and transfer, not VRAM), Inference on Sample (decode per texel at render time, saves most VRAM), and Inference on Feedback (DirectX 12 only) [3](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent), [4](https://pbxscience.com/nvidias-neural-texture-compression-benchmarked-vram-use-falls-85/), [5](https://deepwiki.com/NVIDIA-RTX/RTXNTC).
- Measured cost of Inference on Sample: about 0.6 to 0.7 ms at 1080p on an RTX 5060, 0.7 to 0.85 ms on an RTX 4060 laptop, per NVIDIA's own tests reported by independent reviewers [3](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent), [4](https://pbxscience.com/nvidias-neural-texture-compression-benchmarked-vram-use-falls-85/). That is 5 to 10 percent of an 8.3 ms frame, on cards faster than our reference.
- NVIDIA's own SDK requirements (checked in `verification.md`): Inference on Load needs Shader Model 6 at minimum (GTX 1000 series validated) and Turing recommended; NTC compression needs Turing at minimum; Inference on Sample is usable on Ada and newer. The SDK lists Vulkan 1.3 as a graphics API requirement [NVIDIA SDK](https://github.com/NVIDIA-RTX/RTXNTC). The reviewers say Inference on Sample is "only viable on the fastest GPUs" [2](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent). The latest SDK release listed is v0.10.1 beta [NVIDIA SDK releases](https://github.com/NVIDIA-RTX/RTXNTC/releases). Inference on Sample also needs Stochastic Texture Filtering and gives visible noise without anti-aliasing [4](https://pbxscience.com/nvidias-neural-texture-compression-benchmarked-vram-use-falls-85/).
- BCn encoders with good quality: `bc7e` (Binomial, Apache 2.0, all eight BC7 modes, ISPC) and `bc7enc_rdo` (Richard Geldreich, the source of `bc7enc`) [6](https://github.com/richgel999/bc7enc), [7](https://docs.rs/rustbcx/latest/rustbcx/). The `bc7enc` README says the single-file encoder supports only some modes and that `bc7e` is better [6](https://github.com/richgel999/bc7enc).
- Vulkan exposes BC support as a device feature (`textureCompressionBC`). When it is on, BC1–BC7 (including the sRGB variants of BC1, BC2, BC3 and BC7) must support sampling and linear filtering [Vulkan spec](https://docs.vulkan.org/refpages/latest/refpages/source/VkPhysicalDeviceFeatures.html). The feature must be checked on the device at run time, not assumed. Coverage per GPU is listed by the community database gpuinfo, to be checked in S2a.
- GL: BPTC (BC7) is core from GL 4.2 and RGTC (BC4 and BC5) from GL 3.0. **Not yet checked against a source** (from memory); to be checked in S2a on the GL path.

## 2. Decision for API 1

| Input role (`texture-sets.md`) | Format | Bytes per texel | Reason |
|---|---|---|---|
| `albedo` | BC7, sRGB | 1 | highest quality colour; sRGB for correct lighting |
| `emissive` | BC7, sRGB | 1 | colour |
| `normal` | BC5, linear | 1 | two channels; Z is rebuilt in the shader |
| `roughness`, `metallic`, `ao`, `height`, `porosity`, `subsurface`, `opacity` | BC4, linear | 0.5 | single channel |
| `detail`, `decal` | BC7 (colour) or BC4 (mask) | 1 or 0.5 | chosen by the converter from the source channels |

Notes:
- `opacity` is a separate BC4 file (decided by the user). Folding it into albedo alpha (BC7) would save a file, but it breaks the one-role-per-file rule (`texture-sets.md`), which holds for the runtime format too.
- Mipmaps are generated for every role, down to 4×4. Normal maps are re-normalised in each mip. Colour mips are filtered in linear light for `albedo` and `emissive` (proposal, to be checked on real textures, Q27).
- Compression quality is set per role in the converter (`--quality fast|normal|best`). The default for `albedo` is `best`.

Size estimate (not measured), 512² material with mips, per material:

| Format | Size |
|---|---|
| Uncompressed RGBA8, 12 roles | about 16 MiB |
| BC7 and BC5 for colour and normals, BC4 for the rest | about 2 to 3 MiB |

The saving depends on the role mix: 4x for colour and normal roles (BC7, BC5), 8x for one-channel roles (BC4). For a typical set it is about 4 to 5 times (estimate, not measured). This brings a 300-material cell from about 4.7 GiB (uncompressed, `performance-audit.md`) to about 1 GiB (estimate). That is within the 3.5 GiB VRAM target.

## 3. Container: KTX2 (decided by the user)

- One KTX2 file per role per material, with all mip levels. KTX2 is the Khronos container for GPU textures; it stores the Vulkan format and the mip chain, and its header can be read with plain tools.
- The user chose KTX2 over DDS (this stage). DDS was the alternative: it works, but its BC7 header is less clear and the format is less standard in Vulkan tools.
- No supercompression in API 1 (Zstandard or Basis). It can be added later as a container option without changing the layout.

## 3a. NTC gate (RTX 30 series and newer)

Decision of the user (Q35): the gate is RTX 30 and newer. This is a product rule, not a technical minimum. The NTC SDK's own minimums are lower for Load (Shader Model 6, Turing) and higher for Sample (Ada). The gate stays at RTX 30+ for release.

Rules, from the user's decision:
- **Compression** (`texconv --ntc load`) runs only when the device passes the gate. On any other GPU the option stops with an error and exit code 1. It does not fall back silently.
- **`--force` (user request, this stage):** `texconv --ntc load --force` skips the device gate in the converter only. It writes NTC data on any GPU the NTC library can run on. Rules for `--force`:
  - It bypasses only our device gate. The NTC library's own checks (driver, library version, Shader Model 6) still apply; if the library refuses, the material fails with exit code 1.
  - It prints one warning per run to stderr, in the report format: `level: warning: message`, for example `warning: ntc: device gate bypassed by --force (GPU: <name>)`. It is never silent.
  - The output is marked in `material.toml` (`ntc_forced = true`, the device name and driver), so a forced file can be told apart later.
  - It does not change the runtime rule below. The game still uses NTC only on passing GPUs; a forced file on an unsupported GPU is written but not used there, except in the debug mode of section 3b.
- **Runtime:** the game uses NTC data only on a device that passes the gate. On all other devices it uses the BCn data in the same KTX2 set. This is why BCn is always written, even with `--ntc load`.
- **Gate check:** NVIDIA vendor ID (0x10DE), and a device whitelist for the RTX 30 series and newer. The check uses the device name and the compute capability: RTX 30 consumer GPUs (3050 to 3090 Ti) are compute capability 8.6 [NVIDIA CUDA GPU table](https://developer.nvidia.com/cuda/gpus). A name alone is not enough. The gate also needs Vulkan 1.3 and a driver with Cooperative Vector support (570 or newer for Vulkan, per the SDK notes [NVIDIA SDK releases](https://github.com/NVIDIA-RTX/RTXNTC/releases)); a device that passes the RTX gate but lacks Vulkan 1.3 is refused for NTC.
- "30 series and newer" is confirmed by the user: RTX 40 and RTX 50 are included.

What the gate means in practice:
- In **Inference on Load** mode the game's runtime texture is BCn in both cases. NTC saves **disk and download size and bus transfer**, not VRAM. The gate limits who gets the smaller files, not the speed. This is the consequence of the mode; it is the user's decision to keep it.
- The reference card for performance (GTX 1660, compute capability 7.5, no Tensor Cores [GTX 1660 overview](https://gpu101.com/nvidia-geforce-gtx-1660-turing-without-ray-tracing/)) is not an RTX 30 card. It cannot test the NTC path. The NTC test (L2 and L3 in section 5) needs an RTX 30 or newer machine.
- The NTC library requires its own version and driver (see the release notes above); the exact versions are checked in S2a.

## 3b. NTC debug mode (test on the GTX 1660)

User request (this stage): the GTX 1660 must be able to run NTC for testing, in debug mode only.

Design:
- **Build:** the mode is compiled only in debug builds (`RelWithDebInfo` and `Release` do not contain it). A release build cannot turn it on.
- **Switch:** a debug setting `texture.ntc_debug = true` (or the command-line flag `--ntc-debug`, debug builds only). Default `false`.
- **Effect:** the runtime uses NTC data on any GPU that the NTC library can run on (Shader Model 6 and Vulkan 1.3 at minimum), including the GTX 1660. The RTX 30+ rule applies only outside the debug mode.
- **Visibility:** while active, the settings window shows `NTC debug: active on <GPU>`, and the log has one line per material: `ntc=debug material=<id> gpu=<name> driver=<version>`. No silent use.
- **Scope:** Inference on Load only. Inference on Sample is not part of the debug mode.
- **Off-switch:** turning the setting off restores the BCn data without a restart if the material set allows it (A8 applies: between frames). Otherwise it says "restart required".

Test on the GTX 1660 (the user's machine), to be run after the code exists:
1. Build a debug build with the mode (`cmake` debug configuration, see `BUILD.md`).
2. Convert a test set with `texconv --ntc load --force`. Keep the warnings.
3. Start the game with `--ntc-debug`. Load one interior and one exterior cell.
4. Record, in `REPORTS.md`: whether the NTC library starts; the number of materials decoded; VRAM with `texture.ntc_debug` on and off; frame time (`frametime`, `performance-and-tools.md`, B2) on and off, for the same camera path; any validation-layer errors.
5. Expected results, not promised: decoding works on the GTX 1660 if its Vulkan 1.3 driver path is usable (it is listed as experimental, `verification.md`). If not, the test records the failure and the reason; that is a result too.

Limits:
- The debug mode says nothing about release behaviour on a GTX 1660. Any release decision needs a separate review.
- Image quality of NTC on the 1660 is checked by eye and by the PSNR test of section 5, not by NVIDIA's numbers.

## 4. Tool: `texcomp` and `texconv`

Unix composition (`render-architecture.md`, principle 4):

- `texcomp` is a native command-line tool. It reads uncompressed RGBA8 with a small header on stdin (width, height, format) and writes BCn blocks to stdout. Its encoder is `bc7e` for BC7 and `rgbcx`-style code for BC4 and BC5. It has one job and no state.
- `texconv` (Python, already in `tools/texconv/`) stays the orchestrator. For each role it: loads the source, makes mips, calls `texcomp`, and writes the KTX2 file with a KTX2 writer (a small Python module with the header and the level index).
- A `--format raw` option keeps the current PNG output for debugging, so the converter can be tested with and without compression.
- Reports keep the format `level: material: message`. Exit 0 or 1, as now.

New options:
- `--quality fast|normal|best`
- `--format ktx2|png` (default `ktx2`)
- `--ntc load` (NTC, Inference on Load: writes NTC data next to the BCn KTX2 files; refuses to run unless the device passes the RTX 30+ gate, section 3a)
- `--force` (only with `--ntc load`): skips the device gate in the converter, with a warning and a mark in `material.toml`; section 3a
- `--max-size N` (existing)

## 5. Tests and acceptance

- L1 (no GPU): the KTX2 writer produces files that a reader can parse back (header, format, level count, sizes); `texcomp` output size equals blocks × bytes per block for every format.
- L1: quality threshold on a set of test images: PSNR of decoded BC7 against the source at least 40 dB for `best`, at least 35 dB for `fast`. The decoder is a reference decoder included in the test tools. The thresholds are a proposal; they are checked before they are fixed.
- L2 (user's machine): `vkGetPhysicalDeviceFormatProperties` reports the BC formats; the game loads a KTX2 texture; a validation run is clean.
- L3 (game): VRAM use of one cell, before and after conversion, written to `REPORTS.md`.

## 6. Decisions

- Container: KTX2 (decided by the user).
- Neural compression (decided by the user): NTC is added to the converter now, as an option, in the mode **Inference on Load** only. **Gate (user, this stage): NTC works only on NVIDIA RTX 30 series and newer.** Older cards, including the GTX 1660 reference card, never use NTC. This mode decodes NTC to BCn when the material is loaded, so the runtime path is the same as BC7/BC5/BC4 and there is no per-frame cost. Its gain is smaller disk size and less transfer over the bus, not less VRAM (`[3]`, `[5]` above). Inference on Sample, which saves VRAM but costs frame time, is not added; it stays a research item after S7.
- Opacity: a separate BC4 file (decided by the user, this stage). It keeps the one-role-per-file rule.

## 7. Not in API 1

- NTC Inference on Sample (any mode other than Load).
- Basis Universal and Zstandard supercompression.
- Texture streaming by mip (planned for M7 with chunk streaming; the KTX2 layout already allows it).
