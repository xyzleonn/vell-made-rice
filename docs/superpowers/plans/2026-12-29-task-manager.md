# Task Manager Implementation Plan

**Goal:** A panel that shows what uses the machine, and ends apps.

**Spec:** `docs/superpowers/specs/2026-12-29-task-manager-design.md`

## Global Constraints

- Branch `feature/task-manager`; no merge and no push without Leon's word.
- Tests never end a process they did not start: they run with a stand-in for `kill`.
- English interface, Lucide icons, plates and rows from `scale.blood`, no shadows.

## Review Focus

- The list is sorted anew while the pointer is on its way: what is chosen stays chosen, and the bar at the bottom names it.
- A double click on "Force quit" must not confirm itself.
- A process number given to another program between the picture and the click.
- A program started from a terminal has its own window: ending the terminal's row must not hit it.
- No NVIDIA card: the columns stay, with dashes.

## Tasks

- [x] 1. `tasks.blood`: reading (`read_sample`, `parse_stat`, `parse_pmon`, `proc_name`), grouping (`crowds_of`), what may be ended (`aim`), the panel's state (`Tasks`). Tests in `tasks_tests.blood`.
- [x] 2. `tasks_run.blood`: `print_load`, `end_app`, the window and its workers. Commands `load` and `end` in `main.blood`.
- [x] 3. `tasks_view.blood`; the word `tasks` in `control.blood`; `panel.blood`; click in `quick_view.blood`.
- [x] 4. Keys and layer rules in `hypr/hyprland.lua`, README.
- [x] 5. `rice/tests/test_blood_tasks.py`: open, sort, filter, quit, two-click force quit, System refuses.
