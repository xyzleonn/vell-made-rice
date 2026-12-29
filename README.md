<p align="center">
  <img src="assets/banner.svg" width="100%" alt="vell-made-rice">
</p>

<p align="center">
  <strong>A lean Hyprland desktop written in Blood — well-made, Vell-styled.</strong><br>
  One native Wayland + wgpu binary for bar, wallpaper, live desktop widgets, launcher, panels, settings, polkit prompt, screen-share picker, and background services.
</p>

<p align="center">
  <a href="#highlights">Highlights</a> ·
  <a href="#desktop-widgets">Widgets</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#install">Install</a> ·
  <a href="#keybindings">Keybindings</a> ·
  <a href="#tests">Tests</a>
</p>

<p align="center">
  <img src="assets/languages.svg" width="100%" alt="True source-code breakdown: Blood 69.7%, Python 23.2%, Shell 3.2%, Lua 2.4%, QML 0.9%, CSS 0.6%">
</p>

---

## Highlights

- **Single native Blood binary (`rice-shell`)** — replaces Waybar, Quickshell, Rofi, Polkit agent, XDG screen-share picker, and separate wallpaper daemons with one process drawn via `wgpu` on Wayland layer-shell.
- **Measured idle footprint** — **~94 MB PSS** across all monitors with live widgets (zero Quickshell processes in the session), **< 1 ms** GPU frame submit, shared Vulkan-only device, and lazy glyph atlas.
- **Unified dark-glass aesthetic** — `#0a0a0a` / `#111111` translucent surfaces, crisp `1px` hairlines, restrained accent color, and spring-tuned Hyprland 0.55+ Lua configuration.
- **Live desktop widgets** — rendered directly onto the wallpaper layer with per-monitor layout selection (`Auto`, `Bento`, `Editorial`, `Portrait`, `Off`) in **Settings → Appearance**.
- **Built-in developer & AI telemetry** — live Claude, Gemini (`agy`), and Codex quota gauges, system health, media controls, Threadgate VPN toggle, calendar, clipboard history, OCR & region screenshots, and Arch/CachyOS update flow.
- **Event-driven background services** — game mode auto-detection (disables blur/animations/glow while gaming), D-Bus network watcher, Polkit authentication agent, clip/recording manager, and system alerts.

> Only the `greetd` login greeter (`rice/system/greeter/`) still uses Quickshell; the active desktop session runs 100% natively on `rice-shell`, `mako`, and `hyprlock`.

---

## Desktop Widgets

Live desktop widgets are drawn in Blood on the background layer with zero extra processes. Each monitor can independently pick a layout in **Settings → Appearance → Desktop widgets** (`Super + ,`):

### Bento Rail (Landscape)
<p align="center">
  <img src="assets/widgets-bento.png" width="100%" alt="Bento Rail desktop widgets">
</p>

### Minimal Editorial (Landscape)
<p align="center">
  <img src="assets/widgets-editorial.png" width="100%" alt="Minimal Editorial desktop widgets">
</p>

### Portrait Bento (Vertical Monitor)
<p align="center">
  <img src="assets/desktop-portrait.png" width="48%" alt="Portrait Bento desktop widgets">
</p>

---

## Architecture

<p align="center">
  <img src="assets/architecture.svg" width="100%" alt="vell-made-rice architecture">
</p>

| Component | Location | Responsibility |
|---|---|---|
| **Hyprland Lua config** | `hypr/hyprland.lua`, `hypr/*.lua` | Window rules, layer blur rules, spring curves, per-monitor workspaces, customizable keybindings |
| **Native shell (`rice-shell`)** | `shell/` | Bar, wallpaper & live widgets, launcher, quick dashboard, clipboard, shots, calendar, AI usage, VPN, switcher, settings, polkit D-Bus agent, screen-share picker, keeper daemons |
| **Helper scripts** | `hypr/scripts/` | Wallpaper color extraction, AI usage polling (`Claude` / `Gemini` / `Codex`), screenshots/OCR, updates, autostart |
| **Setup & theming** | `rice/` | Installer (`rice/setup`), Blood/wgpu build notes (`rice/blood/README.md`), GTK/Qt/terminal palettes, tests (`rice/test`) |
| **Notifications & lock** | `mako/`, `hypr/hyprlock.conf` | Translucent notification cards and lock screen |

---

## Install

Designed for **CachyOS / Arch Linux** running **Hyprland 0.55+** (Lua config).

### Prerequisites

- **Blood `0.0.23`** installed at `~/.local/blood`
- **`wgpu-native` v29** installed in `/usr/local` (see [`rice/blood/README.md`](rice/blood/README.md))
- Core desktop tools: `hyprland`, `mako`, `hyprlock`, `hypridle`, `hyprsunset`, `cliphist`, `wl-clipboard`, `playerctl`, `foot`

### Setup

This repository is the layout of `~/.config`:

```sh
git clone https://github.com/xyzleonn/vell-made-rice.git ~/.config
cd ~/.config
./shell/build
./rice/setup
```

After rebuilding `shell/build`, press `Super + Shift + R` to reload `rice-shell` cleanly without leaving your session.

---

## Keybindings

Every shortcut can be viewed (`Super + /`) and remapped in **Settings → Shortcuts** (`Super + ,`).

| Keys | Action |
|---|---|
| `Super + Return` | Terminal |
| `Super + Space` / `Super + Shift + Space` | Launcher (apps, windows, settings, actions, `quit`/`kill`) / File search |
| `Super + B` / `Super + E` | Browser / File manager |
| `Super + D` | Quick dashboard (audio, power, toggles, media) |
| `Super + ,` / `Super + /` | Settings / Shortcuts overview |
| `Super + W` / `Super + Shift + W` | Wallpaper picker / Random wallpaper |
| `Super + V` / `Super + .` | Clipboard history / Emoji & symbols |
| `Super + P` / `Super + Shift + P` | Copy screen region / Screenshot & recording panel |
| `Super + Shift + T` | OCR — copy text from screen |
| `Super + N` / `Super + Shift + A` | Night light / Keep awake |
| `Super + A` | Switch audio output |
| `Super + Tab` / `Alt + Tab` | Workspace overview / Window switcher |
| `Super + S` / `Super + Shift + S` | Toggle scratchpad terminal / Send window to scratchpad |
| `Super + Q` / `Super + Shift + Q` | Close window / Force quit |
| `Super + Escape` | Lock session |
| `Ctrl + Shift + Escape` | Task manager |
| `Super + Shift + R` | Restart `rice-shell` |

---

## Tray, GPU & Updates

- **System tray** — Apps with tray icons live in a compact drawer behind the bar arrow (left-click to activate, right-click for menu).
- **Graphics control** — **Settings → Graphics** reads GPU telemetry and adjusts power limits & fan curves via `lactd` (LACT).
- **System updates** — When updates are available, the bar shows a download indicator that opens Arch news, creates a snapshot when supported, and upgrades repo + AUR packages.

---

## Tests

```sh
# Shell unit tests (Blood)
cd shell && ~/.local/blood/blood test

# Config & script checks
rice/test
```

---

## License

[MIT](LICENSE). Third-party files and attributions are listed in [`.github/THIRD_PARTY.md`](.github/THIRD_PARTY.md).
