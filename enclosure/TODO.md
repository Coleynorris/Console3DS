# Console3DS enclosure: print TODO

## The enclosure in short

- 2-part case, 206 x 86 x 58.9 mm, made in CadQuery: `console3ds_case.py` rebuilds every file in `out/`.
  Change a number in its PARAMETERS block and run `python console3ds_case.py` again (needs `pip install cadquery`).
- **Top shell** (face): screen window, 4 click-in button sockets (X/Y/A/B), joystick opening and 4 joystick posts.
- **Bottom shell** (back): tray for the breadboard + ESP32, USB-C slot at the bottom-left edge, 6 screw wells.
- The shells line up with a lip on the bottom shell and close with 6 screws from the back.
- `out/assembly.step` shows both shells closed (only the shells; no screen, switches, joystick or breadboard).

## Material

| Part | Material | Why |
|---|---|---|
| Top shell + `test_print` + `test_corner_top` | **PETG** | the button snap tabs bend about 2% when a switch clicks in. PLA cracks around 1-1.5% across the layer lines, PETG takes it |
| Bottom shell + `test_corner_bottom` | PETG (PLA is OK) | no snap parts, but PETG doesn't soften in a warm car |

- Do not use ABS: it warps on parts this long (206 mm).
- If you have to print the top shell in PLA, plan a drop of hot glue between each switch and its socket as backup.
- Print the test pieces in **the same material and settings** as the real shells, otherwise the test means nothing.

## Print settings

- Nozzle 0.4, layer height 0.2, 3-4 walls, 20-30% infill, **no supports**.
- Top shell and `test_print` / `test_corner_top`: **face-down** on the bed (the files are already turned that way).
- Bottom shell and `test_corner_bottom`: floor-down (as exported).
- Turn on **elephant foot compensation** (about 0.1-0.2) in the slicer.
- Each screw hole in the bottom shell has a thin 0.2 mm layer printed over it on purpose; poke it through with the screw or a drill.

## Step 1: print the test pieces first (about 1-2 h instead of 6-8 h per shell)

- [ ] `out/test_print.stl`: button piece (4 sockets), joystick piece, screen piece
- [ ] `out/test_corner_top.stl` + `out/test_corner_bottom.stl`: one corner of each shell

The half-circle notches on the test pieces are normal: a case screw post was cut out there.

**The 4 button sockets on the test print are deliberately different** (looking at the front):

| Button | Hook catch gap | Tab thickness |
|---|---|---|
| X (top) | 0.1 | 0.8 |
| Y (left) | 0.2 (same as the real shell) | 0.8 |
| A (right) | 0.3 | 0.8 |
| B (bottom) | 0.2 | 0.7 (thinner, softer) |

## Step 2: check the test pieces

Buttons:
- [ ] Measure a switch across its sides **including the metal clips**. Over 12.15 mm will not fit (socket inside is 12.3).
- [ ] Push each switch (cap on) in from the back with a flat tool: it must **click**.
- [ ] No white marks or cracks at the top of the tabs.
- [ ] The cap moves freely in its hole and does not rub.
- [ ] Press each cap hard about 30 times, then press about 5 kg with your thumb: the switch must stay in.
- [ ] Which socket felt best (clean click, no wobble, stays in)? Set `HOOK_CATCH_CLR` / `TAB_T` to that one.

Joystick:
- [ ] The 4 M3x8 screws bite in the posts, the module sits flat.
- [ ] Tilt the stick all the way in every direction: it doesn't hit the face.

Screen:
- [ ] The PCB goes into the corner frame and lines up with the 4 posts (M3x6, or M2.5 if M3 is too tight in the 3.05 holes).
- [ ] The picture is centred in the window. If it is off, measure by how much and set `SCR_ACTIVE_OFF_X` / `_Y`.

Corner pieces:
- [ ] The two corners slide together (lip fit) without forcing and without wobble.
  The full shell is stiffer than the small corner, so if the corner is already tight, increase `FIT_CLR`.
- [ ] The M3x20 screw goes in from the back and pulls the corners together.
- [ ] A USB-C cable plugs through the slot.

## Step 3: print the real shells

- [ ] Change the numbers in the script if a test failed, run it again, re-print only the test piece that failed.
- [ ] `out/top_shell.stl` (face-down) and `out/bottom_shell.stl`.

## Hardware to buy / have

- 6 x M3x20 (case), 4 x M3x8 (joystick), 4 x M3x6 or M2.5x6 (screen), all self-tapping into plastic.
- Female jumper wires for the switch legs (squeeze the plug with pliers if it's loose on the flat legs).

## Changes from engineering review 3 (2026-12-01)

- Button sockets: no stop ring next to the tabs (`RING_TAB_GAP` 0.9), wider slits (0.8), hook catch gap 0.2,
  caps stick out 1.5 (was 2.0) so the tabs are longer, gentler 31 deg lead-in ramp (about half the push-in force),
  1 mm pocket in the face around each tab root (tab bend down from about 3% to about 1.5%).
- Cap holes 10.8 (were 10.6), more play for the screen PCB in its frame (1.0).
- Middle case screw posts moved to +-34.5 (were 0.39 mm from the lip, now 0.89).
- Lip: 0.5 mm chamfer so the shells slide together; no thin lip strip over the USB-C slot.
- Bottom shell: 3 mm chamfer on the back edge instead of a rounded edge (a round on the bed curls up);
  0.5 mm chamfer at each screw well mouth (elephant foot).
