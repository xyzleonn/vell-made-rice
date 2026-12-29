# Settings page "Graphics"

**Goal:** see and set in the shell what `nvidia-settings` and LACT are opened for: temperature, load,
memory, power and fan of the card, its power limit, and how early the fan starts.

- `rice-shell card` asks the LACT service (`/run/lactd.sock`, one line of JSON each way) and prints name,
  driver and LACT's answer. The page runs it every two seconds while it is open.
- `rice-shell card power WATTS|default` and `card fan auto|cool|full` change one thing. They read LACT's
  own settings first and hand them back with that one thing changed, so nothing set in LACT gets lost.
- Limits come from the card (`cap_min` to `cap_max`), in steps of ten watts. No clocks and no voltages:
  those can crash a system, LACT's own window is the place for them. That is also why a change is
  confirmed at once instead of waiting for the user.
- Not chosen: `nvidia-smi -pl` needs root and forgets the limit at the next start; NVML in the shell
  would only know NVIDIA cards.
- Without the service the page says how to start it.
