# Performance budgets and Unix-style tools

Status: design, branch `AINO-render-init`. Part of Stage 0. Target hardware and goal: `render-architecture.md`, section 0 and Q18 (mid-range PC, 1080p, 60 FPS). Reference GPU: GeForce GTX 1660. It supports OpenGL 4.6, so GL 4.3 from Q16 is met. Its Vulkan 1.3 support is listed by NVIDIA, but Turing is marked experimental in the driver notes (`references.md`, section 7). Every Vulkan result on this card is therefore measured, not assumed.

Two requirements from the user, treated as equal to image quality:
1. The renderer is optimised. Every stage has a measured budget.
2. The design follows the Unix way. Small tools, text in and out, composition by pipes.

---

## Part A. Performance

### A1. Frame budget at 120 FPS

The target is 120 FPS on the reference GPU (user decision, this stage). A frame is 8.33 ms. The earlier 60 FPS budget (16.67 ms) is withdrawn. Every number below is a target to be measured; none is measured yet.

CPU and GPU run in parallel (the GPU works on frame N while the CPU prepares frame N+1), so the two budgets are not added together.

| Part | Budget | Notes |
|---|---|---|
| CPU, render thread (scene description, culling, command recording) | 2.5 ms | Must not grow with the number of draws; see A3. |
| CPU, game (AI, physics, scripts, scene update) | 5.0 ms | Not owned by this renderer. Must be measured in OpenMW on the reference cell set. A budget that is not met here is a game problem, but it still stops the 120 FPS target. |
| CPU, streaming threads | not on the frame | Loaders run in the background (`algorithms.md`, A3). |
| GPU, total | 7.0 ms | Includes post chain, UI and present. |
| Headroom | about 0.5 ms | Vsync jitter and frame pacing. |

GPU split (targets, one per pass, reported by the frame graph, see B2):

| Pass | Target |
|---|---|
| Depth pre-pass | 0.5 ms |
| Shadow maps | 1.2 ms |
| Cluster build and cull compute | 0.4 ms |
| Opaque (forward) + lights | 2.2 ms |
| GI terms | 0.3 ms |
| Sky, water, transparent | 0.8 ms |
| SSAO and SSR (quality presets, `performance-audit.md`, section 3) | 0.5 ms on Medium; off on Low |
| Post chain (fog, clouds, tonemap, AA) | 1.0 ms |
| UI | 0.2 ms |
| Everything else | 0.4 ms |
| **Sum** | **7.5 ms** |

The sum is above 7.0 ms. This is intentional and shows the problem: the default preset does not fit 120 FPS on paper. Either a row shrinks (SSAO, SSR and clouds run at reduced resolution), or the default preset drops a feature. The choice is recorded in `performance-audit.md` after the first measurement on the GTX 1660. Until then the 120 FPS target is not proven.

Rule until the first measurement (threshold decision, this stage): the default preset is **Low**, because it is the only one whose stated rows sum to the GPU budget (6.7 ms of 7.0 ms). Medium is enabled as default only when its measured sum is at most 7.0 ms. High is not a 120 FPS preset on GTX 1660 unless the measurement says otherwise. Q32 stays open for the exact figures.

If a pass goes over its target, it is listed in the stage report and is not hidden by raising the budget.

### A2. Memory budget

GTX 1660 has 6 GB of VRAM (the common desktop version). Targets:
- VRAM for the renderer, not counting the swapchain: 3.5 GB at most, so the game does not swap on a 6 GB card.
- Host RAM for streaming queues: a fixed cap set by the quality preset.
- Shader cache on disk: keyed by source hash. Rebuilt only for changed sources.

### A3. Measures from the design, with the reason

| Measure | Where | Why |
|---|---|---|
| Frustum culling on the CPU before sorting | `renderer`, A1 step 6 | Fewer draws reach the GPU. |
| Sort by pipeline, material, depth; batch by mesh buffer | `renderer`, A5 | Fewer state changes. |
| Bindless textures (Q21) | `rhi`, `renderer` | Material changes do not need a new descriptor set. |
| Instancing for groundcover and repeated statics | `renderer` | Thousands of identical draws become one. |
| Clustered lighting in compute | `renderer` | Cost grows with lights per cluster, not with lights times pixels. |
| LOD with hysteresis (A2 in `algorithms.md`) | `renderer` | Fewer triangles and no flicker. |
| Chunk streaming with a per-frame upload budget | loaders, `renderer` | No frame spikes from disk or upload. |
| No allocation in the frame loop | all modules | Allocation spikes cause stutter. Buffers are reused. |
| Staging buffers reused, not created each frame | `rhi` | Creating buffers is slow. |
| Transient resources reused by lifetime | `framegraph` | Less VRAM for the post chain. |
| Shader cache keyed by source hash, defines and pack version | `shaderc` | Startup time, and no stale shader after a define or pack change. |
| GI kept to about ten ALU operations per fragment, no texture fetch | `gi.glsl` | Q15 measures it; the cost is written in `global-illumination.md`. |
| Pipeline cache on disk, pipelines created asynchronously | `rhi` | Avoids stalls on first use of a material (NVIDIA practice, `references.md`, section 4). |
| Specialization constants instead of shader permutations | `shaderc`, shader packs | Fewer compiled variants to ship and to cache. |
| One command buffer and one queue submit per frame to start with | `rhi`, `renderer` | Many small submits cost CPU time; measure before splitting. |

