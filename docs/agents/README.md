# Agent materials

This directory holds everything that AI agents need to work with this repository. The entry point is `AGENTS.md` in the repository root. Read it first.

## Layout

- `REGISTERS.md`: index of all registers.
- `REPORTS.md`: report for the current branch.
- `OPEN_QUESTIONS.md`: unanswered questions, with what would settle each one.
- `features/`: one document per feature. The register of features is `registers/features.md`.
- `registers/`: the registers themselves (see `REGISTERS.md`).

## Branch reports

- Each branch keeps a report in `docs/agents/REPORTS.md`. The report lists everything that was done in the branch: commits, changes, decisions made by the user, and open items.
- When a branch is merged or forked, move the report to `docs/agents/<branch-name>/REPORTS.md`. The full steps for new branches, forks and merges are in `AGENTS.md`, section 10. A branch name with a slash, such as `feature/global-illumination`, creates nested directories: `docs/agents/feature/global-illumination/REPORTS.md`.
- Put an empty `docs/agents/REPORTS.md` in its place.

## Language

All files in `docs/agents/` and `AGENTS.md` are written in English, because agents read them.
