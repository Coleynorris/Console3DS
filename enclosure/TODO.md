# Console3DS enclosure: print TODO

## The enclosure in short

- 2-part case, 206 x 86 x 58.9 mm, made in CadQuery: `console3ds_case.py` rebuilds every file in `out/`.
  Change a number in its PARAMETERS block and run `python console3ds_case.py` again (needs `pip install cadquery`).
- **Top shell** (face): screen window, 4 button pockets (X/Y/A/B) + 4 posts for the button back plate,
  joystick opening and 4 joystick posts.
- **Button plate**: screws onto the top shell behind the 4 switches and holds them in.
- **Bottom shell** (back): tray for the breadboard + ESP32, USB-C slot at the bottom-left edge, 6 screw wells.
- The shells line up with a lip on the bottom shell and close with 6 screws from the back.
- `out/assembly.step` shows both shells closed + the button plate (no screen, switches, joystick or breadboard).

## Material

| Part | Material | Why |
|---|---|---|
| Top shell + `test_print` + `test_corner_top` + `button_plate` | PETG (PLA is OK) | no snap parts any more; PETG doesn't soften in a warm car |
| Bottom shell + `test_corner_bottom` | PETG (PLA is OK) | no snap parts, but PETG doesn't soften in a warm car |

- Do not use ABS: it warps on parts this long (206 mm).
- Print the test pieces in **the same material and settings** as the real shells, otherwise the test means nothing.

## Print settings

- Nozzle 0.4, layer height 0.2, 3-4 walls, 20-30% infill, **no supports**.
- Top shell and `test_print` / `test_corner_top`: **face-down** on the bed (the files are already turned that way).
- Bottom shell, `button_plate` and `test_corner_bottom`: flat side down (as exported).
- Turn on **elephant foot compensation** (about 0.1-0.2) in the slicer.
- Each screw hole in the bottom shell has a thin 0.2 mm layer printed over it on purpose; poke it through with the screw or a drill.

## Step 0: fix the joystick screw posts (they were up to ~1 mm off on print 1)

The posts are placed from hole-edge -> PCB-edge measurements, and small errors there add up.
- [ ] With calipers, measure the **centre-to-centre** distance between the joystick module's holes:
      left pair, right pair, top pair, bottom pair (as seen from the front, stick facing you, header on the LEFT).
      Measure outside edge to outside edge of the two holes, then subtract the hole diameter (3.5).
- [ ] Also measure one diagonal (top-left -> bottom-right) to check the holes form a true rectangle.
- [ ] Update `JOY_HOLE_EDGES` in `console3ds_case.py` to match, run the script again.
- [ ] If the holes still don't line up after that: drill the joystick PCB holes out to 3.8 mm for a bit more play.

## Step 1: print the test pieces first (about 1-2 h instead of 6-8 h per shell)