### A4. How speed is measured

- Timestamp queries per pass, written by the frame graph (B2). Read back with a delay of two frames, so the CPU never waits for the GPU.
- CPU time per frame section (scene, cull, sort, record, submit, UI) using a timer around each section.
- Both are written to the log in the format of B1.
- Statistics (median, 95th and 99th percentile) are computed by the tool `frametime` (B3). Averages are not used for the gate, because they hide stutter.

Gate for each stage from S3 on (`development-plan.md`, section 4):
- median frame time within 8.33 ms (120 FPS) for the default preset, or the preset's own target;
- 99th percentile frame time at most 10 ms in a standard scene during the transition (an interior and an exterior, fixed camera path, both listed in the stage report). The release target is 8.33 ms, the 120 FPS target. The gap is closed before release;
- no pass over its target without a note in `REPORTS.md`.

### A5. Current GI cost (Q15)

Q15 is the first real measurement. The method is in A4. Result goes into `global-illumination.md` section 8 and `REPORTS.md`. If the cost is above 0.5 ms, a compile-time switch is added before the next stage (the question stays open until then).

---

## Part B. Unix way

### B1. Rules for every tool and every log

These rules extend principle 4 of `render-architecture.md`:

1. **One tool, one job.** A tool does one thing, and its name says what it is.
2. **Text in, text out.** Inputs are files or stdin. Output is plain text on stdout. Diagnostics go to stderr.
3. **One record per line.** Records are `key=value` pairs, space separated, with a fixed key set per record type. Example:
   ```
   frame=18231 cpu_ms=5.84 gpu_ms=10.92 draws=1840 batches=212
   pass=shadow gpu_ms=1.94
   ```
4. **Exit codes.** 0 for success, 1 for errors found in the input, 2 for usage errors. Scripts depend on these.
5. **Composable.** Output can be piped to `grep`, `awk`, `sort`, `head`. Nothing needs a special viewer.
6. **No interactive prompts.** Everything is an argument or an environment variable. Every tool works in CI and in a script.
7. **Silent on success** unless asked with `-v`.

### B2. Tools

| Tool | Reads | Writes | Used in |
|---|---|---|---|
| `frametime` | frame log lines (stdin) | median, p95, p99 per field, one line each | A4, stage gates |
| `passtime` | `pass=` lines (stdin) | per-pass median and p99, sorted by cost | A1 table |
| `rendercap` | a running game, on request | one line per render item of one frame | debugging; `grep` for a mesh or a material |
| `drawstat` | `rendercap` output | draw and batch counts per pass and per material | A3, batching checks |
| `shaderc` | one GLSL file | one SPIR-V file, exit code | build, shader cache |
| `packcheck` | a pack directory | `file:line: message` | shader packs (`algorithms.md`, A6) |
| `texconv` | a directory of textures | one folder per material, `level: material: message` | exists (`tools/texconv`) |
| `framedump` (later) | a frame capture | text per draw | M6 and later |

Example use, with no GUI:

```bash
./openmw --log-frames | frametime                 # median and percentiles
./openmw --log-frames | passtime | head -5       # the five most costly passes
rendercap --frame 1000 | drawstat | sort -k3 -n  # where the draws come from
packcheck packs/photon && echo ok
texconv --in textures/ --out out/ --dry-run 2>&1 | grep -c '^error:'
```

The first two tools are small. `frametime` and `passtime` can be written in `awk` or as short Python scripts in `tools/perf/`. The choice is made when the stage starts, and both forms must give the same output.

### B3. Where the tools live

- `tools/` for every command-line tool: `tools/texconv/`, `tools/shaderc/`, `tools/packcheck/`, `tools/perf/` (`frametime`, `passtime`, `drawstat`).
- Each tool has its own test, using a small input file in `tools/<name>/testdata/`, so the test needs no game and no GPU. This is L1 in `development-plan.md`, section 3.

### B4. What this means for the modules

- The renderer writes its statistics as text records. It does not have a display, a graph or a viewer built in.
- A planned engine option `--log-frames` (not implemented yet) would be the only switch for this. It sends the records of B1 to stdout or to a file.
- A module that needs debug output adds a record type, not a special print.

---

## Part C. Changes to other documents

- `development-plan.md`: section 4 (stage gates) links to A4 and the gate of this document. Tools in section 2.7 are in `tools/` (B3).
- `render-architecture.md`: principle 4 links to B1. The budgets in A1 are the target for milestones M2 to M7.
- `global-illumination.md`: section 8 receives the Q15 result when it is measured.

## Part D. Open points

- The exact frame-log format (field names) is fixed in the stage that writes it. The first version is the one in B1, and it changes only through this document.
- The choice of `awk` or Python for `frametime` and `passtime` is made at the start of S1 and written down here.
- Targets in A1 and A2 are to be checked on the reference GTX 1660 first. If the first measurement is far off, the budget is revised in this document, with the measurement attached.
