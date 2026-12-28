# Регистр регистров

Регистры лежат в `docs/agents/registers/`. Все файлы проекта распределены по категориям, у каждой категории свой регистр.

## Общие регистры

| Регистр | Что описывает |
|---|---|
| `docs/agents/registers/FILES.md` | Все файлы репозитория по категориям |

## Регистры категорий проекта (генерируются)

| Регистр | Категория |
|---|---|
| `docs/agents/registers/engine.md` | Движок OpenMW (`apps/openmw/`) |
| `docs/agents/registers/editor.md` | Редактор OpenMW-CS (`apps/opencs/`) |
| `docs/agents/registers/tools.md` | Утилиты и лаунчер |
| `docs/agents/registers/tests.md` | Тесты и бенчмарки |
| `docs/agents/registers/components.md` | Общие компоненты (`components/`) |
| `docs/agents/registers/shaders.md` | Шейдеры (`files/shaders/`) |
| `docs/agents/registers/data.md` | Данные и ресурсы (`files/`) |
| `docs/agents/registers/third-party.md` | Сторонние библиотеки (`extern/`) |
| `docs/agents/registers/build-ci.md` | Сборка, CI и инфраструктура |
| `docs/agents/registers/docs.md` | Документация проекта |
| `docs/agents/registers/agents.md` | Материалы агентов (`AGENTS.md`, `docs/agents/`) |

## Регистры материалов агентов (вручную)

| Регистр | Что описывает |
|---|---|
| `docs/agents/registers/instructions.md` | Инструкции для агентов |
| `docs/agents/registers/reports.md` | Отчёты по веткам |
| `docs/agents/registers/registers.md` | Сами регистры |

## Правила

- Регистры категорий и `FILES.md` генерируются скриптом. После добавления, переименования или удаления любого файла запустите из корня репозитория:

  ```
  python3 docs/agents/registers/generate.py
  ```

- Ручные регистры (`instructions.md`, `reports.md`, `registers.md`) и `REGISTERS.md` правятся вручную, когда меняется состав файлов материалов агентов.
- При добавлении новой категории добавьте её в `CATEGORIES` в `generate.py`, запустите скрипт и добавьте регистр в таблицу выше.
