#!/usr/bin/env python3
"""Генератор регистров файлов проекта.

Запуск из корня репозитория:
    python3 docs/agents/registers/generate.py

Что делает:
  * берёт все отслеживаемые и неотслеживаемые (но не игнорируемые) файлы через git;
  * относит каждый файл ровно к одной категории по правилам ниже;
  * пишет регистр каждой категории в docs/agents/registers/<id>.md;
  * пишет общий регистр docs/agents/registers/FILES.md.

Ручные регистры (instructions.md, reports.md, registers.md) и docs/agents/REGISTERS.md
генератор не трогает. Не редактируйте сгенерированные файлы вручную: правьте правила здесь.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTERS_DIR = ROOT / "docs" / "agents" / "registers"

# Порядок категорий в общем регистре. id -> (заголовок, описание)
CATEGORIES = {
    "engine": (
        "Движок OpenMW",
        "Исходный код игрового движка: `apps/openmw/`.",
    ),
    "editor": (
        "Редактор OpenMW-CS",
        "Исходный код редактора: `apps/opencs/`.",
    ),
    "tools": (
        "Утилиты и лаунчер",
        "Лаунчер, мастер установки, импортёры и инструменты: `apps/launcher`, `apps/wizard`, `apps/mwiniimporter`, `apps/essimporter`, `apps/esmtool`, `apps/bsatool`, `apps/niftest`, `apps/navmeshtool`, `apps/bulletobjecttool`, `apps/doc.hpp`.",
    ),
    "tests": (
        "Тесты и бенчмарки",
        "Модульные тесты и бенчмарки: `apps/openmw_tests`, `apps/opencs_tests`, `apps/components_tests`, `apps/benchmarks`.",
    ),
    "components": (
        "Общие компоненты",
        "Библиотеки, которые используют движок и редактор: `components/`.",
    ),
    "shaders": (
        "Шейдеры",
        "GLSL-шейдеры рендеринга: `files/shaders/`.",
    ),
    "data": (
        "Данные и ресурсы",
        "Игровые данные, конфигурации по умолчанию, иконки и локализация: `files/` без `files/shaders/`.",
    ),
    "third-party": (
        "Сторонние библиотеки",
        "Внешний код, подключаемый в сборку: `extern/`.",
    ),
    "build-ci": (
        "Сборка, CI и инфраструктура",
        "CMake, скрипты сборки, CI, Docker, настройки форматирования и шаблоны GitHub/GitLab.",
    ),
    "docs": (
        "Документация проекта",
        "Документация для людей: README, сборка, вклад в проект, руководство, история изменений.",
    ),
    "agents": (
        "Материалы агентов",
        "Файлы для ИИ-агентов: `AGENTS.md` и `docs/agents/`.",
    ),
}

# Корневые файлы документации
DOC_ROOT_FILES = {
    "BUILD.md", "CONTRIBUTING.md", "CODESTYLE.md", "CHANGELOG.md",
    "AUTHORS.md", "LICENSE",
}

# Корневые файлы сборки и инфраструктуры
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
    raise SystemExit(f"Нет категории для файла: {path}")


def list_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout
    return sorted({line for line in out.splitlines() if line})


def render_category(cat_id: str, files: list[str]) -> str:
    title, desc = CATEGORIES[cat_id]
    lines = [
        f"# Регистр категории «{title}»",
        "",
        desc,
        "",
        f"Файлов: {len(files)}. Сгенерировано `docs/agents/registers/generate.py`, не редактируйте вручную.",
        "",
        "| № | Файл |",
        "|---:|---|",
    ]
    for i, path in enumerate(files, 1):
        lines.append(f"| {i} | `{path}` |")
    return "\n".join(lines) + "\n"


def render_files(by_cat: dict[str, list[str]]) -> str:
    total = sum(len(v) for v in by_cat.values())
    lines = [
        "# Общий регистр файлов проекта",
        "",
        f"Все файлы репозитория по категориям. Всего: {total}.",
        "Каждая категория имеет свой регистр в `docs/agents/registers/<id>.md`.",
        "Сгенерировано `docs/agents/registers/generate.py`, не редактируйте вручную.",
        "",
        "| Категория | Регистр | Файлов |",
        "|---|---|---:|",
    ]
    for cat_id, (title, _) in CATEGORIES.items():
        lines.append(f"| {title} | `registers/{cat_id}.md` | {len(by_cat.get(cat_id, []))} |")
    for cat_id, (title, _) in CATEGORIES.items():
        files = by_cat.get(cat_id, [])
        lines += ["", f"## {title}", "", f"Регистр: `registers/{cat_id}.md`", "", "| № | Файл |", "|---:|---|"]
        for i, path in enumerate(files, 1):
            lines.append(f"| {i} | `{path}` |")
    return "\n".join(lines) + "\n"


def main() -> int:
    by_cat: dict[str, list[str]] = {cat_id: [] for cat_id in CATEGORIES}
    for path in list_files():
        by_cat[category_of(path)].append(path)

    for cat_id in CATEGORIES:
        files = by_cat[cat_id]
        (REGISTERS_DIR / f"{cat_id}.md").write_text(render_category(cat_id, files), encoding="utf-8")
        print(f"{cat_id}: {len(files)}")

    (REGISTERS_DIR / "FILES.md").write_text(render_files(by_cat), encoding="utf-8")
    print("FILES.md written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
