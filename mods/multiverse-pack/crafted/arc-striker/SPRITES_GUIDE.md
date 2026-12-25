# Sprite guide

![Numbered cells](SPRITES_GRID.png)

## Your own art from green-screen strips

1. Put your PNG strips in a folder, for example `my-strips/`, and name them as in the table below: `idle.png`,
   `walk.png`, `arc-bolt.png` ...
2. Run this from the project folder (needs `python3 -m pip install Pillow numpy` once):

   ```
   python3 tools/pack_sprites.py my-strips --mod mods/multiverse-pack/crafted/arc-striker
   ```

3. Look at `SPRITES_GRID.png`, then rebuild or start the game.

You can start with a few strips. Cells without a strip keep the picture they have now.

**What a strip needs**

- Background #00FF00, or transparent. No shadow on the ground.
- Sprites side by side with some green between them, left to right, all facing **right** and all drawn at one size.
- As many sprites as the table says. With more or fewer the script picks or repeats some, and says so.
- `idle.png` is the measure: it is scaled to 52 pixels standing height, and everything else by the same factor.

**When something looks wrong**

| Problem | What to do |
| --- | --- |
| Touching sprites came out as one | Put their number in the name: `walk@4.png` is cut into 4 equal parts |
| One strip was drawn smaller | `--scale run=1.15` |
| He is too small or too tall | `--height 58` |
| Green edges are left | `--edge 4`, or `--tolerance 0.5` if the green is not pure |
| Green parts of his clothes lose colour | `--edge 1` |
| Pixel art gets blurry | `--resample nearest` |
| Only one cell should change | Name the file `cell_40.png` or `cells_40-41.png` |

`portrait.png` in the same folder becomes the character picker's portrait. The small picture of the menus and the status bar shows him standing.

## Cells

| Cells | Strip | Sprites | What it shows |
| --- | --- | --- | --- |
| 0-3 | `idle.png` | 4 | Breathing loop |
| 4-7 | `walk.png` | 4 | Hovering forward |
| 8 | `guard.png` | 1 | Blocking |
| 9 | `guard-broken.png` | 1 | Thrown open |
| 10-12 | `run.png` | 3 | Skimming fast over the ground |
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
| 40-41 | `arc-bolt.png` | 2 | Wind-up, arm out |
| 42 | `thruster-dash-start.png` | 1 | Crouched wind-up |
| 43-44 | `thruster-dash.png` | 2 | Take-off, flying strike |
| 45-46 | `micro-missiles.png` | 2 | Bracing, leaning while they launch |
| 47-49 | `ground-slam.png` | 3 | Arms up, fists on the ground, getting up |
| 50 | `jet-boost-start.png` | 1 | Crouched |
| 51-52 | `jet-boost.png` | 2 | Rising straight up, slowing down |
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
| 70-72 | `long-beam.png` | 3 | Charging, firing (2) |
| 73-74 | `hover.png` | 2 | Hanging in the air on the jets (2) |
| 75-79 | | | Free |

The script puts the lowest pixel of every sprite on the ground line and the middle of the feet on x = 39. For sprites in
the air, running and lying down it uses the middle of the body, and lifts some of them. Both are set for each strip in
`sprites_layout.json` (`anchor`, `lift`). `SPRITES_MAP.json`, written by the script, lists which strip went where.

## Without the script

`assets/fighter.bmp` is 800 x 640 pixels, 24-bit or 8-bit BMP: 10 cells across, 8 down, each 79 x 79 with one empty pixel
to the right and below. Cell `n` starts at x = (n mod 10) x 80, y = (n div 10) x 80. Pure black is transparent; use
(16, 16, 16) for black that shows.

## The other pictures

One column of cells each, one empty pixel to the right of and below every cell. The script does not touch them.

| File | Cells | What it is |
| --- | --- | --- |
| `assets/portrait.bmp` | 120 x 120 | Character picker |
| `assets/small.bmp` | 40 x 45 | Status bar in a match |
| `assets/bolt.bmp` | 4 of 59 x 39 | Bolt in flight (2), burst (2) |
| `assets/missile.bmp` | 4 of 39 x 19 | Missile in flight (2), burst (2) |
| `assets/shockwave.bmp` | 3 of 199 x 59 | Ring growing |
| `assets/beam.bmp` | 4 of 599 x 59 | Starting, full (2), fading |
| `assets/exhaust.bmp` | 5 of 79 x 39 | Flame behind the dash (3), dust of the boost (2) |

`tools/arc-striker/make_assets.py` draws the placeholders. Running it again overwrites `assets/`, your sheet included.
