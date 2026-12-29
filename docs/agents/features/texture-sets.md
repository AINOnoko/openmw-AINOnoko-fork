# Feature: role-based texture sets (proposal v1)

Status: specification v2 (extended PBR), converter updated. Branch `AINO-render-init`. The converter lives in `tools/texconv/`. Nothing in the engine reads this format yet.

## 1. Problem

Morrowind materials use one texture per slot, and the slots are fixed by the NIF file: base, dark, detail, gloss, glow, bump, decal (see `Nif::NiTexturingProperty` and `components/nifosg/nifloader.cpp`). Each slot is a separate file, with its own format and size, and some are missing or wrong for physically based lighting. The renderer has to guess what each one means.

The new layout gives each material one folder. Each file in it has one role, one colour space and one meaning.

## 2. Layout (v2, extended PBR)

Version 2 replaces the packed `orm.png` of v1 with separate files, one file per role (decided by the user).

```
<material>/
    material.toml   plain text: name, sources, conversions, tool version
    albedo.png      RGB, sRGB. Base colour. Always written
    opacity.png     L, linear. Alpha of the base texture. Written only when the base has transparency
    normal.png      RGB, linear. Tangent-space normal, OpenGL convention (+Y up). Written when a bump map exists
    roughness.png   L, linear. Always written (default when no gloss map)
    metallic.png    L, linear. Always written (default 0)
    ao.png          L, linear. Ambient occlusion. Always written (default 1)
    emissive.png    RGB, sRGB. Self-lit colour. Written when a glow map exists
    height.png      L, linear. Height for parallax or displacement. Only from a mapping file (not produced from Morrowind)
    subsurface.png  L, linear. Subsurface amount. Only from a mapping file
    porosity.png    L, linear. Porosity mask. Only from a mapping file
    detail.png      L, linear. Non-PBR detail modulation for tiling. Written when a detail map exists
    decal.png       RGBA, sRGB. Non-PBR overlay. Written when a decal map exists
```

Rules:
- `albedo.png` is the anchor. All other files are resized to its size.
- One role, one file, one colour space. The renderer reads roles by file name, never by suffix or by channel position.
- Always-present files (roughness, metallic, ao) make the renderer's path the same for every material. A missing input becomes a default, and the default is recorded in `material.toml`.
- PNG is the container: lossless and readable by any tool. Block compression (BC5 for normals, BC7 for colour) is a later change of container, not of layout.
- Roles marked "only from a mapping file" come from data the user provides. The converter copies them, it does not create them.

## 3. Mapping from Morrowind slots (v2 heuristics)

| Role | Source slot | Conversion | Default when missing |
|---|---|---|---|
| albedo | base | RGB of base | none: the material is skipped and reported |
| opacity | base | alpha of base, only if it has transparency | no file |
| normal | bump (`_n`) | copy RGB | no file |
| roughness | gloss | `1 - gloss` (gloss high = shiny) | 0.8 |
| metallic | none | none | 0.0 |
| ao | dark | luminance | 1.0 |
| emissive | glow | copy RGB | no file |
| height, subsurface, porosity | mapping file only | copy luminance | no file |
| detail | detail | luminance | no file |
| decal | decal | copy RGBA | no file |

These are heuristics. Morrowind has no metallic, roughness or height data, so the values are guesses. They are recorded in `material.toml` so they can be checked and changed later.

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

Mapping file roles: `base`, `normal`, `gloss`, `dark`, `glow`, `detail`, `decal`, `height`, `subsurface`, `porosity`.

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

## 6. What is not in v2

- Reading slots from NIF files. The v1 tool works from files and names. A later version can use `components/nif` through a small C++ tool, so the slot mapping comes from the model itself.
- Block compression and mipmaps.
- Detecting normal-map convention (OpenGL or DirectX). The v1 tool copies the normal map as is. Check it visually against the current shader (`files/shaders/lib/`) before relying on it.

## 7. Files

- `tools/texconv/texconv.py`
- `tools/texconv/test_texconv.py`
- this document
