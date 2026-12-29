# No Shadows, Less Memory Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The shell draws no shadows, windows have none by default, and background programs nobody uses hold no memory.

**Architecture:** Every panel takes its plate from `plate_of` in `shell/bar/scale.blood`; only the inbox cards and the desktop widgets set their own shadow. Memory is measured in a second, nested Hyprland, never by changing the running one.

**Tech Stack:** Blood 0.0.23, Python `unittest` on headless Sway, Hyprland 0.57 (Lua config).

**Spec:** `docs/superpowers/specs/2026-12-29-no-shadows-less-ram-design.md`

## Global Constraints

- Work on `fix/shadows-and-ram` in its own worktree. Another session has uncommitted work in the main checkout: do not touch it, and do not install a build that lacks it.
- Hairline and blur stay.
- Nothing in the running Hyprland is changed to measure it.

## Review Focus

- A panel over a bright wallpaper: its edge must still be visible (hairline). Screenshot.
- Settings saved with `"windowShadow": "soft"` keep their value; only the default changes.

### Task 1: No shadows

**Files:** Modify `shell/bar/scale.blood` (`plate_of`), `shell/bar/inbox_view.blood` (`card`), `shell/bar/widgets_view.blood` (`w_card`), `shell/bar/settings_options.blood`, `hypr/settings.lua`. Test: `shell/bar/scale_tests.blood` (new), `shell/bar/settings_options_tests.blood`.

- [ ] Test "no plate has a shadow": `menu_plate` and `dialog_plate` have `shadow_alpha == 0.0` and `shadow_blur == 0.0`, and still a border of `LINE`
- [ ] Test "windows have no shadow unless asked for": the option `windowShadow` has the fallback `"off"`
- [ ] Run `blood test bar`: both fail
- [ ] Remove the `shadow_*` fields in the three views; default `off` in both settings files
- [ ] `blood test bar` and `rice/test` pass; no `shadow_` is left in `shell/bar/*_view.blood` and `scale.blood`
- [ ] Screenshots before and after with `RICE_SHOTS`
- [ ] Commit

### Task 2: Where Hyprland's memory comes from

- [ ] Start a nested Hyprland with its own config and runtime name; read the `/dev/nvidiactl` part of its `smaps`
- [ ] One change per run: as today, without blur, without shadow, without both, two outputs
- [ ] Write the numbers into the spec; take over only what cannot be seen

### Task 3: Background programs

- [ ] opencode: stop the server the way opencode offers, and see that it comes back when opencode starts
- [ ] PDF servers: switch the pdf-viewer plugin off

### Task 4: On the desktop

- [ ] Once the other session's work is committed: rebase, build, install, restart the shell
- [ ] `windowShadow` to `"off"` in `~/.config/rice/settings.json`, default in `~/.config/hypr/settings.lua`
- [ ] Screenshot of a panel over the wallpaper: no shadow, no frosted rim
