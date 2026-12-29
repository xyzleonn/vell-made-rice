# Launcher as a spotlight

Status: approved by Leon on 2026-12-29.

## Why

One field for everything: start, find, change, end. No keys to remember for things that are needed once a week.

## What it does

- **Settings:** every page and every single option is found by its name. Enter opens the settings on that page; nothing is changed in the launcher.
- **Actions:** lock, sleep, restart, power off; night light, keep awake, do not disturb, VPN; screenshot, screen recording, random wallpaper, sound output, clipboard history, task manager, restart the shell.
- **Ending apps:** `quit`, `close`, `beende` or `schließe` and a name asks the app to close, as Quit in the task manager does. `kill` or `force quit` and a name ends it at once.
- Restart, power off, restarting the shell and force quit want a second Enter within 4 seconds. A held key or a double click is not a second one.
- The search takes German and English words, the rows are in English.
- Apps stay on top. Settings and actions stand above them only if their name starts with the search and no app fits as well; at most 4 of each, from the second letter on.
- Without a search the launcher looks as before.

Not included: web search, search inside files, commands of one's own.

## Approaches

- **All in one field** (chosen): nothing to remember, but the order of the hits has to be right.
- A sign in front, such as `>`: clearly apart, but one has to know it.
- A panel for actions: one more key and a second field.

## How

- `offers.blood` holds the lists with their words. A test makes sure that no option of the settings is missing.
- Which apps run is read by a worker, `rice-shell load apps`, once `quit` or the like is typed. It uses the groups of the task manager, so its protection of "System" holds here too.
- Orders of the launcher take the same way through `main.blood` as those from outside.
