# Tumbler-lid straw insert

![preview](preview.png)

Replacement for a snapped lid insert, as two parts or as one. Two parts: a plate, and a clip that drops
through it from the top. The clip prints on its side, so its legs bend along the
layers' strands instead of pulling the layers apart at the root.

| File | Use |
|---|---|
| `plate.stl` | the plate, print as placed (flat side down) |
| `clip_short.stl`, `clip_medium.stl`, `clip_long.stl` | grip 8.4 / 9.0 / 9.6 mm, print as placed (on its side) |
| `lid_insert.step` | both parts assembled, for CAD |
| `lid_insert.py` | the source; edit the sizes at the top and rerun |

## Print (0.4 mm nozzle)

PETG, 235-250 C, bed 70-80 C, part fan low, 0.2 mm layers (0.12-0.16 for the clip),
5 walls, 100 % infill on the clip and 40 % or more on the plate. No supports.
Brim on the clip.

## Fit

1. Print the three clips first and try each in the lid's centre hole.
2. Use the shortest one that snaps in with the plate fitted.
3. Print the plate, press the clip through from the top until it sits flush, snap it in.
4. The original has two small bumps underneath. If yours feels loose without them, push
   a stub of 1.75 mm filament into each blind hole and trim it to stand 0.5 mm proud.

Measured with calipers: end width, waist, both thicknesses, straw hole, clip width,
clip reach. Estimated from photos: overall length (89), hub diameter (17.4), grip,
straw hole position (33 from centre), rail width.

## One-piece version

![one piece](preview_one_piece.png)

`one_piece_short.stl`, `one_piece_medium.stl`, `one_piece_long.stl` (same three grips),
`one_piece.step`, and `one_piece_fit_test.stl`: three middle slices marked with
1 / 2 / 3 dots for short / medium / long.

Print it as placed, standing on its long edge. Laid flat, the layers cross the clip
roots and they will snap easily. Supports on, build plate only is enough, 8 mm brim,
0.2 mm layers, 5 walls, 100 % infill, otherwise the same PETG settings.
Print the fit test first and use the shortest grip that latches. Clean support marks
off the lower clip leg so the part can still turn in the lid.
