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
  * writes one register per directory, at every depth:
                                             docs/agents/registers/tree/<dir path>/index.md
    (small registers a model can load one at a time; the root is tree/index.md)
  * category registers become indexes: one row per directory that holds files of the category.

Manual registers (instructions.md, reports.md, registers.md) and docs/agents/REGISTERS.md
are not touched by this script. Do not edit generated files by hand: change the rules here
and run the script again.
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTERS_DIR = ROOT / "docs" / "agents" / "registers"
TREE_DIR = REGISTERS_DIR / "tree"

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
    ".resubmitted_merge_requests.txt", "setup.sh",
}

BUILD_DIRS = ("CI/", "scripts/", "cmake/", "docker/", ".github/", ".gitlab/")
TEST_DIRS = ("apps/openmw_tests/", "apps/opencs_tests/", "apps/components_tests/", "apps/benchmarks/")
TOOL_DIRS = (
    "apps/launcher/", "apps/wizard/", "apps/mwiniimporter/", "apps/essimporter/",
    "apps/esmtool/", "apps/bsatool/", "apps/niftest/", "apps/navmeshtool/",
    "apps/bulletobjecttool/", "apps/doc.hpp",
    "tools/",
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


# Generated outputs of this script. They are not project files, so they are never registered.
def is_generated(path: str) -> bool:
    """True for files this script writes. Excluding them keeps the registers stable between runs."""
    if path.startswith("docs/agents/registers/tree/"):
        return True
    if path in ("docs/agents/registers/FILES.md", "docs/agents/registers/structure.md"):
        return True
    return path in {f"docs/agents/registers/{cat_id}.md" for cat_id in CATEGORIES}


def list_files() -> list[str]:
    """All project files git knows about, tracked or not, excluding ignored and generated files."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout
    return sorted({line for line in out.splitlines() if line and not is_generated(line)})


def dir_of(path: str) -> tuple:
    """Directory node of a file as a tuple of path parts, () for root-level files."""
    return tuple(path.split("/")[:-1])


def tree_link(node: tuple) -> str:
    """Path of the directory register, relative to docs/agents/registers/."""
    return "/".join(("tree",) + node + ("index.md",))


def render_category(cat_id: str, files: list[str]) -> str:
    """Index of a category: one row per directory that holds files of this category."""
    title, desc = CATEGORIES[cat_id]
    per_dir: dict[tuple, int] = {}
    for path in files:
        per_dir[dir_of(path)] = per_dir.get(dir_of(path), 0) + 1
    lines = [
        f"# Register: {title}",
        "",
        desc,
        "",
        f"Files: {len(files)} in {len(per_dir)} directories. Generated by `docs/agents/registers/generate.py`. "
        "Do not edit by hand.",
        "",
        "This register is an index. Open the directory register of a row to see its files.",
        "",
        "| Directory | Files of this category | Directory register |",
        "|---|---:|---|",
    ]
    for node in sorted(per_dir):
        name = "/".join(node) + "/" if node else "(root)"
        lines.append(f"| `{name}` | {per_dir[node]} | `registers/{tree_link(node)}` |")
    return "\n".join(lines) + "\n"


def render_files(by_cat: dict[str, list[str]]) -> str:
    total = sum(len(v) for v in by_cat.values())
    lines = [
        "# Register of all project files",
        "",
        f"Every file in the repository, grouped by category. Total: {total}.",
        "Each category also has its own register in `docs/agents/registers/<id>.md`.",
        "This file is large. Search it with grep, never read it whole.",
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


def write_tree(files: list[str]) -> int:
    """Write one register per directory (every depth). Returns the number of registers written."""
    if TREE_DIR.exists():
        shutil.rmtree(TREE_DIR)
    direct: dict[tuple, list[str]] = {(): []}
    for path in files:
        parts = path.split("/")
        dirs = tuple(parts[:-1])
        for k in range(len(dirs) + 1):
            direct.setdefault(dirs[:k], [])
        direct[dirs].append(parts[-1])

    counts: dict[tuple, int] = {}
    for node, names in direct.items():
        for k in range(len(node) + 1):
            counts[node[:k]] = counts.get(node[:k], 0) + len(names)

    children: dict[tuple, list[tuple]] = {}
    for node in direct:
        if node:
            children.setdefault(node[:-1], []).append(node)

    for node, names in direct.items():
        if node:
            title = f"# Directory register: `{'/'.join(node)}/`"
            up = "[Parent directory](../index.md)"
        else:
            title = "# Directory register: repository root"
            up = ""
        lines = [
            title,
            "",
            f"Files in this directory: {len(names)}. Files in this directory and below: {counts[node]}. "
            "Generated by `docs/agents/registers/generate.py`. Do not edit by hand.",
            "",
        ]
        if up:
            lines += [up, ""]
        subs = sorted(children.get(node, []))
        lines.append("## Subdirectories")
        lines.append("")
        if subs:
            lines += ["| Directory | Files below | Register |", "|---|---:|---|"]
            for child in subs:
                cname = child[-1] + "/"
                lines.append(f"| `{cname}` | {counts[child]} | [{cname}]({child[-1]}/index.md) |")
        else:
            lines.append("None.")
        lines += ["", "## Files in this directory", ""]
        if names:
            lines += [f"- `{n}`" for n in sorted(names)]
        else:
            lines.append("None.")
        target = TREE_DIR.joinpath(*node, "index.md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(direct)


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
    n = write_tree(files)
    print(f"directory registers written: {n} (root: registers/tree/index.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
