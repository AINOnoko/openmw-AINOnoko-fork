#!/usr/bin/env python3
"""texconv: convert Morrowind-style texture sets to role-based folders.

One folder per material. Each file in a folder has one role (see
docs/agents/features/texture-sets.md, section 2). Output lines are
"level: material: message" so they can be filtered with grep.
"""

import argparse
import os
import sys

from PIL import Image

TOOL_VERSION = "1"

# Source suffix for each role (v1 naming convention, section 4).
SUFFIX = {
    "normal": "_n",
    "gloss": "_g",
    "dark": "_dk",
    "glow": "_gl",
    "detail": "_dt",
    "decal": "_dc",
}

IMAGE_EXTENSIONS = (".tga", ".dds", ".png", ".jpg", ".jpeg", ".bmp")

DEFAULT_ROUGHNESS = 0.8
DEFAULT_METALLIC = 0.0
DEFAULT_AO = 1.0


class Report:
    """Collects messages and the overall status."""

    def __init__(self):
        self.lines = []
        self.errors = 0

    def info(self, material, message):
        self.lines.append(f"info: {material}: {message}")

    def warn(self, material, message):
        self.lines.append(f"warning: {material}: {message}")

    def error(self, material, message):
        self.errors += 1
        self.lines.append(f"error: {material}: {message}")

    def print(self, stream=sys.stdout):
        for line in self.lines:
            print(line, file=stream)


def index_sources(directory):
    """Map lowercase file stem to full path for every image in directory."""
    found = {}
    for entry in sorted(os.listdir(directory)):
        stem, ext = os.path.splitext(entry)
        if ext.lower() in IMAGE_EXTENSIONS:
            key = stem.lower()
            # First file wins when two extensions share one stem.
            found.setdefault(key, os.path.join(directory, entry))
    return found


def read_map(path):
    """Read a mapping file: 'material = role:file [role:file ...]' per line.

    Returns {material_lower: {role: file_name}}. Lines starting with '#' are
    comments.
    """
    mapping = {}
    with open(path, "r", encoding="utf-8") as handle:
        for number, raw in enumerate(handle, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"{path}:{number}: expected 'material = role:file'")
            name, rest = line.split("=", 1)
            roles = {}
            for pair in rest.split():
                if ":" not in pair:
                    raise ValueError(f"{path}:{number}: bad pair '{pair}'")
                role, file_name = pair.split(":", 1)
                if role not in SUFFIX and role not in ("base",):
                    raise ValueError(f"{path}:{number}: unknown role '{role}'")
                roles[role] = file_name
            mapping[name.strip().lower()] = roles
    return mapping


def find_slots(material, sources, by_name, mapping):
    """Return {role: path} for one material. The mapping file wins over names."""
    slots = {}
    for role, file_name in mapping.get(material, {}).items():
        path = by_name.get(file_name.lower())
        if path is None:
            raise ValueError(f"mapping for '{material}' names missing file '{file_name}'")
        slots[role] = path
    for role, suffix in SUFFIX.items():
        if role in slots:
            continue
        candidate = sources.get(material + suffix.lower())
        if candidate:
            slots[role] = candidate
    return slots


def load_rgba(path):
    image = Image.open(path)
    image.load()
    return image.convert("RGBA")


def fit(image, size):
    if image.size == size:
        return image
    return image.resize(size, Image.Resampling.LANCZOS)


def clamp_size(size, max_size):
    if not max_size:
        return size
    width, height = size
    scale = min(1.0, max_size / max(width, height))
    return (max(1, round(width * scale)), max(1, round(height * scale)))


