# Sprite guide

To use your own art, replace `assets/fighter.bmp` with a picture on the same grid. Nothing else has to change.
`SPRITES_GRID.png` shows the present sprites with every cell numbered.

![Numbered cells](SPRITES_GRID.png)

The quick way is `python3 tools/pack_sprites.py my-strips --mod mods/multiverse-pack/crafted/web-slinger`, which builds the sheet from
green-screen PNG strips. Add `--edge 10` if a green fringe is left around him. The strip names are in `sprites_layout.json`; the
[arc-striker guide](../arc-striker/SPRITES_GUIDE.md) explains the script.

## Format

- **File:** BMP, 24-bit or 8-bit, uncompressed. PNG does not work.
- **Size:** 1200 x 840 pixels: 10 cells across, 7 down.
- **Height:** 75 pixels when he stands. His hit areas are made for that.
- **Cells:** 119 x 119 pixels each, with 1 empty pixel to the right of and below every cell. Cell `n` starts at
  x = (n mod 10) x 120, y = (n div 10) x 120. Counting starts at 0, left to right, then down.
- **Transparent:** pure black (0, 0, 0). For black that shows, use a very dark grey such as (16, 16, 16).
- **Hard edges:** no smoothing against the background; half-dark edge pixels show up as a dark fringe.
- **Direction:** draw everything facing **right**. The game mirrors it.
- **Position:** centre the body on x = 59. When standing, the feet touch the bottom of the cell. In the air and lying
  down, keep the body where the present sprites have it, because the hit areas do not move with the picture.

## Cells

| Cells | Name | What it shows |
| --- | --- | --- |
| 0-3 | **Idle** | Breathing loop |
| 4-7 | **Walk** | Four steps |
| 8 | Guard | Blocking |
| 9 | Guard broken | Thrown open |
| 10-12 | **Run** | Three steps |
| 13 | Brake | Stopping from a run |
| 14 | Crouch | Landing |
| 15-17 | Roll | Tucked, upside down, coming up |
| 18-19 | Heavy carry | Arms up, standing and stepping |
| 20 | **Jump** | Crouching to jump |
| 21-22 | **Jump** | Going up, coming down |
| 23 | Dash | Leaping forward |
| 24 | Dash | Leaping backward |
| 25-26 | **Kick** (air) | Knee up, leg out |
| 27 | Air guard | Blocking in the air |
| 28 | Pick up | Reaching down |
| 29 | Drink | Bottle at the mouth |
| 30-31 | **Punch** 1 | Ready, near arm out |
| 32-33 | **Punch** 2 | Ready, far arm out |
| 34-36 | **Kick** (finisher) | Knee up, leg out, leg down |
| 37-38 | Running strike | Lunge, fist out |
| 39 | Swing or throw | Weapon hits and throws |
| 40-41 | **Web Shot** | Wind-up, arm out. Cell 40 also starts the Web Yank |
| 42 | **Web Zip** | Crouched wind-up |
| 43-44 | **Web Zip** | Take-off, flying kick |
| 45-46 | **Web Yank** | Both arms out, pulling back |
| 47 | **Web Swing** | Arm up, taking off |
| 48-49 | **Web Swing** | Hanging, letting go |
| 50-52 | **Rising Uppercut** | Crouch, fist up, top of the jump |
| 53-54 | Hold | Holding someone, kneeing them |
| 55 | Held | Being held |
| 56-57 | **Hurt** (front) | Light, strong |
| 58 | **Hurt** (behind) | Hit in the back |
| 59 | **Dizzy** | Stunned, also out of breath |
| 60-63 | **Fallen** (on the back) | Knocked up, flat, coming down, bouncing |
| 64-65 | **Fallen** (on the face) | Knocked up, flat |
| 66 | **Fallen** | Lying on the back |
| 67 | **Fallen** | Lying on the face |
| 68 | Frozen | Inside an ice block |
| 69 | Burning | On fire |

## The other pictures

| File | Size | What it is |
| --- | --- | --- |
| `assets/portrait.bmp` | 120 x 120 | Character picker |
| `assets/small.bmp` | 40 x 45 | Status bar in a match |
| `assets/shot.bmp` | 160 x 40, four 39 x 39 cells | Shot in flight (2), snare around the target (2) |
| `assets/line.bmp` | 224 x 30, three 223 x 9 cells | White line, short, middle and long |
| `assets/rope.bmp` | 160 x 80, two 79 x 79 cells | Swing rope, solid and fading |

## Changing which cell a move uses

- Common moves (walking, punches, falling ...): the lists in `sprites.lua`.
- The five specials: `pic:` in `data/fighter.txt`.
- A sheet with more cells: change `row:` (cells across) and `col:` (cells down) in the `file(...)` line of
  `data/fighter.txt`. At most 500 cells.

`tools/web-slinger/make_assets.py` draws `shot.bmp`, `line.bmp` and `rope.bmp` and makes the sounds. Running it again
overwrites those, never his sprites or portraits.
