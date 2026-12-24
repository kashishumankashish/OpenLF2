# Web Slinger

A fast, acrobatic fighter (record id 61). Turn the mod on in the browser under **Mods**, or start with
`--mod mods/web-slinger`. In the character picker he comes last: press left once from Random.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Web Shot | Defend, forward, Attack | 30 | Fast shot. Light damage; holds a standing target dizzy for about a second |
| Web Zip | Defend, forward, Jump | 40 | Flying kick along a white line. Knocks down |
| Web Yank | Defend, down, Attack | 35 | Line attack at up to about 220 pixels. Pulls the target in while it is stunned |
| Web Swing | Defend, up, Jump | 30 | High leap up and forward. Attack kicks out of it |
| Rising Uppercut | Defend, up, Attack | 45 | Launches the target. Good against jumpers |

## How it is built

- `catalog.lua` adds the fighter and one effect object (id 261) to the game's list, and the fighter to the picker.
- `object_data.lua` builds the fighter: walking, punches, falling and holding come from Davis in the player's own game
  files, shown with this mod's sprites. None of his specials are kept.
- `data/fighter.txt` holds the speeds and the five specials, `data/thread.txt` the shot, line and rope.
- `settings.lua` has the ids and which keys start which move. `sprites.lua` maps common moves to cells.
- [SPRITES_GUIDE.md](SPRITES_GUIDE.md) explains how to put in your own art.

All pictures and sounds here were made for this mod by `tools/web-slinger/make_assets.py`. No original game assets are
included.

## Limits

- Being hit already, the target may fall from the shot instead of being held.
- Played by the computer, he fights with the common moves only.
- The common moves' hit areas are Davis's, so a very differently shaped sprite will not match them exactly.
- Recordings and network games need the same version of this mod on both sides.
