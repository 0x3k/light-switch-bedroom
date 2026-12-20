# Bedroom light panel

A three-key nightstand panel that controls the bedroom lights through Home Assistant over Wi-Fi. It has a 3D-printed wedge body, MX-style switches, printed keycaps and a front light bar lit by two RGB LEDs.

![Panel, front three-quarter view](docs/img/panel_front.png)

| Key | Single tap | Long press (0.6 s) | Double tap |
|---|---|---|---|
| **A** | Room lights on (3 fixtures) | Room lights off | Every light in the house off |
| **B** | Nightstand light on | Nightstand light off | Panel light bar on/off |
| **C** | Room lights: next color preset | Room lights: default color | Panel light bar: next color |

The light bar blips when a press is sent. It flashes red if Home Assistant is not connected, so you know the press did nothing.

## What's here

| Path | What |
|---|---|
| `firmware/bedroom-panel.yaml` | ESPHome firmware for the NodeMCU v2 (ESP8266) |
| `firmware/secrets.example.yaml` | The secrets the firmware expects |
| `cad/panel.py` | Parametric enclosure model (build123d) |
| `cad/render.py` | Renders the preview images in `docs/img/` |
| `cad/out/print/` | Print-ready STLs, already oriented |
| `cad/out/panel.step` | The assembly as STEP, for other CAD tools |
| `docs/wiring.md` | Pin map, LED wiring and assembly steps |
| `keycaps/README.md` | Keycap generator settings |

## Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | NodeMCU v2 "Amica" board (ESP8266, CP2102) | On hand. The case is sized for it: 48.2 × 25.7 mm, with mounting holes per the official DevKit 1.0 Gerbers |
| 3 | MX-style switches | Silent linear suits a bedroom. On 5-pin switches, clip off the two small plastic pegs. |
| 3 | Keycaps, 1u, MX stem | Printed; see `keycaps/README.md` |
| 2 | 5 mm RGB LEDs, 4 legs, diffused lens | On hand. Check whether they are common cathode or common anode first (see `docs/wiring.md`); it's one firmware setting |
| 2 | 220 Ω resistors | Red legs |
| 4 | 100 Ω resistors | Green and blue legs |
| 4 | M3 heat-set inserts | Hole is 4.2 mm wide, 6 mm deep |
| 4 | M3 × 8 countersunk screws | Hold the bottom plate on |
| 4 | M2.5 × 6 self-tapping screws (pan head) | Hold the board on its posts. M2.5 machine screws also work; they cut their own thread in the printed post. |
| 4 | 10 mm self-adhesive bumpers | |
| 1 | Micro-USB cable | Straight plug up to 30 mm long, including the molded part; cable up to 4.5 mm thick |
| 1 | USB charger, 5 V ≥ 0.5 A | |
| 1 | Small zip tie | Strain relief inside the case |
| | Thin hookup wire (26–28 AWG) | |

## Build steps

1. **Firmware first, on the desk.** See [Firmware](#firmware) below. Before soldering anything, touch D1, D2 or D3 to GND with a jumper and watch the lights respond.
2. **Check the LEDs** to find out which kind they are (see `docs/wiring.md`), and set `led_common_anode` to match.
3. **Print** the parts. See [Printing](#printing).
4. **Assemble and wire** by following `docs/wiring.md`.

## Firmware

The firmware is plain ESPHome; it validates and compiles on ESPHome 2026.12.

1. At the top of `firmware/bedroom-panel.yaml`, set the light entity IDs (`room_lights`, `nightstand_light`, `color_lights`).
2. Set up the secrets:
   - **ESPHome Device Builder in Home Assistant:** add the keys from `secrets.example.yaml` to its secrets.
   - **Local CLI:** copy the file to `firmware/secrets.yaml` and fill it in.

   Generate the API key with `openssl rand -base64 32`.
3. Flash the first time over USB:
   - **Device Builder:** create a new device, paste the YAML, then choose Install, then Plug into this computer.
   - **CLI:** run `uvx --from esphome esphome run firmware/bedroom-panel.yaml`.

   Later updates go over Wi-Fi.
4. Home Assistant discovers the device. Add it, then open **Settings → Devices & services → ESPHome → Bedroom Panel → Configure**. Turn on **Allow the device to perform Home Assistant actions**. Without it, keys A, B and C single/long do nothing.

The device also shows up in Home Assistant with:
- **Panel light:** the light bar, so you can automate it, e.g. dim at night.
- **Room color preset:** choosing one recolors the room lights, just like key C.
- Wi-Fi signal, uptime and a restart button.

The board joins your IoT network over WPA2, which is fine. An ESP8266 can't join a WPA3-only network.

## Printing

Bambu Studio, 0.2 mm layers, no supports needed.

| File | Filament | Orientation and notes |
|---|---|---|
| `shell.stl` + `diffuser_inplace.stl` | Matte black + translucent/natural white | Drag both in at once and answer **Yes** to "load as a single object with multiple parts". Assign the translucent filament to the diffuser part. Use the textured PEI plate: the sloped top prints face down and gets the matte texture. 4 walls, 15% infill. |
| `bottom.stl` | White | Prints flat. The light box behind the bar is part of this plate; its white inside spreads the LED light evenly. Optional: black for the first 2.4 mm via a height-range modifier, so the underside matches the body. |
| `diffuser_insert.stl` | Translucent | Only if you print the shell in one color. Push it into the window from inside and glue it. |
| Keycaps | Black + white legends, optional accent cap | See `keycaps/README.md` |

## Changing the design

```sh
uv run --python 3.12 --with build123d cad/panel.py    # regenerate STLs/STEP and print the clearance checks
uv run --python 3.12 --with pyvista cad/render.py     # regenerate docs/img/*.png
```

All dimensions are named constants at the top of `cad/panel.py`. Each run reports the gaps between switches, board, USB plug and shell. Every "must be 0" overlap check must stay at 0.
