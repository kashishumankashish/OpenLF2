# Sprite guide: 16 cells

Without running anything: upload strips to [raw_sprites/](../../raw_sprites/README.md) and the Vercel build packs them.
What follows is for packing by hand.

Four strips, four sprites each. All face **right**, stand on #00FF00 (or are transparent), have green between them and are
drawn at one size.

| Strip | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| `move.png` | **idle** (0) | step 1 (1) | step 2 (2) | run (3) |
| `action.png` | jump (4) | guard (5) | punch, arm out (6) | kick, leg out (7) |
| `hurt.png` | hurt, leaning back (8) | falling, flat in the air (9) | lying on the back (10) | crouch (11) |
| `special.png` | cast, arm forward (12) | dash, leaning far forward (13) | rise, fist up (14) | power, arms up (15) |

The numbers are the cells of the sheet. A move can show any of them: `cell = "cast"` or `cell = 12` in the config.
`sheets/rubber-pirate.png` is an example with numbers, and `tools/multiverse-pack/strips/` has the strips it was made from.

```
python3 tools/pack_sprites.py my-strips --fighter my-hero --size standard
```

| Size | Standing height | Cells |
| --- | --- | --- |
| `small` | 55 pixels | 120 x 120 |
| `standard` | 75 pixels, like the original fighters | 120 x 120 |
| `large` | 88 pixels | 120 x 120 |
| `giant` | 100 pixels | 160 x 160 |

- **The size** is measured on the first sprite of `move.png`; everything else keeps its proportion to it.
- **Afterwards** the size stands in the config, and `--size` is no longer needed.
- **A single strip** can be packed alone if `move.png` is in the folder too; other cells keep their picture.
- **Touching sprites** are cut into four equal parts.
- **`portrait.png`** in the same folder becomes his portrait. Without it that shows him standing. The small picture of the menus and the status bar always does.
- **Another form:** `--fighter my-hero --form giant`, with four strips of its own.
- **Look at the result** in `sheets/my-hero.png`.

If green edges are left, try `--edge 4`; if green clothes lose colour, `--edge 1`; for pixel art, `--resample nearest`.
