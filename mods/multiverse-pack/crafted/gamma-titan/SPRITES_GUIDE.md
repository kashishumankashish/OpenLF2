# Sprite guide

![Numbered cells](SPRITES_GRID.png)

## Your own art from green-screen strips

1. Put your PNG strips in a folder, for example `my-strips/`, and name them as in the table below: `idle.png`,
   `walk.png`, `clap.png` ...
2. Run this from the project folder (needs `python3 -m pip install Pillow numpy` once):

   ```
   python3 tools/pack_sprites.py my-strips --mod mods/multiverse-pack/crafted/gamma-titan
   ```

3. Look at `SPRITES_GRID.png`, then rebuild or start the game.

You can start with a few strips. Cells without a strip keep the picture they have now.

**What a strip needs**

- Background #00FF00, or transparent. No shadow on the ground.
- Sprites side by side with some green between them, left to right, all facing **right** and all drawn at one size.
- As many sprites as the table says. With more or fewer the script picks or repeats some, and says so.
- `idle.png` is the measure: it is scaled to 70 pixels standing height, and everything else by the same factor.

**When something looks wrong**

| Problem | What to do |
| --- | --- |
| Touching sprites came out as one | Put their number in the name: `walk@4.png` is cut into 4 equal parts |
| One strip was drawn smaller | `--scale run=1.15` |
| He is too small or too tall | `--height 76` |
| Green edges are left | `--edge 4`, or `--tolerance 0.5` if the green is not pure |
| Green parts of his clothes lose colour | `--edge 1` |
| Pixel art gets blurry | `--resample nearest` |
| Only one cell should change | Name the file `cell_40.png` or `cells_40-41.png` |

`portrait.png` in the same folder becomes the character picker's portrait. The small picture of the menus and the status bar shows him standing.

## Cells

| Cells | Strip | Sprites | What it shows |
| --- | --- | --- | --- |
| 0-3 | `idle.png` | 4 | Breathing loop |
| 4-7 | `walk.png` | 4 | Four heavy steps |
| 8 | `guard.png` | 1 | Blocking |
| 9 | `guard-broken.png` | 1 | Thrown open |
| 10-12 | `run.png` | 3 | Three running steps |
| 13 | `brake.png` | 1 | Stopping from a run |
| 14 | `crouch.png` | 1 | Landing |
| 15-17 | `roll.png` | 3 | Tucked, upside down, coming up |
| 18-19 | `heavy-carry.png` | 2 | Arms up, standing and stepping |
| 20 | `jump-start.png` | 1 | Crouching to jump |
| 21-22 | `jump.png` | 2 | Going up, coming down |
| 23-24 | `dash-jump.png` | 2 | Leaping forward, leaping backward |
| 25-26 | `air-kick.png` | 2 | Knee up, leg out |
| 27 | `air-guard.png` | 1 | Blocking in the air |
| 28 | `pick-up.png` | 1 | Reaching down |
| 29 | `drink.png` | 1 | Bottle at the mouth |
| 30-33 | `punch.png` | 4 | Ready, near arm out, ready, far arm out |
| 34-36 | `kick.png` | 3 | Knee up, leg out, leg down |
| 37-38 | `running-strike.png` | 2 | Lunge, fist out |
| 39 | `swing.png` | 1 | Weapon hits and throws |
| 40-42 | `clap.png` | 3 | Arms wide, hands together, holding |
| 43 | `charge-start.png` | 1 | Bracing |
| 44-45 | `charge.png` | 2 | Shoulder first (2 steps) |
| 46-48 | `boulder.png` | 3 | Digging in, stone overhead, thrown |
| 49 | `leap-start.png` | 1 | Crouched |
| 50-51 | `leap.png` | 2 | Rising, coming down with both fists |
| 52 | `leap-landing.png` | 1 | Fists on the ground |
| 53-54 | `hold.png` | 2 | Holding someone, kneeing them |
| 55 | `held.png` | 1 | Being held |
| 56-57 | `hurt.png` | 2 | Hit from the front: light, strong |
| 58 | `hurt-behind.png` | 1 | Hit in the back |
| 59 | `dizzy.png` | 1 | Stunned, also out of breath |
| 60-63 | `fall-back.png` | 4 | Knocked on the back: up, flat, coming down, bouncing |
| 64-65 | `fall-face.png` | 2 | Knocked on the face: up, flat |
| 66 | `lying-back.png` | 1 | Lying on the back |
| 67 | `lying-face.png` | 1 | Lying on the face |
| 68 | `frozen.png` | 1 | Inside an ice block |
| 69 | `burning.png` | 1 | On fire |
| 70-72 | `ground-pound.png` | 3 | Fists raised, fists on the ground, getting up |
| 73-79 | | | Free |

The script puts the lowest pixel of every sprite on the ground line and the middle of the feet on x = 49. For sprites in
the air, running and lying down it uses the middle of the body, and lifts some of them. Both are set for each strip in
`sprites_layout.json` (`anchor`, `lift`). `SPRITES_MAP.json`, written by the script, lists which strip went where.

## The larger cells

Most fighters have 80 x 80 cells; his are 100 x 100, set by `"cell"` in `sprites_layout.json`. Raised arms and long
poses need the room: the script shrinks what does not fit and says so. For another size, change all of these together:

- `cell` and `height` in `sprites_layout.json`
- `w:` and `h:` (one less than the cell) in the `file(...)` line of `data/fighter.txt`, and `centerx:`, `centery:` and
  the hit areas in its frames
- `center_x`, `center_y` and `body_scale` in `settings.lua`, which move the common moves into the new cells

## Without the script

`assets/fighter.bmp` is 1000 x 800 pixels, 24-bit or 8-bit BMP: 10 cells across, 8 down, each 99 x 99 with one empty pixel
to the right and below. Cell `n` starts at x = (n mod 10) x 100, y = (n div 10) x 100. Pure black is transparent; use
(16, 16, 16) for black that shows.

## The other pictures

One column of cells each, one empty pixel to the right of and below every cell. The script does not touch them.

| File | Cells | What it is |
| --- | --- | --- |
| `assets/portrait.bmp` | 120 x 120 | Character picker |
| `assets/small.bmp` | 40 x 45 | Status bar in a match |
| `assets/clap.bmp` | 4 of 79 x 99 | Shockwave growing, fading |
| `assets/boulder.bmp` | 6 of 59 x 59 | Boulder turning (4), rubble (2) |
| `assets/quake.bmp` | 4 of 279 x 69 | Ground breaking open, settling |

`tools/gamma-titan/make_assets.py` draws the placeholders. Running it again overwrites `assets/`, your sheet included.
