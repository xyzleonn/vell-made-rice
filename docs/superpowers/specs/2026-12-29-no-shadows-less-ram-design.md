# No shadows, less memory

Status: approved 2026-12-29. Step 1 of the list from that day (then task manager, spotlight, debloat, settings with a GPU page, tray, file manager). Items marked *(call)* were filled in, not asked for.

## Why

The shadows around the glass panels are ugly, and the desktop should stay lean.

## Shadows

- The shell draws none: menus under the bar, dialogs, launcher, settings, notes in the inbox, desktop widgets.
- The hairline around each panel and the blur behind it stay.
- Windows: the setting "Shadow" stays, its default becomes Off, and Leon's own settings are switched to Off.
- Hyprland blurs whatever a panel draws with more than 25 % alpha, and a shadow is that strong near its panel. So the frosted rim should go with it. Checked by screenshot before and after.

## Memory

Measured 2026-12-29 with 5 of 31 GB in use:

| What | Holds | Do |
|---|---|---|
| Claude's PDF servers, several at once | roughly 600 MB | switch the pdf-viewer plugin off |
| opencode, its background server | about 290 MB | runs only while it is used |
| Hyprland, memory of the NVIDIA driver | 487 MB, the same over 90 s | find the cause in a second Hyprland |
| The shell | 81 MB | nothing |

The driver already ships `GLVidHeapReuseRatio 0` for Hyprland, so that known fix is in effect.

The second Hyprland is measured with blur, shadow and the number of monitors changed one at a time. Only what cannot be seen is taken over. If the saving costs a visible effect, Leon gets the numbers and decides. "Nothing to gain" is a possible result.

### What the second Hyprland showed

Driver memory in MB, two or more terminals open, a 2560x1440 output:

| Run | Driver | Whole process |
|---|---|---|
| Blur, shadow and glow on | 35 | 157 |
| Without blur | 28 | 152 |
| Without shadow | 28 | 152 |
| Without all three | 33 | 131 |
| Two big outputs | 37 | 161 |
| Leon's own config, without its autostart | 29 to 33 | 124 to 128 |
| After 36 windows opened and closed | 40 to 48 | 169 to 181 |
| After 40 screenshots | 37 to 41 | 136 to 140 |
| After 60 changes of size | 33 to 44 | 132 to 144 |

The look costs nothing worth taking away, so it stays. The 487 MB of the running one were not reproduced: a nested one has no real monitors and saw no Electron apps, and what fills it there is open. Next step: read it again right after a login.

## Not goals

Trimming the shell, Vesktop or Claude Desktop itself.

## Approaches

1. **No shadows in the shell, window shadow off by default.** Picked: it is what was asked for, with the least code.
2. One switch for all shadows. More settings for something nobody wants back.
3. Only keep the shadow out of the blur. The shadows would still be there.
