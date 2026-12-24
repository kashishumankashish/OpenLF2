# Arc Striker

An armored fighter with a strong guard and jet boots (record id 62). Turn the mod on in the browser under **Mods**, or
start with `--mod mods/arc-striker`. In the character picker he comes last: press left once from Random.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Arc Bolt | Defend, forward, Attack | 15 | Fast cyan shot, light damage |
| Thruster Dash | Defend, forward, Jump | 50 | Rocket strike forward with a strong knockback |
| Micro-Missiles | Defend, down, Attack | 75 | Three small missiles that follow the nearest enemy |
| Ground Slam | Defend, up, Attack | 60 | Shockwave about 100 pixels to both sides |
| Jet Boost | Defend, up, Jump | 30 | High leap. Attack kicks out of it |
| Long Beam | Defend, Jump, Attack | 200 | Charges, then hits everyone on a line of about 600 pixels, up to three times |
| Hover | Hold Jump while coming down | 1 a frame | Sinks slowly after a jump or Jet Boost |

His guard breaks at 75 points of blocking instead of 31, so it takes at least twice as many hits. Attacks that go
through every guard still do.

## How it is built

- `catalog.lua` adds the fighter and two objects (ids 262 and 263) to the game's list, and the fighter to the picker.
- `object_data.lua` builds the fighter: walking, punches, falling and holding come from Davis in the player's own game
  files, shown with this mod's sprites. None of his specials are kept.
- `hover.lua` is the slow fall. Its speed and cost, the guard, the ids and the keys of each move are in `settings.lua`.
- `data/fighter.txt` holds the speeds and the specials, `data/effects.txt` the bolt, beam and flames,
  `data/missile.txt` the missile. `sprites.lua` maps common moves to cells.
- [SPRITES_GUIDE.md](SPRITES_GUIDE.md) explains how to put in your own art with `tools/pack_sprites.py`.

All pictures and sounds here were made for this mod by `tools/arc-striker/make_assets.py`. No original game assets are
included.

## Limits

- Played by the computer, he fights with the common moves only.
- The common moves' hit areas are Davis's, so a very differently shaped sprite will not match them exactly.
- Recordings and network games need the same version of this mod on both sides.
