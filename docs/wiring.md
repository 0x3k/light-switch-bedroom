# Wiring and assembly

## Pin map (NodeMCU v2)

| Board pin | GPIO | Goes to |
|---|---|---|
| D1 | GPIO5 | Key A, other leg to GND |
| D2 | GPIO4 | Key B, other leg to GND |
| D3 | GPIO0 | Key C, other leg to GND (see the note below) |
| D5 | GPIO14 | Red leg of each LED, each through its own 220 Ω |
| D6 | GPIO12 | Green leg of each LED, each through its own 100 Ω |
| D7 | GPIO13 | Blue leg of each LED, each through its own 100 Ω |
| GND | | Shared GND for the 3 keys. Also the LEDs' common leg if they are common cathode. |
| 3V3 | | The LEDs' common leg if they are common anode; then set `led_common_anode: "true"` in the firmware |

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
         |        D5  |--+-- 220R -- LED1 red     LED2 red   -- 220R --+
         |        D6  |--+-- 100R -- LED1 green   LED2 green -- 100R --+
         |        D7  |--+-- 100R -- LED1 blue    LED2 blue  -- 100R --+
         |        GND |--+-- LED1 common (long leg), LED2 common
         +------------+  +-- other leg of keys A, B, C
```

## RGB LED legs: which kind are they?

Common cathode and common anode LEDs look the same, so test one. The longest leg is the common one either way. With the NodeMCU plugged into USB, and a 220 Ω resistor in series:

1. Connect the long leg to **GND**. Touch any other leg through the resistor to **3V3**. If it lights, the LEDs are **common cathode**: keep `led_common_anode: "false"`.
2. If nothing lit, connect the long leg to **3V3**. Touch another leg through the resistor to **GND**. If it lights, they are **common anode**: set `led_common_anode: "true"` and wire the common legs to 3V3 instead of GND.

Note which color each leg lights. A common order with the flat side on the left is red, common, green, blue, but don't count on it.

Why these resistor values: the ESP8266 drives its pins at 3.3 V and should source no more than about 12 mA per pin. With two LEDs sharing each pin, these values keep each pin around 10 mA or less. That is bright enough behind the diffuser and calm at night. If the light bar is too dim, try 68 Ω on green and blue. Don't go lower, or the current per pin gets too high.

To get a neutral white, adjust the colors in Home Assistant or the `COLORS` table in the firmware.

## Assembly

![Inside layout](img/panel_internals.png)

1. **Heat-set inserts.** Press the 4 M3 inserts into the corner columns from the open bottom of the shell.
2. **Switches.** Clip the 3 switches into the plate from the top, through the key well. Orient them all the same way, with the pins toward the back.
3. **Keys to the board.** Solder one leg of each switch to a wire for D1, D2 or D3. Chain the other legs together and run that wire to GND.
4. **LEDs.** Push the 2 LEDs down into the holes in the light box roof on the bottom plate. Bend their legs flat toward the back, right above the roof; there are about 6 mm of space under the top. Solder the resistors in line and cover each joint with heat-shrink.
5. **Board.** Solder the wires to the header pins: either the short stubs on top of the board or the long pins underneath. Then set the board, pins down, on the four posts of the bottom plate, with its USB port facing the right-hand cable slot. Screw it down through its corner holes with 4 M2.5 × 6 screws.
6. **Cable.** Plug the micro-USB cable into the board. Lay the cable into the slot in the right side wall, then cinch a small zip tie around it just inside the wall. The tie can't pass through the slot, so pulling the cable doesn't strain the plug.
7. **Close.** Fit the bottom plate; its tongue fills the slot under the cable. Screw in the 4 M3 × 8 countersunk screws and stick on the bumpers.

Optional: stick a few adhesive wheel-balancing weights on the free right-hand part of the bottom plate (under the USB plug) so the panel doesn't slide when you press it.

![Bottom plate with board posts and light box](img/panel_bottom_plate.png)
