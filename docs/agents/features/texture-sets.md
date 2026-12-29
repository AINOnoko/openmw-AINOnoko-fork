# Feature: role-based texture sets (proposal v1)

Status: specification and converter. Branch `AINO-render-init`. The converter lives in `tools/texconv/`. Nothing in the engine reads this format yet.

## 1. Problem

Morrowind materials use one texture per slot, and the slots are fixed by the NIF file: base, dark, detail, gloss, glow, bump, decal (see `Nif::NiTexturingProperty` and `components/nifosg/nifloader.cpp`). Each slot is a separate file, with its own format and size, and some are missing or wrong for physically based lighting. The renderer has to guess what each one means.

The new layout gives each material one folder. Each file in it has one role, one colour space and one meaning.

## 2. Layout (v1)

```
<material>/
    material.toml   plain text: name, source files, conversions, tool version
    albedo.png      RGBA, sRGB. RGB = base colour. A = opacity (alpha test or blend)
    normal.png      RGB, linear. Tangent-space normal, OpenGL convention (+Y up)
    orm.png         RGB, linear. R = ambient occlusion, G = roughness, B = metallic
    emissive.png    RGB, sRGB. Self-lit colour. Written only when a glow map exists
    detail.png      L, linear. Detail modulation for tiling. Written only when a detail map exists
    decal.png       RGBA, sRGB. Overlay. Written only when a decal map exists
```

Rules:
- `albedo.png` is the anchor. All other files are resized to its size.
- Each role has one file name. The renderer reads roles by name, never by suffix.
- PNG is the v1 container: lossless and readable by any tool. Block compression (BC5 for normals, BC7 for colour) is a later step. It is a change of container, not of layout.
- `orm.png` is always written when the material has an albedo. Missing inputs become defaults and are recorded in `material.toml`.

## 3. Mapping from Morrowind slots (v1 heuristics)

| Role | Source slot | Conversion | Default when missing |
|---|---|---|---|
| albedo | base | copy RGBA | none: the material is skipped and reported |
| normal | bump (`_n`) | copy RGB | no file |
| orm R (AO) | dark | luminance | 1.0 |
| orm G (roughness) | gloss | `1 - gloss` (gloss high = shiny) | 0.8 |
| orm B (metallic) | none | none | 0.0 |
| emissive | glow | copy RGB | no file |
| detail | detail | luminance | no file |
| decal | decal | copy RGBA | no file |

These are heuristics. Morrowind has no metallic or roughness data, so the values are guesses. They are recorded in `material.toml` so they can be checked and changed later.

Open for the user (Q27): the metallic default, the roughness default, and whether the dark map is really an ambient-occlusion map. Dark maps in Morrowind may be lightmaps.

## 4. Source naming (v1 convention)

Given a base texture `foo.tga` or `foo.dds`, the converter looks for these files in the same directory (case-insensitive):

| Role | File |
|---|---|
| normal | `foo_n.<ext>` |
| gloss | `foo_g.<ext>` |
| dark | `foo_dk.<ext>` |
| glow | `foo_gl.<ext>` |
| detail | `foo_dt.<ext>` |
| decal | `foo_dc.<ext>` |

When the names do not follow this convention, pass a mapping file (`--map`). It is plain text, one line per material:

```
# material = role:file [role:file ...]
foo = normal:foo_bump.dds gloss:foo_shine.tga
```

Supported input formats: whatever Pillow reads. In practice TGA, PNG and uncompressed or DXT DDS. BC5 and BC7 DDS files are not decoded in v1; they are reported as errors.

## 5. Tool

`tools/texconv/texconv.py`: reads source files, writes one folder per material. Each file has one job.

```
python3 tools/texconv/texconv.py --in <source dir> --out <output dir> [--map <file>] [--max-size N] [--dry-run]
```

- Output lines are `level: material: message`, so `grep` can filter them.
- Exit status 0 when every material converted, 1 when any was skipped or failed.
- `--dry-run` prints the plan (which roles each material gets) and writes nothing.
- Tests: `python3 -m unittest tools/texconv/test_texconv.py`. They use generated images, not game assets.

## 6. What is not in v1

- Reading slots from NIF files. The v1 tool works from files and names. A later version can use `components/nif` through a small C++ tool, so the slot mapping comes from the model itself.
- Block compression and mipmaps.
- Detecting normal-map convention (OpenGL or DirectX). The v1 tool copies the normal map as is. Check it visually against the current shader (`files/shaders/lib/`) before relying on it.

## 7. Files

- `tools/texconv/texconv.py`
- `tools/texconv/test_texconv.py`
- this document
