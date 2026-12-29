# Was weg kann (Stand 29.12.2026)

Eine Liste zum Abhaken. **Es wurde nichts entfernt.** Setz ein `x` bei allem, was weg soll, und sag
Bescheid, oder führ die Befehle selbst aus. Die Größen sind mit `pacman -Rs --print` gemessen, also
samt der Pakete, die dann niemand mehr braucht. Vor jeder Änderung legt CachyOS einen
Snapper-Schnappschuss an, der Weg zurück bleibt offen.

Fast alles davon kostet nur Platz auf der Platte. Den Arbeitsspeicher entlasten nur die Dienste in
Abschnitt 4, und auch die nur um wenige MB.

## 1. Zwischenspeicher: der größte Brocken, ohne Verlust

| | Was | Frei | Befehl |
|---|---|---|---|
| [ ] | Alte Übersetzungen des Blood-Compilers (113 Ordner in `~/.cache/blood/v1/ws`). Der nächste Bau jedes Projekts dauert einmal länger. | ~35 GB | `find ~/.cache/blood/v1/ws -mindepth 1 -maxdepth 1 -mtime +1 -exec rm -rf {} +` |
| [ ] | Alte Paketversionen, die neueste bleibt | 4,5 GB | `sudo paccache -rk1` |
| [ ] | Spotify-Zwischenspeicher (Lieder werden neu geladen) | 2,1 GB | `rm -rf ~/.cache/spotify` |

`blood cache prune` räumt diese Ordner nicht auf, es kennt nur `~/.cache/blood/objs`. Kein Blood-Bau
darf währenddessen laufen.

## 2. Klare Kandidaten: doppelt oder ersetzt

| | Paket | Frei | Warum |
|---|---|---|---|
| [ ] | `neunlicht` | 23 MB | Ältere Fassung (0.40.1) deines Spiels, `neunlicht-bin` ist 0.40.2 |
| [ ] | `delta-bin` | 392 MB | Editor neben Zed; kein Einstellungsordner, also nie eingerichtet |
| [ ] | `thunar` | 17 MB | Dateien öffnet Artery, dazu gibt es noch Luciole und Yazi |
| [ ] | `hyprpolkitagent` | 1 MB | Die Passwortabfrage macht die Blood-Shell selbst |
| [ ] | `quickshell` | 8 MB | Die alte Shell. Läuft nicht mehr, einzelne Skripte nennen sie aber noch: erst nach einem Test |
| [ ] | `ttf-meslo-nerd` | 202 MB | Zweite Nerd-Schrift; benutzt wird JetBrains Mono |
| [ ] | `linux-cachyos-lts` mit Headern und Nvidia-Modul | 449 MB | Dritter Kernel. Er ist aber dein Rettungsweg, wenn ein neuer Kernel nicht startet: **eher behalten** |

## 3. Nur du weißt, ob du sie benutzt

| | Paket | Frei | Was ich gesehen habe |
|---|---|---|---|
| [ ] | `chatgpt-bin` | 1571 MB | Größtes Programm überhaupt |
| [ ] | `chromium` | 464 MB | Letzte Spuren vom 26.12.; Standard ist Firefox |
| [ ] | `helium-browser-bin` | 412 MB | Letzte Spuren vom 22.12. |
| [ ] | `zed` | 407 MB | Letzte Spuren vom 27.12. |
| [ ] | `antigravity-cli` | 360 MB | Heute benutzt |
| [ ] | `epic-games-launcher-bin` | 296 MB | Programmdatei zuletzt am 22.12. angefasst |
| [ ] | `rustcord-bin` | 83 MB | Zweites Discord; Vesktop lief heute, Rustcord zuletzt am 28.12. |
| [ ] | `cachyos-wallpapers` | 154 MB | Erscheinen in der Auswahl der Hintergründe |
| [ ] | `luciole` | 16 MB | Ersatz-Dateimanager, das Rice färbt ihn mit ein |
| [ ] | `yazi` | 34 MB | Dateimanager im Terminal |
| [ ] | `rust` | 410 MB | Als Abhängigkeit gekommen, niemand braucht es mehr. Du hast am 25.12. einmal damit gebaut (`~/.cargo`) |
| [ ] | `awww` | 11 MB | Hintergrundbilder; läuft nicht, das Rice nennt es nirgends |
| [ ] | `whisper-cpp` | 23 MB | Spracherkennung, kein Skript des Rice nutzt sie |
| [ ] | `openrgb` | 10 MB | Beleuchtung, zuletzt am 21.12. |
| [ ] | `cmatrix cbonsai asciiquarium sl lolcat pipes.sh tty-clock figlet` | 25 MB | Spielereien fürs Terminal |

## 4. Dienste

| | Dienst | Warum |
|---|---|---|
| [ ] | `modemmanager` (32 MB) | Nur für Mobilfunk-Modems; der Dienst läuft nicht |
| [ ] | `netctl`, `iwd` (3 MB) | Das Netz macht NetworkManager mit wpa_supplicant |
| [ ] | `NetworkManager-wait-online` | Hält den Start auf, bis das Netz steht: `sudo systemctl disable NetworkManager-wait-online.service` |
| [ ] | `sshd` | Nimmt auf Port 22 Anmeldungen an. Du hast am 28.12. einen Schlüssel hinterlegt, also wohl gewollt. Nur abschalten, wenn du dich nicht von außen verbindest |

## 5. Was bleiben muss, obwohl es überflüssig aussieht

- `sway`, `wtype`, `grim`: Damit laufen die Tests der Shell.
- `mako`, `hypridle`, `hyprlock`, `hyprsunset`, `satty`, `tesseract`, `wf-recorder`,
  `gpu-screen-recorder`, `cliphist`, `matugen`: Teile des Rice.
- `linux-cachyos-eac`: Der Kernel für Spiele mit Easy Anti-Cheat, mit eigenem Starteintrag.
- `nvidia-settings`: nur 2 MB. Die Einstellungen der Karte stehen jetzt in der Shell unter „Graphics“.
- `lact`: Darüber stellt die Shell Leistung und Lüfter der Grafikkarte.
- `gcc-libs`: Pacman führt es als verwaist, es ist aber nur eine leere Hülle ohne Platzbedarf.

## Befehl

Mit den Namen, die du angehakt hast:

```bash
sudo pacman -Rs NAME1 NAME2
```
