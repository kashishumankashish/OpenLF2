# Fighter pack

One mod for the whole roster. Every fighter is one config file and one packed sprite sheet; the moves come from a shared
library. Turn it on in the browser under **Mods**, or start with `--mod mods/multiverse-pack`. In the character picker the
pack comes last: press left from Random.

## The fighters so far

**Sootwick** (`shadow-vigilante`), a chimney sweep who works at night. Press left once.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Sweep Hook | Defend, forward, Attack | 35 | Boomerang. Flies through everyone, hits once each way |
| Smoke Step | Defend, forward, Jump | 50 | Appears behind the nearest enemy and strikes |
| Soot Cloud | Defend, down, Attack | 60 | Stays 4 seconds and keeps hurting whoever stands in it |
| Clockwork Stove | Defend, up, Attack | 80 | Turret for 8 seconds. One hit from an enemy breaks it |

**Captain Hawser** (`rubber-pirate`), an old captain with ship's ropes for sleeves. Press left twice.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Long Rope Punch | Defend, forward, Attack | 25 | Reaches 200 pixels |
| Mooring Kick | Defend, forward, Jump | 40 | Reaches 160 pixels, knocks down |
| All Hands | Defend, down, Attack | 90 | A crab fights at his side for 10 seconds |
| Storm Swell | Defend, Jump, Attack | 50 | Giant form until the MP run out, or the same keys again |
| Red health | Always | | The dark part of the health bar heals fast after 1.5 seconds without a hit |

The giant takes half the damage, is not stopped by hits while he stands, walks or attacks, and has one longer, harder
punch (Defend, forward, Attack).

## Adding a fighter

1. Draw four green-screen strips of four sprites each: see [SPRITES_GUIDE.md](SPRITES_GUIDE.md).
2. `python3 tools/pack_sprites.py my-strips --fighter my-hero --size standard`

   This writes `assets/my-hero.bmp`, his portraits and, if there is none, `fighters/my-hero.lua` to start from.
3. Change the moves in `fighters/my-hero.lua`. Nothing else has to be listed or edited.

```lua
return {
    name = "My Hero",
    size = "standard",                                   -- small, standard or giant
    hp = 500,                                            -- 500 if left out
    power = 1,                                           -- how hard his common attacks hit
    guard = 31,                                          -- how much blocking he takes before his guard breaks
    speed = {walk = 5, run = 10, jump = 16.5, dash = 10, dash_far = 16},
    regen = {per_second = 12, delay = 1.5},              -- optional
    moves = {
        {keys = "Fa", kind = "boomerang", name = "Boomerang", mp = 35, damage = 25},
        {keys = "Ua", kind = "turret", name = "Turret", mp = 80, seconds = 8},
    },
}
```

`keys`, always after Defend: `Fa` forward + Attack, `Ua` up + Attack, `Da` down + Attack, `Fj` `Uj` `Dj` the same with
Jump, `ja` Jump + Attack.

## Kinds of moves

Each file in `lib/` starts with a list of all its settings.

| `kind` | What it does | Main settings |
| --- | --- | --- |
| `boomerang` | Goes through everyone and comes back to the thrower | `damage`, `range`, `speed` |
| `teleport` | Behind the nearest enemy, in smoke | `range`, `gap`, `hidden`, `strike` |
| `hazard` | Cloud on the ground that hurts again and again | `seconds`, `every`, `damage`, `limit` |
| `turret` | Shoots at the nearest enemy by itself | `seconds`, `every`, `range`, `shot` |
| `ally` | Calls another fighter of the pack, played by the computer | `fighter`, `seconds`, `hp` |
| `reach` | Punch or kick with a limb that shoots out | `damage`, `limb`, `height`, `push`, `lift` |
| `transform` | Turns into one of his `forms` until the MP run out | `form` |

- **Forms** have their own `size`, `speed` and `moves`, and `drain` (MP a second), `armor` (damage is divided by it) and
  `steady` (hits do not interrupt him). Pack their sheet with `--fighter my-hero --form giant`.
- **Helpers** that only come when called have `playable = false`, like `fighters/deckhand.lua`.
- **Own pictures** for what a move throws or places: `sprite = {file = "my-hook", w = 39, h = 39, rows = 4}` for
  `assets/my-hook.bmp`. The cells stand below each other with one empty pixel after each.
- **A new kind** is a file in `lib/` and a line in `lib/moves.lua`.

## How it is built

- `registry.lua` reads every config and gives out the record ids: fighters from 64, forms and objects from 400.
- `lib/fighter.lua` takes the common moves from Davis in the player's own game files, resizes them and adds the specials.
- `lib/runtime.lua` runs the events and rules of a move once a frame; `physics.lua` calls it.
- `package.manifest` uses folder patterns such as `fighters/*.lua`, so new files are found by themselves.

The placeholder pictures and sounds were made for this mod by `tools/multiverse-pack/make_placeholders.py`. No original
game assets are included.

## Limits

- Played by the computer, fighters use the common moves only.
- With 16 cells several common moves share a picture; the timing and hit areas are still their own.
- Clouds also swallow shots that can be hit.
- Adding a fighter changes the ids of the others, so recordings and network games need the same pack on both sides.
