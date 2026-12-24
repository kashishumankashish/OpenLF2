# Fighter pack

One mod for the whole roster. Every fighter is one config file and one packed sprite sheet; the moves come from a shared
library. Turn it on in the browser under **Mods**, or start with `--mod mods/multiverse-pack`. In the character picker the
pack comes last. With no other mod on, press left from Random: once for Loam, 2 Clangor, 3 Sootwick, 4 Captain Hawser,
5 Cockspur, 6 Blip.

## The fighters so far

**Sootwick** (`shadow-vigilante`), a chimney sweep who works at night.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Sweep Hook | Defend, forward, Attack | 35 | Boomerang. Flies through everyone, hits once each way |
| Smoke Step | Defend, forward, Jump | 50 | Appears behind the nearest enemy and strikes |
| Soot Cloud | Defend, down, Attack | 60 | Stays 4 seconds and keeps hurting whoever stands in it |
| Clockwork Stove | Defend, up, Attack | 80 | Turret for 8 seconds. One hit from an enemy breaks it |

**Captain Hawser** (`rubber-pirate`), an old captain with ship's ropes for sleeves.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Long Rope Punch | Defend, forward, Attack | 25 | Reaches 200 pixels |
| Mooring Kick | Defend, forward, Jump | 40 | Reaches 160 pixels, knocks down |
| All Hands | Defend, down, Attack | 90 | A crab fights at his side for 10 seconds |
| Storm Swell | Defend, Jump, Attack | 50 | Giant form until the MP run out, or the same keys again |
| Red health | Always | | The dark part of the health bar heals fast after 1.5 seconds without a hit |

The giant takes half the damage, is not stopped by hits while he stands, walks or attacks, and has one longer, harder
punch (Defend, forward, Attack).

**Clangor** (`storm-god`), a silver church bell that walks and carries its own mallet. 650 HP, heavy hits, medium speed.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Hammer Throw | Defend, forward, Attack | 40 | Flies through everyone and comes back, hitting both ways |
| Hammer Flight | Defend, forward, Jump | 50 | Flies across the lane. Hits do half damage and do not stop it |
| Sky Crash | Defend, down, Attack | 70 | Leaps high onto a near enemy; the ground around bursts with lightning |
| Sky Lightning | Defend, up, Attack | 80 | Strikes up to three enemies nearby |
| Storm Overdrive | Defend, Jump, Attack | 120 | 8 seconds of faster attacks and an aura that zaps whoever touches it |

**Cockspur** (`chaos-merc`), a rooster for hire with a sabre. Quick attacks, and red health heals very fast.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Dual Pistols | Defend, forward, Attack | 18 | Three quick shots |
| Blade Cyclone | Defend, forward, Jump | 45 | Spins forward and stays on whoever it meets |
| Teleport Belt | Defend, down, Attack | 30 | Behind the nearest enemy in a puff of smoke |
| Rising Slash | Defend, up, Attack | 40 | Uppercut that launches high |
| Grenade Toss | Defend, Jump, Attack | 75 | Three grenades that hop and go off one after the other |

**Loam** (`titan-shifter`), a clay gardener with two sickles. The fastest on the ground after Blip, 450 HP.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Wire Zip Slash | Defend, forward, Attack | 35 | Pulls himself to an enemy up to 270 pixels ahead and spins |
| Spinning Rush | Defend, forward, Jump | 40 | A long spinning dash |
| Vertical Launch | Defend, up, Jump | 25 | High leap; Attack in the air cuts downwards |
| Giant Shift | Defend, Jump, Attack | 60 | A pillar of lightning throws everyone back and he is a giant until the MP run out |

The giant takes 40 percent of the damage, does not flinch and hits more than twice as hard. His own moves are **Roar**
(Defend, up, Attack), a wave all around him, and **Kiln Charge** (Defend, forward, Jump).

**Blip** (`alien-experiment`), a small blue blob with one eye. 420 HP, hard to hit, and no two of its jumps are the same.

| Move | Keys | MP | What it does |
| --- | --- | --- | --- |
| Plasma Blasters | Defend, forward, Attack | 25 | Four quick bolts |
| Spinning Furball | Defend, forward, Jump | 45 | Bounces through a crowd as a ball |
| Four-Arm Frenzy | Defend, down, Attack | 35 | Claws on the spot, many hits |
| Wild Chomp | Defend, up, Attack | 30 | Short leaping bite that throws far |
| Manic Pounce | Defend, up, Jump | 45 | Comes down on an enemy up to 420 pixels away |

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
    regen = {per_second = 12, delay = 1.5},              -- optional: red health heals fast
    haste = 1.3,                                         -- optional: attacks play faster
    erratic = 0.25,                                      -- optional: every jump is different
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
| `rush` | Dash that hits again and again: flying, spinning, rolling, charging | `speed`, `beats`, `damage`, `finish`, `grind`, `resist`, `fly`, `bounce`, `wire` |
| `flurry` | A rush on the spot | the same |
| `leap` | Jumps and comes down hard; also uppercuts | `up`, `forward`, `aim`, `rising`, `falling`, `slash`, `shock` |
| `burst` | Several shots in a row | `shots`, `between`, `shot` |
| `lob` | Throws things that hop and go off | `count`, `fuse`, `blast` |
| `blast` | Hits everyone around once | `damage`, `push`, `width`, `sprite` |
| `strikes` | A blast on each of the nearest enemies | `limit`, `range`, and those of `blast` |
| `buff` | Faster attacks and a hurting aura for a while | `seconds`, `haste`, `damage` |
| `transform` | Turns into one of his `forms` until the MP run out | `form`, `pillar` |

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
