# Bedroom light panel

A three-key nightstand panel that controls the bedroom lights through Home Assistant over Wi-Fi. It has a 3D-printed wedge body, MX-style switches, printed keycaps and a front light bar lit by an RGB LED.

![Panel, front three-quarter view](docs/img/panel_front.png)

![Keys from above](docs/img/panel_top.png)

| Key | Single tap | Long press (0.6 s) | Double tap |
|---|---|---|---|
| **A** | Room lights on (3 fixtures) | Room lights off | Every light in the house off |
| **B** | Nightstand light on | Nightstand light off | Panel light bar on/off |
| **C** | Room lights: next color preset | Room lights: default color | Panel light bar: next color |

The light bar blips when Home Assistant has done what a press asked. If it didn't, the bar blinks to say why; see [Status light](#status-light).

**Bedtime:** 10 minutes after you turn the room lights or the whole house off with key A, the light bar turns itself off too. Turning the nightstand off with key B does the same, if the room lights were already turned off from the panel. Turning any lights on from the panel (key A or B single tap, or a key C color) turns the light bar back on. Lights switched from elsewhere, such as the Home Assistant app, don't affect it. The delay is `led_off_after` in `firmware/bedroom-panel.yaml`.

## What's here

| Path | What |
|---|---|
| `firmware/bedroom-panel.yaml` | ESPHome firmware for the NodeMCU v2 (ESP8266) |
| `firmware/secrets.example.yaml` | The secrets the firmware expects |
| `cad/panel.py` | Parametric enclosure model (build123d) |
| `cad/render.py` | Renders the preview images in `docs/img/` |
| `cad/bambu3mf.py` | Writes the Bambu Studio 3MF |
| `cad/keycaps.py` | The keycaps: flat-top 1u MX caps with inlaid icons |
| `keycaps/icons/` | The three icons: sun, glowing orb and rainbow |
| `cad/out/print/` | `bedroom-panel.3mf` (all case parts, one plate per print job) and the same parts as STLs, already oriented |
| `cad/out/panel.step` | The assembly as STEP, for other CAD tools |
| `docs/wiring.md` | Pin map, LED wiring and assembly steps |
| `keycaps/README.md` | Keycap design, colors and how to change the icons |

## Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | NodeMCU v2 "Amica" board (ESP8266, CP2102) | On hand. The case is sized for it: 48.2 × 25.7 mm, with mounting holes per the official DevKit 1.0 Gerbers |
| 3 | MX-style switches | Silent linear suits a bedroom. On 5-pin switches, clip off the two small plastic pegs. |
| 3 | Keycaps, 1u, MX stem | Printed (plates 4–6 of the 3MF); see `keycaps/README.md` |
| 1 | 5 mm RGB LED, 4 legs, diffused lens | On hand; tested as **common anode** (long leg to 3V3). The firmware is set for that. |
| 1 | 150 Ω resistor | Red leg (up to 220 Ω is fine; dimmer) |
| 2 | 47 Ω resistors | Green and blue legs (39–68 Ω is fine) |
| 4 | M3 heat-set inserts | Hole is 4.2 mm wide, 6 mm deep |
| 4 | M3 × 8 countersunk screws | Hold the bottom plate on |
| 4 | M2.5 × 6 self-tapping screws (pan head) | Hold the board on its posts. M2.5 machine screws also work; they cut their own thread in the printed post. |
| 4 | Self-adhesive bumpers | Optional. The bottom is flat, so any size works. |
| 1 | Micro-USB cable | Straight plug up to 30 mm long, including the molded part; cable up to 4.5 mm thick |
| 1 | USB charger, 5 V ≥ 0.5 A | |
| 1 | Small zip tie | Strain relief inside the case |
| | Thin hookup wire (26–28 AWG) | |

## Build steps

