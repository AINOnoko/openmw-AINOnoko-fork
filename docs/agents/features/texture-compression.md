# Texture compression: research, format, tool

Status: design, branch `AINO-render-init`. Part of Stage 0 and the base for S2a (`development-plan.md`). User decision (this stage): textures are compressed. The converter writes the project format.

## 1. Research

Findings, with sources:

- Block compression (BCn) is the standard GPU format. Decoding is in the sampler, so there is no CPU cost at runtime. BC7 is the high-quality colour format; BC5 is the two-channel format for normals; BC4 is the single-channel format [1](https://research.nvidia.com/labs/rtr/neural_texture_compression/), [2](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent).
- The "last word" in research is neural texture compression (NTC). NVIDIA's NTC compresses all material channels together with a small per-material network. Its modes are: Inference on Load (decode to BCn at load, same runtime cost as BCn, saves disk and transfer, not VRAM), Inference on Sample (decode per texel at render time, saves most VRAM), and Inference on Feedback (DirectX 12 only) [3](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent), [4](https://pbxscience.com/nvidias-neural-texture-compression-benchmarked-vram-use-falls-85/), [5](https://deepwiki.com/NVIDIA-RTX/RTXNTC).
- Measured cost of Inference on Sample: about 0.6 to 0.7 ms at 1080p on an RTX 5060, 0.7 to 0.85 ms on an RTX 4060 laptop, per NVIDIA's own tests reported by independent reviewers [3](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent), [4](https://pbxscience.com/nvidias-neural-texture-compression-benchmarked-vram-use-falls-85/). That is 5 to 10 percent of an 8.3 ms frame, on cards faster than our reference.
- NTC's minimum GPU is an RTX 20-series card, and the reviewers say Inference on Sample is "only viable on the fastest GPUs" [2](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent), [5](https://deepwiki.com/NVIDIA-RTX/RTXNTC). The NTC library is at version 0.9.2, beta [5](https://deepwiki.com/NVIDIA-RTX/RTXNTC). Inference on Sample also needs Stochastic Texture Filtering and gives visible noise without anti-aliasing [4](https://pbxscience.com/nvidias-neural-texture-compression-benchmarked-vram-use-falls-85/).
- BCn encoders with good quality: `bc7e` (Binomial, Apache 2.0, all eight BC7 modes, ISPC) and `bc7enc_rdo` (Richard Geldreich, the source of `bc7enc`) [6](https://github.com/richgel999/bc7enc), [7](https://docs.rs/rustbcx/latest/rustbcx/). The `bc7enc` README says the single-file encoder supports only some modes and that `bc7e` is better [6](https://github.com/richgel999/bc7enc).
- Vulkan exposes BC support as a device feature (`textureCompressionBC`). On NVIDIA the BC formats are supported on all cards we target (from the Vulkan specification; not fetched in this session).
- GL: BPTC (BC7) is core from GL 4.2 and RGTC (BC4 and BC5) from GL 3.0 (from memory of the GL specifications; to be checked in S2a on the GL path).

## 2. Decision for API 1

| Input role (`texture-sets.md`) | Format | Bytes per texel | Reason |
|---|---|---|---|
| `albedo` | BC7, sRGB | 1 | highest quality colour; sRGB for correct lighting |
| `emissive` | BC7, sRGB | 1 | colour |
| `normal` | BC5, linear | 1 | two channels; Z is rebuilt in the shader |
| `roughness`, `metallic`, `ao`, `height`, `porosity`, `subsurface`, `opacity` | BC4, linear | 0.5 | single channel |
| `detail`, `decal` | BC7 (colour) or BC4 (mask) | 1 or 0.5 | chosen by the converter from the source channels |

Notes:
- `opacity` is a separate BC4 file. Folding it into albedo alpha (BC7) would save a file, but it breaks the one-role-per-file rule (`texture-sets.md`). That rule holds for the runtime format too. This is a proposal; the user can overrule it.
- Mipmaps are generated for every role, down to 4×4. Normal maps are re-normalised in each mip. Colour mips are filtered in linear light for `albedo` and `emissive` (proposal, to be checked on real textures, Q27).
- Compression quality is set per role in the converter (`--quality fast|normal|best`). The default for `albedo` is `best`.

Size estimate (not measured), 512² material with mips, per material:

| Format | Size |
|---|---|
| Uncompressed RGBA8, 12 roles | about 16 MiB |
| BC7 and BC5 for colour and normals, BC4 for the rest | about 2 to 3 MiB |

The saving is about 6 to 8 times. This brings a 300-material cell from about 4.7 GiB (uncompressed, `performance-audit.md`) to about 1 GiB (estimate). That is within the 3.5 GiB VRAM target.

## 3. Container: KTX2 (decided by the user)

- One KTX2 file per role per material, with all mip levels. KTX2 is the Khronos container for GPU textures; it stores the Vulkan format and the mip chain, and its header can be read with plain tools.
- The user chose KTX2 over DDS (this stage). DDS was the alternative: it works, but its BC7 header is less clear and the format is less standard in Vulkan tools.
- No supercompression in API 1 (Zstandard or Basis). It can be added later as a container option without changing the layout.

## 3a. NTC gate (RTX 30 series and newer)

Rules, from the user's decision:
- **Compression** (`texconv --ntc load`) runs only when the device passes the gate. On any other GPU the option stops with an error and exit code 1. It does not fall back silently.
- **Runtime:** the game uses NTC data only on a device that passes the gate. On all other devices it uses the BCn data in the same KTX2 set. This is why BCn is always written, even with `--ntc load`.
- **Gate check:** NVIDIA vendor ID (0x10DE), and a device whitelist for the RTX 30 series and newer. The check is on the device name and the compute capability (Ampere consumer GPUs are compute capability 8.6, from memory; to check on the user's machine in S2a). A name alone is not enough.
- "30 series and newer" is our reading of "only from the 30 series". RTX 40 and RTX 50 are included. Tell the user if this is not what was meant.

What the gate means in practice:
- In **Inference on Load** mode the game's runtime texture is BCn in both cases. NTC saves **disk and download size and bus transfer**, not VRAM. The gate limits who gets the smaller files, not the speed. This is the consequence of the mode; it is the user's decision to keep it.
- The reference card for performance (GTX 1660) is not an RTX 30 card. It cannot test the NTC path. The NTC test (L2 and L3 in section 5) needs an RTX 30 or newer machine.
- The NTC library requires its own version and driver; the exact versions are checked in S2a.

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
- `--max-size N` (existing)

## 5. Tests and acceptance

- L1 (no GPU): the KTX2 writer produces files that a reader can parse back (header, format, level count, sizes); `texcomp` output size equals blocks × bytes per block for every format.
- L1: quality threshold on a set of test images: PSNR of decoded BC7 against the source at least 40 dB for `best`, at least 35 dB for `fast`. The decoder is a reference decoder included in the test tools. The thresholds are a proposal; they are checked before they are fixed.
- L2 (user's machine): `vkGetPhysicalDeviceFormatProperties` reports the BC formats; the game loads a KTX2 texture; a validation run is clean.
- L3 (game): VRAM use of one cell, before and after conversion, written to `REPORTS.md`.

## 6. Decisions

- Container: KTX2 (decided by the user).
- Neural compression (decided by the user): NTC is added to the converter now, as an option, in the mode **Inference on Load** only. **Gate (user, this stage): NTC works only on NVIDIA RTX 30 series and newer.** Older cards, including the GTX 1660 reference card, never use NTC. This mode decodes NTC to BCn when the material is loaded, so the runtime path is the same as BC7/BC5/BC4 and there is no per-frame cost. Its gain is smaller disk size and less transfer over the bus, not less VRAM (`[3]`, `[5]` above). Inference on Sample, which saves VRAM but costs frame time, is not added; it stays a research item after S7.
- Opacity as a separate BC4 file (proposal, not yet confirmed) or folded into albedo alpha. Still open, not yet recorded as a question.

## 7. Not in API 1

- NTC Inference on Sample (any mode other than Load).
- Basis Universal and Zstandard supercompression.
- Texture streaming by mip (planned for M7 with chunk streaming; the KTX2 layout already allows it).