def build_material(material, sources, by_name, mapping, out_dir, max_size, dry_run, report):
    """Convert one material. Returns True when the folder was (or would be) written."""
    slots = find_slots(material, sources, by_name, mapping)
    base_path = slots.get("base", sources.get(material))
    if not base_path:
        report.error(material, "no base texture found: skipped")
        return False

    try:
        base = load_rgba(base_path)
    except Exception as exc:  # Pillow raises several types for unreadable files
        report.error(material, f"cannot read base '{os.path.basename(base_path)}': {exc}")
        return False

    size = clamp_size(base.size, max_size)
    base = fit(base, size)
    plan = {"albedo": "copy RGBA from base"}
    outputs = {}

    outputs["albedo"] = base

    # normal: copy RGB from the bump map.
    if "normal" in slots:
        try:
            normal = fit(load_rgba(slots["normal"]), size).convert("RGB")
            outputs["normal"] = normal
            plan["normal"] = "copy RGB from " + os.path.basename(slots["normal"])
        except Exception as exc:
            report.warn(material, f"normal map unreadable, skipped: {exc}")

    # orm: AO from dark, roughness from gloss, metallic constant.
    ao = None
    rough = None
    if "dark" in slots:
        try:
            ao = fit(load_rgba(slots["dark"]), size).convert("L")
        except Exception as exc:
            report.warn(material, f"dark map unreadable, default AO used: {exc}")
    if "gloss" in slots:
        try:
            gloss = fit(load_rgba(slots["gloss"]), size).convert("L")
            rough = gloss.point(lambda v: 255 - v)
        except Exception as exc:
            report.warn(material, f"gloss map unreadable, default roughness used: {exc}")

    ao_img = ao if ao is not None else Image.new("L", size, round(DEFAULT_AO * 255))
    rough_img = rough if rough is not None else Image.new("L", size, round(DEFAULT_ROUGHNESS * 255))
    metal_img = Image.new("L", size, round(DEFAULT_METALLIC * 255))
    outputs["orm"] = Image.merge("RGB", (ao_img, rough_img, metal_img))
    plan["orm"] = (
        ("AO from dark" if ao is not None else "AO default 1.0")
        + ", "
        + ("roughness from gloss" if rough is not None else f"roughness default {DEFAULT_ROUGHNESS}")
        + f", metallic default {DEFAULT_METALLIC}"
    )

    # emissive, detail, decal: optional, one role each.
    if "glow" in slots:
        try:
            outputs["emissive"] = fit(load_rgba(slots["glow"]), size).convert("RGB")
            plan["emissive"] = "copy RGB from glow"
        except Exception as exc:
            report.warn(material, f"glow map unreadable, skipped: {exc}")
    if "detail" in slots:
        try:
            outputs["detail"] = fit(load_rgba(slots["detail"]), size).convert("L")
            plan["detail"] = "luminance of detail"
        except Exception as exc:
            report.warn(material, f"detail map unreadable, skipped: {exc}")
    if "decal" in slots:
        try:
            outputs["decal"] = fit(load_rgba(slots["decal"]), size)
            plan["decal"] = "copy RGBA from decal"
        except Exception as exc:
            report.warn(material, f"decal map unreadable, skipped: {exc}")

    target = os.path.join(out_dir, material)
    if dry_run:
        report.info(material, f"{size[0]}x{size[1]}: " + "; ".join(f"{k} <- {v}" for k, v in plan.items()))
        return True

    os.makedirs(target, exist_ok=True)
    written = []
    for role, image in outputs.items():
        file_name = f"{role}.png"
        image.save(os.path.join(target, file_name))
        written.append(file_name)

    write_manifest(os.path.join(target, "material.toml"), material, base_path, slots, size, plan, written)
    report.info(material, f"written {len(written)} files to {target}")
    return True


def toml_string(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_manifest(path, material, base_path, slots, size, plan, written):
    """Write material.toml as plain text (section 5 of the feature document)."""
    lines = [
        "# Generated by tools/texconv. Do not edit by hand; rerun the tool.",
        f"tool_version = {toml_string(TOOL_VERSION)}",
        f"name = {toml_string(material)}",
        f"width = {size[0]}",
        f"height = {size[1]}",
        "",
        "[sources]",
        f"base = {toml_string(os.path.basename(base_path))}",
    ]
    for role in sorted(slots):
        lines.append(f"{role} = {toml_string(os.path.basename(slots[role]))}")
    lines += ["", "[conversions]"]
    for role in sorted(plan):
        lines.append(f"{role} = {toml_string(plan[role])}")
    lines += ["", "[files]", "written = [" + ", ".join(toml_string(f) for f in sorted(written)) + "]", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def material_names(sources):
    """Materials are the base textures: stems that are not role suffixes."""
    suffixes = tuple(s.lower() for s in SUFFIX.values())
    names = []
    for stem in sources:
        if stem.endswith(suffixes):
            continue
        names.append(stem)
    return sorted(names)


def convert(in_dir, out_dir, map_path=None, max_size=None, dry_run=False):
    report = Report()
    if not os.path.isdir(in_dir):
        report.error("-", f"input directory not found: {in_dir}")
        return report
    sources = index_sources(in_dir)
    by_name = {os.path.basename(p).lower(): p for p in sources.values()}
    mapping = read_map(map_path) if map_path else {}
    names = material_names(sources)
    if not names:
        report.error("-", "no textures found in input directory")
        return report
    for material in names:
        try:
            build_material(material, sources, by_name, mapping, out_dir, max_size, dry_run, report)
        except ValueError as exc:
            report.error(material, str(exc))
    for stem in sorted(sources):
        for role, suffix in SUFFIX.items():
            if stem.endswith(suffix.lower()) and stem[: -len(suffix)] not in sources:
                report.warn(stem, f"{role} file without a base texture: ignored")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert texture sets to role-based folders.")
    parser.add_argument("--in", dest="in_dir", required=True, help="source directory")
    parser.add_argument("--out", dest="out_dir", required=True, help="output directory")
    parser.add_argument("--map", dest="map_path", help="mapping file (see texture-sets.md, section 4)")
    parser.add_argument("--max-size", type=int, default=None, help="downscale the longer side to N pixels")
    parser.add_argument("--dry-run", action="store_true", help="print the plan, write nothing")
    args = parser.parse_args(argv)

    try:
        report = convert(args.in_dir, args.out_dir, args.map_path, args.max_size, args.dry_run)
    except (OSError, ValueError) as exc:
        print(f"error: -: {exc}")
        return 1
    report.print()
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
