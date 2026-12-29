# Task manager

Status: approved by Leon on 2026-12-29.

## Why

See what uses CPU, memory and the graphics card, and end what misbehaves, without a terminal.

## What it does

- Opens with `Ctrl + Shift + Esc`, or with a click on the CPU, GPU or memory line of the dashboard.
- One row per app with all its processes: CPU, RAM, GPU, VRAM. A click on a column sorts by it, typing filters, the arrow in front of an app shows its single processes.
- At the top the load of the whole machine. New values every 2 seconds, measured only while the panel is open.
- **Quit** asks the app to close its windows; one without windows gets SIGTERM. It can still ask to save.
- **Force quit** kills every process of the app. The button wants a second click within 4 seconds.
- `Super + Shift + Q` kills the app of the window in front at once, without a question.
- Hyprland, the shell, services and what belongs to other users stand together in the row "System", which cannot be ended.

Not included: history graphs, network and disk per app, priorities.

## Approaches

- **A panel of the shell** (chosen): same look and keys as the other panels.
- btop in a terminal: single processes, not apps, and another look.
- An app of its own: one more program to maintain.

## How

- `rice-shell load` reads `/proc`, `nvidia-smi` and the windows once and prints it; the shell runs it as a worker, so drawing never waits for it. CPU use is the difference between two readings, as a part of the whole machine.
- RAM is PSS, so that shared memory counts once. Where that cannot be read, RSS.
- A process belongs to the nearest window above it in the process tree, otherwise to the topmost program below the desktop. Control groups do not help: Hyprland and Claude share one.
- `rice-shell end quit|force KEY` reads `/proc` again and looks the app up anew, so that a process number that was given away meanwhile is never hit. It refuses what belongs to "System".
