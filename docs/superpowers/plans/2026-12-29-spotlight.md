# Spotlight Implementation Plan

**Goal:** The launcher finds settings and actions and ends apps.

**Architecture:** Lists and matching in a file without windows and processes; the launcher makes rows of them; what a row does goes through `Panel.asked` to the function that also serves orders from outside.

**Spec:** `docs/superpowers/specs/2026-12-29-spotlight-design.md`

## Review Focus

- A held Enter must not confirm a restart.
- An answer that arrives late must not put another row under a confirmation.
- `quit` alone lists nothing to end; `quit x` never offers "System".
- App names that are also words of a setting (`terminal`, `browser`, `files`) keep the app on top.
- An app that cannot be ended is reported, though no panel is open.

## Tasks

- [x] **1: Lists and matching.** `shell/bar/offers.blood`, `offers_tests.blood`: `Offer`, `actions()`, `setting_offers()`, `fit_offers(list, q)`, `end_words(q) -> Option<(bool, str)>`.
- [x] **2: Rows and the second Enter.** `launcher.blood`, `launcher_view.blood`, `launcher_tests.blood`: `Act.Order`, `Act.Leave`, `Act.Run`, `Act.End`; `Row.sure`; `Launcher.is_armed(at)`, `Launcher.tick(now)`.
- [x] **3: Carrying out.** `launcher_run.blood`, `panel.blood`, `main.blood`, `tasks_run.blood`: worker for the running apps, `Panel.asked`, one `carry_out` for both ways.
- [x] **4: Whole program.** `rice/tests/test_blood_spotlight.py` with stand-ins for `systemctl`, `loginctl`, `hyprshutdown`, `makoctl`, `kill`.
- [x] **5: README, all tests, pictures, commit.**