- [ ] `out/test_print.stl`: button piece (4 pockets + plate posts), joystick piece, screen piece
- [ ] `out/button_plate.stl` (needed with the button test piece, and it's the real part too)
- [ ] `out/test_corner_top.stl` + `out/test_corner_bottom.stl`: one corner of each shell

The half-circle notches on the test pieces are normal: a case screw post was cut out there.

Buttons:
- [ ] Put the 4 switches (caps on) into the pockets from the back, legs on either pair of sides.
- [ ] Screw `button_plate` on with 4 x M3x8 (**never M3x10**: it would push through the face).
  The switches can't move, the caps move freely in their holes.
  The posts stop 0.1 mm short on purpose, so the screws press the switches in: tighten until snug, not hard.
  If a switch still rattles, put a paper shim between it and the plate.
- [ ] Put every switch in with its **legs left and right** (seen from the front): the plate only has holes there.
- [ ] Push the jumper plugs onto the legs through the plate holes (4 square holes per switch, one per leg).
- [ ] Close the case with the wires in: there's only about 7 mm above the breadboard for them to bend.
- [ ] Press each cap hard about 30 times: every switch clicks and nothing comes out.

Printed threads (every hole a screw goes into):
- [ ] An M3 screw turns in by hand with a screwdriver, without forcing, and doesn't spin loose when tightened.
- [ ] Too tight: raise `THREAD_MAJOR_D` and `THREAD_MINOR_D` by 0.1. Too loose / strips: lower them by 0.1.
      Then run the script again and reprint only the test piece.
- [ ] Don't over-tighten: printed threads strip if you crank them. Snug is enough.

Joystick:
- [ ] The 4 M3x8 screws turn into the printed threads by hand (a screwdriver, no forcing) and hold; the module sits flat.
- [ ] Tilt the stick all the way in every direction: it doesn't hit the face.

Screen:
- [ ] The PCB goes into the corner frame and lines up with the 4 posts (M3x6; if M3 is too tight in the 3.05 PCB holes, drill them to 3.2).
- [ ] The picture is centred in the window. If it is off, measure by how much and set `SCR_ACTIVE_OFF_X` / `_Y`.

Corner pieces:
- [ ] The two corners slide together (lip fit) without forcing and without wobble.
  The full shell is stiffer than the small corner, so if the corner is already tight, increase `FIT_CLR`.
- [ ] The M3x20 screw goes in from the back and pulls the corners together.
- [ ] A USB-C cable plugs through the slot.

## Step 3: print the real shells

- [ ] Change the numbers in the script if a test failed, run it again, re-print only the test piece that failed.
- [ ] `out/top_shell.stl` (face-down) and `out/bottom_shell.stl` (+ `out/button_plate.stl` if not printed yet).

## Hardware to buy / have

- 6 x M3x20 (case), 4 x M3x8 (joystick), 4 x M3x8 (button plate), 4 x M3x6 (screen): **plain M3 machine screws**,
  they go into threads printed in the posts and bosses.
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

## Changes after print 1 (2026-12-05)

- Buttons: the click-in hooks let go when a cap is pressed (the press pushes the switch straight back into
  the hooks). Replaced by plain pockets + a screwed-on back plate (`button_plate.stl`) that takes the press force.
  The plate has leg slots on all 4 sides of each switch, so the legs can face either way.
- Joystick: the stem rubbed on the hole edge. The module now sits 2 mm closer to the face (stem swings less
  there) and the hole has a 45 deg bevel: 26 mm at the underside, 30 mm at the face top.
- Joystick screw holes were up to ~1 mm off the posts: see Step 0.

## Changes from engineering review 4 (2026-12-05)

- Button plate: each long leg slot is now 2 square holes (3.4 x 3.4, one per leg). The pad under each switch
  was held on by 0.42 mm strips only; now by 1.6 mm bridges.
- Plate posts 7 mm wide (were 6): thicker wall round the screw hole, less risk of cracking.
- Plate posts 0.1 mm shorter (`BP_PRELOAD`), so the screws press the switches in and they don't rattle.

## Changes from engineering review 5 (2026-12-05)

- Joystick bevel 2.3 (was 2.0): opening 26 mm at the underside -> 30.6 mm at the face top, about 0.3 mm more
  room for the tilted stem at the tight edge.
- Verdict: buttons ready. Print `test_print`, `button_plate` and the corner pieces now; print the full top shell
  only after Step 0 (joystick holes) and the joystick tilt test pass.
- Joystick tilt: if the stem or cap rim still hits the face at full tilt, set `JOY_FACE_ABOVE_PCB = 17`.
- In the slicer preview (top shell / test_print, 0.2 layers): the stop-ring underside should end at 4.0 mm and
  the plate post tips at 7.0 mm (that gives the switches about 0.12 mm of preload).
- Measure the switch leg spacing once (model assumes 12.5 x 5; the holes allow about +-0.4).
- Button plate: only 4 leg holes per switch now, on the left and right sides (legs always left/right).

## Printed threads (2026-12-09)

- Every hole a screw goes into (case bosses, joystick, button plate, screen) now has a printed M3 thread
  (pitch 0.5, a bit oversize for print shrink, 45 deg lead-in): plain M3 machine screws, no self-tappers.
  `THREADS = False` in the script brings back the plain self-tap pilot holes.

## Print 1 fixes: screen window + joystick holes (2026-12-11)

- Screen window: opens 1 mm further left (picture was hidden there) and stops 2 mm sooner on the right
  (black band showed). Tune with `SCR_WIN_GROW_LEFT` / `SCR_WIN_GROW_RIGHT`.
- Joystick holes re-measured outer edge to outer edge (A 23.0, B 23.14, C 29.75, D 29.55, hole 3.5):
  the posts were ~1.1 mm too close top-bottom, so only 2 screws went in and the board sat crooked.
  Posts moved to the measured spacing.
- The stick is 0.84 mm off the hole-pattern centre (metal box 8.64 from the left, 4.3 from the right):
  the opening is now centred on the stick, not on the holes. Opening 25.8 (largest that misses the posts).
- Test again with `test_joystick_buttons`: all 4 screws should go in by hand, and the stick should
  not touch the opening edge at full tilt in any direction.
