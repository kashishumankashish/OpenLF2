# Gamma Titan (gamma-titan)

A huge, slow bruiser in 100 x 100 cells (record id 63). Turn the mod on in the browser under **Mods**, or start with
`--mod mods/gamma-titan`. In the character picker he comes last: press left once from Random.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Shockwave Clap | Defend, forward, Attack | 60 | Wide wave, about 250 pixels far and deep. Hits everyone in it |
| Shoulder Charge | Defend, forward, Jump | 60 | Runs about 400 pixels through whoever is there |
| Boulder Throw | Defend, down, Attack | 75 | Tears a stone out of the ground. It falls after about 330 pixels |
| Leap Slam | Defend, up, Jump | 70 | High leap, lands about 235 pixels ahead and hits both sides |
| Ground Pound | Defend, up, Attack | 90 | Hits both sides, hardest right next to him, and throws them up |

- **700 HP** instead of 500. The health bar shows it as full.
- **Hits do not stop him** while he winds up a special or charges; he takes 70% of their damage. Fire, ice, attacks that
  go through every guard and a finishing blow still work, and so does hitting him after the wind-up.
- His common attacks hit 30% harder and reach further. He walks, runs and jumps slower than the others.

## How it is built

- `object_data.lua` takes the common moves from Davis in the player's own game files and moves their hit areas into the
  larger cells (`body_scale` in `settings.lua`). None of his specials are kept.
- `weight.lua` makes the boulder fall and turns the end of the leap into the slam.
- `data/fighter.txt` holds the speeds and the specials, `data/effects.txt` the shockwaves, `data/boulder.txt` the stone.
- Two fields of a fighter's record that any mod can set: `max_hp`, and `resist` on a frame (see `object_data.lua`).
- [SPRITES_GUIDE.md](SPRITES_GUIDE.md) explains how to put in your own art with `tools/pack_sprites.py`.

All pictures and sounds here were made for this mod by `tools/gamma-titan/make_assets.py`. No original game assets are
included.

## Limits

- Played by the computer, he fights with the common moves only.
- Picked up or thrown by someone, his larger body may overlap theirs a little.
- Recordings and network games need the same version of this mod on both sides.
