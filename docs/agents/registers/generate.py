#!/usr/bin/env python3
"""Generator for the project file registers.

Run from the repository root:

    python3 docs/agents/registers/generate.py

What it does:
  * lists every tracked and untracked (but not ignored) file with git;
  * assigns every file to exactly one category (rules in category_of());
  * writes one register per category:        docs/agents/registers/<id>.md
  * writes the flat register of all files:   docs/agents/registers/FILES.md
  * writes the directory decomposition:      docs/agents/registers/structure.md
    (directory tree down to MAX_DEPTH levels; every file is listed under its directory node)

Manual registers (instructions.md, reports.md, registers.md) and docs/agents/REGISTERS.md
are not touched by this script. Do not edit generated files by hand: change the rules here
and run the script again.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTERS_DIR = ROOT / "docs" / "agents" / "registers"

# Directory depth used for the decomposition. Depth 1 = a top-level directory such as "apps".
MAX_DEPTH = 5

# Category id -> (title, description). Order here is the order in FILES.md.
CATEGORIES = {
    "engine": (
        "Game engine (apps/openmw)",
        "Source code of the OpenMW game engine: `apps/openmw/`.",
    ),
    "editor": (
        "Editor OpenMW-CS (apps/opencs)",
        "Source code of the OpenMW Construction Set editor: `apps/opencs/`.",
    ),
    "tools": (
        "Tools and launcher",
        "Launcher, installation wizard, importers and command-line tools: "
        "`apps/launcher`, `apps/wizard`, `apps/mwiniimporter`, `apps/essimporter`, "
        "`apps/esmtool`, `apps/bsatool`, `apps/niftest`, `apps/navmeshtool`, "
        "`apps/bulletobjecttool`, `apps/doc.hpp`.",
    ),
    "tests": (
        "Tests and benchmarks",
        "Unit tests and benchmarks: `apps/openmw_tests`, `apps/opencs_tests`, "
        "`apps/components_tests`, `apps/benchmarks`.",
    ),
    "components": (
        "Shared components (components/)",
        "Libraries used by the engine and the editor: `components/`.",
    ),
    "shaders": (
        "Shaders (files/shaders/)",
        "GLSL rendering shaders: `files/shaders/`.",
    ),
    "data": (
        "Data and resources (files/)",
        "Game data, default configuration, icons and localisation: `files/` without `files/shaders/`.",
    ),
    "third-party": (
        "Third-party libraries (extern/)",
        "External code that is built into the project: `extern/`.",
    ),
    "build-ci": (
        "Build, CI and infrastructure",
        "CMake, build scripts, CI pipelines, Docker, formatting settings, GitHub and GitLab templates.",
    ),
    "docs": (
        "Project documentation",
        "Documentation for people: README files, build guide, contribution guide, manual, changelog.",
    ),
    "agents": (
        "Agent materials",
        "Files for AI agents: `AGENTS.md` and `docs/agents/`.",
    ),
}

# Root-level documentation files.
DOC_ROOT_FILES = {
    "BUILD.md", "CONTRIBUTING.md", "CODESTYLE.md", "CHANGELOG.md",
    "AUTHORS.md", "LICENSE",
}

# Root-level build and infrastructure files.
BUILD_ROOT_FILES = {
    "CMakeLists.txt", ".gitlab-ci.yml", ".readthedocs.yaml", ".clang-format",
    ".clang-tidy", ".editorconfig", ".gitignore", ".git-blame-ignore-revs",
    ".resubmitted_merge_requests.txt",
}

BUILD_DIRS = ("CI/", "scripts/", "cmake/", "docker/", ".github/", ".gitlab/")
TEST_DIRS = ("apps/openmw_tests/", "apps/opencs_tests/", "apps/components_tests/", "apps/benchmarks/")
TOOL_DIRS = (
    "apps/launcher/", "apps/wizard/", "apps/mwiniimporter/", "apps/essimporter/",
    "apps/esmtool/", "apps/bsatool/", "apps/niftest/", "apps/navmeshtool/",
    "apps/bulletobjecttool/", "apps/doc.hpp",
)


def category_of(path: str) -> str:
    """Return the category id of a repository-relative path. Every path gets exactly one category."""
    if path == "AGENTS.md" or path.startswith("docs/agents/"):
        return "agents"
    if path.startswith("docs/") or path.startswith("manual/") or path in DOC_ROOT_FILES:
        return "docs"
    if path.startswith(TEST_DIRS):
        return "tests"
    if path.startswith("apps/opencs/"):
        return "editor"
    if path.startswith("apps/openmw/"):
        return "engine"
    if path.startswith(TOOL_DIRS):
        return "tools"
    if path.startswith("components/"):
        return "components"
    if path.startswith("files/shaders/"):
        return "shaders"
    if path.startswith("files/"):
        return "data"
    if path.startswith("extern/"):
        return "third-party"
    if path.startswith(BUILD_DIRS) or path in BUILD_ROOT_FILES:
        return "build-ci"
    if path.startswith("README") and path.endswith(".md"):
        return "docs"
    if path.startswith("apps/"):
        return "tools"
    raise SystemExit(f"No category for file: {path}")


def list_files() -> list[str]:
    """All files git knows about, tracked or not, excluding ignored files."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout
    return sorted({line for line in out.splitlines() if line})