1. **Firmware first, on the desk.** See [Firmware](#firmware) below. Before soldering anything, touch D1, D2 or D3 to GND with a jumper and watch the lights respond.
2. **Print** the parts. See [Printing](#printing).
3. **Assemble and wire** by following `docs/wiring.md`.

## Firmware

The firmware is plain ESPHome; it validates and compiles on ESPHome 2026.12.

1. Set up the secrets: Wi-Fi, the API key, and the light entity IDs (`bedroom_panel_room_lights`, `bedroom_panel_nightstand_light`, `bedroom_panel_color_lights`), so none of them are committed.
   - **ESPHome Device Builder in Home Assistant:** add the keys from `secrets.example.yaml` to its secrets.
   - **Local CLI:** copy the file to `firmware/secrets.yaml` and fill it in.

   Generate the API key with `openssl rand -base64 32`.
2. Flash the first time over USB:
   - **Device Builder:** create a new device, paste the YAML, then choose Install, then Plug into this computer.
   - **CLI:** run `uvx --from esphome esphome run firmware/bedroom-panel.yaml`.

   Later updates go over Wi-Fi.
3. Home Assistant discovers the device. Add it, then open **Settings → Devices & services → ESPHome → Bedroom Panel → Configure**. Turn on **Allow the device to perform Home Assistant actions**. Without it, keys A, B and C single/long do nothing.

The device also shows up in Home Assistant with:
- **Panel light:** the light bar, so you can automate it, e.g. dim at night.
- **Room color preset:** choosing one recolors the room lights, just like key C.
- **Last connection problem** and **Last action error:** see [Status light](#status-light).
- Wi-Fi signal, uptime and a restart button.

### Status light

The light bar is also the panel's status light. It uses the same colors everywhere:

| Color | Means |
|---|---|
| Orange | No Wi-Fi |
| Blue | On Wi-Fi, but no Home Assistant |
| Purple | Home Assistant connected (startup only) |
| Green | Ready, or back online |
| Red | Home Assistant refused a key press |

**At power-up** it shows a rainbow for 3 seconds, then fades through orange, blue, purple and green as the panel gets online. Two seconds after green it goes back to the panel light as it was (color, brightness, or off). A normal start takes about 15 seconds. If it stops on a color:
- **Orange:** wrong Wi-Fi name or password, or out of range. After about a minute the panel also opens its fallback hotspot.
- **Blue:** Home Assistant hasn't added the panel, or can't reach it on port 6053.
- **Purple:** something other than Home Assistant connected, such as the ESPHome log viewer, and Home Assistant hasn't.

**If a connection drops later** and stays down for 30 seconds, the light bar breathes slowly: orange for Wi-Fi, blue for Home Assistant. A Home Assistant restart that takes longer than that shows blue too. When the connection is back, the bar shows green briefly, then the panel light returns.

**When you press a key:**

| You see | Means |
|---|---|
| A short bright blip (a short dip when the bar is already at full) | Home Assistant did it. Only while the panel light is on, so it stays dark at night. |
| 3 orange blinks | Not sent: no Wi-Fi |
| 3 blue blinks | Not sent: Home Assistant isn't connected |
| 3 red blinks | Home Assistant refused it. The reason is in **Last action error**, e.g. a mistyped action or the "Allow the device to perform Home Assistant actions" option turned off. |

**At night:** while the panel light is off, status colors use a dim night brightness (`status_brightness_dark`, 15%; 0 keeps the bar dark). During a status display, double-tap key B to switch between normal and night brightness. That also sets whether the panel light comes back afterwards.

**Afterwards:** **Last connection problem** in Home Assistant says what the last drop was and how long it lasted, e.g. "No Wi-Fi for 2 min 14 s". It records short drops too, before the light bar would show them. The log (`esphome logs`) also shows each drop, each Home Assistant connection with its version, and each refused action.

To test it, disable the panel in Home Assistant for a minute: **Settings → Devices & services → ESPHome → Bedroom Panel → ⋮ → Disable**. The bar should breathe blue after 30 seconds, and go green and back to normal when you enable it again.

The colors, brightness levels and timings are under `substitutions` in `firmware/bedroom-panel.yaml`. The rainbow and the breathing are also available as effects on the Panel light in Home Assistant.

The board joins your IoT network over WPA2, which is fine. An ESP8266 can't join a WPA3-only network.

## Printing

Bambu Studio, 0.2 mm layers, no supports needed. Use the textured PEI plate.

**Easiest: open `cad/out/print/bedroom-panel.3mf`.** It has every case part, already oriented, with one plate per print job:

| Plate | Part | Filament slot | Material |
|---|---|---|---|
| 1 | Shell (sloped top face down, so it gets the plate's matte texture) | 1 | PETG, black |
| 2 | Bottom plate | 2 | PETG, white or light: the light box behind the bar is part of this plate, and its light inside spreads the LED's light |
| 3 | Light-bar diffuser | 3 | TPU, white or natural |
| 4 | Keycap A, face down | 2 + 6 | PETG: white cap, orange sun |
| 5 | Keycap B, face down | 1 + 4 | PETG: black cap, yellow orb |
| 6 | Keycap C, face down | 5 + 6 + 4 + 2 | PETG: purple cap; rainbow in orange, yellow and white. The icons are sized for a 0.4 mm nozzle; see `keycaps/README.md`. |

- **Filaments and plates:** set filament slots 1–6 to those materials (4 is yellow, 5 purple and 6 orange PETG), then print each plate on its own. No plate uses more than 4 filaments, so one AMS is enough. If the 3MF opens with fewer than 6 filaments, add them and check each part's filament in the object list.
- **Other printers:** the positions fit 256 mm beds (X1, P1, A1) and the 180 mm A1 mini. On any other printer, press **Arrange**.
- **Shell and bottom plate:** 4 walls, 15% infill. Estimated times on an X1C: about 1 h for the shell, 30 min for the bottom plate and 2 min for the diffuser.
- **Diffuser in TPU:** print it from the external spool; the AMS can't feed TPU. It prints face down; the textured plate gives the face the same matte finish as the rest. The face is only 0.6 mm (3 layers), so light passes easily. Keep the slicer's default top/bottom layers so it stays solid.

The same parts as separate STLs:

| File | Material | Notes |
|---|---|---|
| `shell.stl` | PETG | Already oriented face down |
| `bottom.stl` | PETG, light color | Prints flat |
| `diffuser.stl` | TPU | Prints face down |
| `keycap_<A/B/C>_body.stl` + the icon parts: `keycap_A_sun.stl`, `keycap_B_orb.stl`, `keycap_C_band-<outer/middle/inner>.stl` | PETG; colors in `keycaps/README.md` | Face down, turned 45°. Load each cap's files together as one object, one part per file. |

### Fitting the diffuser

The diffuser is a thin cup. Its inner end flares 0.6 mm past the window on every side, with 45° slopes.
- **Easiest, before closing the case:** from inside the shell, push it face-first out through the window until the flare stops against the wall. The face then sits flush with the front.
- **From outside, case already closed:** push the flared end in firmly. The TPU squeezes through and the flare pops open behind the wall.

Either way it can't slip back out. When the bottom plate goes on, two stops on the light box sit just behind the diffuser's ends, so pressing on the bar can't push it in.

## Changing the design

```sh
uv run cad/panel.py    # regenerate the 3MF, STLs and STEP, and print the clearance checks
uv run cad/render.py   # regenerate docs/img/*.png
```

All dimensions are named constants at the top of `cad/panel.py`. Each run reports the gaps between switches, board, USB plug and shell. Every "must be 0" overlap check must stay at 0.
