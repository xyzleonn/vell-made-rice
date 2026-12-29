# System tray

**Goal:** programs that only live in a tray icon (Discord, Steam, Nextcloud …) can be reached again.

- The shell itself is the `org.kde.StatusNotifierWatcher` on the session bus: `tray.blood` reads and
  writes the messages, `tray_run.blood` holds the one socket, `tray_view.blood` draws the menu.
  If another program already owns the name, the shell waits in line and shows nothing.
- Icons stand left of the sound icon, at most as large as the others, and gray like them: color is kept
  for warnings. Light on a dark ground also where a program sends a black icon. "Passive" ones are hidden.
- Left click opens the program, or its menu if it can do nothing else. Right click opens the menu,
  middle click and wheel are passed on. A menu hangs under its icon; a submenu takes its place, with a
  way back, because panels here never stand side by side.
- Not chosen: a helper such as `snixembed` or a tray in a window of its own (one more process and look).
  Not done: pictures inside menus, and old X11 tray icons (XEmbed), which need a program of their own.
- Nothing from other programs is trusted: every length is checked, paths and names the bus would hang up
  on are refused, at most 32 icons, icon files are decoded by a process of their own.