def render_category(cat_id: str, files: list[str]) -> str:
    title, desc = CATEGORIES[cat_id]
    lines = [
        f"# Register: {title}",
        "",
        desc,
        "",
        f"Files: {len(files)}. Generated by `docs/agents/registers/generate.py`. Do not edit by hand.",
        "",
        "| # | File |",
        "|---:|---|",
    ]
    for i, path in enumerate(files, 1):
        lines.append(f"| {i} | `{path}` |")
    return "\n".join(lines) + "\n"


def render_files(by_cat: dict[str, list[str]]) -> str:
    total = sum(len(v) for v in by_cat.values())
    lines = [
        "# Register of all project files",
        "",
        f"Every file in the repository, grouped by category. Total: {total}.",
        "Each category also has its own register in `docs/agents/registers/<id>.md`.",
        "Generated by `docs/agents/registers/generate.py`. Do not edit by hand.",
        "",
        "| Category | Register | Files |",
        "|---|---|---:|",
    ]
    for cat_id, (title, _) in CATEGORIES.items():
        lines.append(f"| {title} | `registers/{cat_id}.md` | {len(by_cat.get(cat_id, []))} |")
    for cat_id, (title, _) in CATEGORIES.items():
        files = by_cat.get(cat_id, [])
        lines += ["", f"## {title}", "", f"Register: `registers/{cat_id}.md`", "", "| # | File |", "|---:|---|"]
        for i, path in enumerate(files, 1):
            lines.append(f"| {i} | `{path}` |")
    return "\n".join(lines) + "\n"


def build_tree(files: list[str]):
    """Split files into directory nodes of depth <= MAX_DEPTH.

    A file deeper than MAX_DEPTH is attached to its depth-MAX_DEPTH ancestor, and its
    remaining path is kept as the displayed name, so every file appears exactly once.
    """
    nodes: dict[tuple, list[str]] = {(): []}
    for f in files:
        parts = tuple(f.split("/"))
        dirs = parts[:-1]
        depth = min(len(dirs), MAX_DEPTH)
        for d in range(1, depth + 1):
            nodes.setdefault(dirs[:d], [])
        nodes[dirs[:depth]].append("/".join(parts[depth:]))

    counts: dict[tuple, int] = {}
    for node, names in nodes.items():
        for k in range(len(node) + 1):
            counts[node[:k]] = counts.get(node[:k], 0) + len(names)

    children: dict[tuple, list[tuple]] = {}
    for node in nodes:
        if node:
            children.setdefault(node[:-1], []).append(node)
    return nodes, counts, children


def render_structure(files: list[str]) -> str:
    nodes, counts, children = build_tree(files)
    lines = [
        "# Project structure (directory decomposition)",
        "",
        f"Directory tree down to level {MAX_DEPTH}. Level 1 is a top-level directory such as `apps`; "
        "level 2 is `apps/openmw`, and so on. Each node shows its total file count and the files "
        "stored directly in it. Files deeper than level "
        f"{MAX_DEPTH} are listed under their level-{MAX_DEPTH} node with the remaining path.",
        "",
        f"Total files: {len(files)}. Generated by `docs/agents/registers/generate.py`. Do not edit by hand.",
        "",
    ]

    def walk(parent: tuple, indent: str) -> None:
        for child in sorted(children.get(parent, [])):
            lines.append(f"{indent}- `{'/'.join(child)}/` ({counts[child]} files, level {len(child)})")
            direct = sorted(nodes[child])
            if direct:
                shown = ", ".join(f"`{name}`" for name in direct)
                lines.append(f"{indent}  - Files: {shown}")
            walk(child, indent + "  ")

    root_files = sorted(nodes[()])
    lines.append(f"- Root files ({len(root_files)}): " + ", ".join(f"`{n}`" for n in root_files))
    walk((), "")
    return "\n".join(lines) + "\n"


def main() -> int:
    files = list_files()
    by_cat: dict[str, list[str]] = {cat_id: [] for cat_id in CATEGORIES}
    for path in files:
        by_cat[category_of(path)].append(path)

    for cat_id in CATEGORIES:
        cat_files = by_cat[cat_id]
        (REGISTERS_DIR / f"{cat_id}.md").write_text(render_category(cat_id, cat_files), encoding="utf-8")
        print(f"{cat_id}: {len(cat_files)}")

    (REGISTERS_DIR / "FILES.md").write_text(render_files(by_cat), encoding="utf-8")
    (REGISTERS_DIR / "structure.md").write_text(render_structure(files), encoding="utf-8")
    print(f"FILES.md and structure.md written ({len(files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
