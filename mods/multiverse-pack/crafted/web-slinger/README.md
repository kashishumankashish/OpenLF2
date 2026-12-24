# Web Slinger

A fast, acrobatic fighter (record id 61). He is part of the [fighter pack](../../README.md), which has everything about turning it on.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Web Shot | Defend, forward, Attack | 30 | Fast shot. Light damage; holds a standing target dizzy for about a second |
| Web Zip | Defend, forward, Jump | 40 | Flying kick along a white line. Knocks down |
| Web Yank | Defend, down, Attack | 35 | Line attack at up to about 230 pixels. Pulls the target in while it is stunned |
| Web Swing | Defend, up, Jump | 30 | High leap up and forward. Attack kicks out of it |
| Rising Uppercut | Defend, up, Attack | 45 | Launches the target. Good against jumpers |

## How it is built

- `../../lib/crafted.lua` builds the fighter: walking, punches, falling and holding come from Davis in the player's own game
  files, shown with his own sprites. None of his specials are kept.
- `data/fighter.txt` holds the speeds and the five specials, `data/thread.txt` the shot, line and rope.
- `settings.lua` has the ids and which keys start which move. `sprites.lua` maps common moves to cells.
- [SPRITES_GUIDE.md](SPRITES_GUIDE.md) explains how to put in your own art.

`tools/web-slinger/make_assets.py` draws the webs and makes the sounds. It does not touch his sprites and portraits, which
`tools/pack_sprites.py` packs. No original game assets are included.

## Limits

- Being hit already, the target may fall from the shot instead of being held.
- The common moves' hit areas are Davis's, moved into the larger cells and not resized: they fit a fighter of about 67
  pixels, his height. With sprites of another height, change `body_scale` in `settings.lua` and the areas in
  `data/fighter.txt` too.
- Recordings and network games need the same version of the pack on both sides.
