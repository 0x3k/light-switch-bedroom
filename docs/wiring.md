# Wiring and assembly

## Pin map (NodeMCU v2)

| Board pin | GPIO | Goes to |
|---|---|---|
| D1 | GPIO5 | Key A, other leg to GND |
| D2 | GPIO4 | Key B, other leg to GND |
| D3 | GPIO0 | Key C, other leg to GND (see the note below) |
| D5 | GPIO14 | LED red leg, through 150 Ω |
| D6 | GPIO12 | LED green leg, through 47 Ω |
| D7 | GPIO13 | LED blue leg, through 47 Ω |
| 3V3 | | LED long (common) leg. The LED is common anode, so the ESP turns a color on by pulling its pin low. |
| GND | | Shared GND for the 3 keys |

Notes:
- **D3 is a boot pin.** It already has a pull-up on the board. Don't hold key C while plugging the panel in, or the board starts in flash mode. If that happens, unplug it and plug it back in.
- **Free pins:** D0, D4, D8, RX and TX are left free.
- **No diodes:** each key has its own pin, so no matrix and no diodes are needed.

```
           NodeMCU v2
         +------------+
 Key A --| D1         |
 Key B --| D2         |
 Key C --| D3         |
         |        D5  |----- 150R ---- LED red leg
         |        D6  |----- 47R ----- LED green leg
         |        D7  |----- 47R ----- LED blue leg
         |        3V3 |----- LED long leg (common anode)
         |        GND |----- other leg of keys A, B, C
         +------------+
```

## RGB LED legs

**The owner's LEDs are common anode** (tested 2026-12-19 with a bench supply: they light with + on the long leg). The firmware is set to match (`led_common_anode: "true"`).

To find which leg is which color, use a bench supply limited to 10 mA, starting from 0 V and staying at or below 3.3 V. Put + on the long leg and touch − to each other leg in turn.

If you swap in different LEDs, here is how to tell the two kinds apart; they look the same. The longest leg is the common one either way. With the NodeMCU plugged into USB, and a 220 Ω resistor in series:

1. Connect the long leg to **GND**. Touch any other leg through the resistor to **3V3**. If it lights, the LEDs are **common cathode**: set `led_common_anode: "false"` and wire the common legs to GND.
2. If nothing lit, connect the long leg to **3V3**. Touch another leg through the resistor to **GND**. If it lights, they are **common anode**: set `led_common_anode: "true"` and wire the common legs to 3V3 instead of GND.

Note which color each leg lights. A common order with the flat side on the left is red, common, green, blue, but don't count on it.

Why these resistor values: the owner's LEDs measured **red 2.01 V, green 2.91 V, blue 2.92 V at 10 mA** (bench supply, 2026-12-19). The panel uses one LED, so each color pin carries one LED's current, and an ESP8266 pin should carry no more than about 12 mA. The calculation allows for the 3V3 rail being 3.25–3.35 V, the pin's own voltage drop, and the forward voltage falling a little at lower current:

| Color | Resistor | Typical | Worst case |
|---|---|---|---|
| Red | 150 Ω | 8.1 mA | 9.1 mA |
| Green | 47 Ω | 6.6 mA | 9.8 mA |
| Blue | 47 Ω | 6.4 mA | 9.6 mA |

Green and blue have only about 0.3 V of headroom at 3.3 V. So their brightness varies more from LED to LED, and their resistors have to be small.
- **Don't go lower:** 33 Ω on green or blue would push a pin past 12 mA in the worst case. Up to 68 Ω on green/blue and 220 Ω on red is fine, just dimmer.
- **Brightness:** the firmware starts the bar at full brightness, in warm white.
- **If you ever want it much brighter:** add three small transistors and run the LED from 5 V. Smaller resistors are the wrong fix.

To get a neutral white, adjust the colors in Home Assistant or the `COLORS` table in the firmware.

## Assembly

![Inside layout](img/panel_internals.png)

1. **Heat-set inserts.** Press the 4 M3 inserts into the corner columns from the open bottom of the shell.
2. **Diffuser.** From inside the shell, push the TPU diffuser face-first out through the light-bar window until its flare stops against the wall (see "Fitting the diffuser" in the README).
3. **Switches.** Clip the 3 switches into the plate from the top, through the key well. Orient them all the same way, with the pins toward the back.
4. **Keys to the board.** Solder one leg of each switch to a wire for D1, D2 or D3. Chain the other legs together and run that wire to GND.
5. **LED.** Push the LED down into the hole in the middle of the light box roof on the bottom plate. Bend its legs flat toward the back, right above the roof; there are about 6 mm of space under the top. Solder the resistors in line and cover each joint with heat-shrink.
6. **Board.** Solder the wires to the header pins: either the short stubs on top of the board or the long pins underneath. Underneath, solder each wire at the base of its pin, against the black plastic, with the wire leaving sideways, and cover the joint with heat-shrink. There are only 9.5 mm under the board, so plug-on connectors (Dupont, JST) won't fit, and a wire leaving the pin tip pointing down would hit the bottom plate. Leave the switch wires about 10 cm long so the case opens like a book. Then set the board, pins down, on the four posts of the bottom plate, with its USB port facing the right-hand cable slot. Screw it down through its corner holes with 4 M2.5 × 6 screws.
7. **Cable.** Plug the micro-USB cable into the board. Lay the cable into the slot in the right side wall, then cinch a small zip tie around it just inside the wall. The tie can't pass through the slot, so pulling the cable doesn't strain the plug.
8. **Close.** Fit the bottom plate; its tongue fills the slot under the cable. Screw in the 4 M3 × 8 countersunk screws. Stick on bumpers if you want them.

Optional: stick a few adhesive wheel-balancing weights on the free right-hand part of the bottom plate (under the USB plug) so the panel doesn't slide when you press it.

![Bottom plate with board posts and light box](img/panel_bottom_plate.png)
