# Roster plan

New fighters go into one pack, [`mods/multiverse-pack`](../mods/multiverse-pack/README.md): a config file, a 16-cell sheet
and shared moves. It has six so far: Sootwick, Captain Hawser, Clangor, Cockspur, Loam and Blip. The four below were planned as mods of their own; 2 to 4
can be built in the pack, and Oxbarrow, Web Slinger and Arc Striker can move there once it has been tried out.

All are original characters.

| # | Mod | Fighter | Role | State |
| --- | --- | --- | --- | --- |
| 1 | `gamma-titan` | **Oxbarrow**, a horned giant in a wool mantle | Heavy bruiser | Built |
| 2 | `portal-scientist` | **The Doorsmith**, a tall inventor in a mustard coat who carries folding doors | Portals and summons | Next |
| 3 | `notebook-strategist` | **Sable Reckoner**, a masked clockkeeper with an hourglass and a moth-shaped shadow | Glass cannon | Planned |
| 4 | `monster-trainer` | **Tansy Bellwether**, a lantern keeper whose paper lanterns let animals out | Summoner | Planned |

## 2. The Doorsmith

| Keys | Move | How |
| --- | --- | --- |
| D+F+A | Rapid lantern shots | Ball object; Attack again fires the next one, up to five |
| D+F+J | Step through a door behind the nearest enemy | The engine's teleport state, plus a door picture at both ends |
| D+D+A | Wind-up helper, about 8 seconds | A second fighter record on his team, played by the computer |
| D+U+A | Anvil from a door overhead | Falling object, like the boulder |
| D+J+A | Tonic, or a mega beam when his MP is full | Two frame runs, chosen by his MP |

New: removing a helper after some time and one helper at a time. To check: helpers in stage mode and in the score.

## 3. Sable Reckoner

| Keys | Move | How |
| --- | --- | --- |
| D+F+J | Fast dodge | Short dash without a body, so nothing hits |
| D+F+A | Shadow slash | Object that steps out, cuts and fades |
| D+D+A | Thrown bell that stuns | Falling object with the dizzy hit of the Web Shot |
| D+U+A | Knockback aura | Two-sided hit, like the Ground Slam |
| D+J+A | Hourglass: stand still for 2.5 seconds, then heavy delayed damage to the nearest enemy | Any hit ends the frames and with them the move |

New: damage with a delay and a mark over the target. `max_hp` below 500 works; one stage-mode line that fills everyone up
to 500 needs a change. To decide in testing: how much damage is fair (first idea 250), and whether it can finish someone.

## 4. Tansy Bellwether

Each lantern flies a short way, opens, and lets one animal out for one attack.

| Keys | Animal | How |
| --- | --- | --- |
| D+F+A | Storm hare, dashes ahead | Fast piercing object |
| D+F+J | Armadillo, rolls along the ground | Slow object that hits several times |
| D+D+A | Kiln salamander, sweeps with fire | Standing object with burning hits |
| D+U+A | Bramble crane, strikes upwards | Tall hit against jumpers |
| D+J+A | Hill whale, drops from the sky | Large falling object with a shockwave |

New: nothing in the engine. Most of the work is art: five animals in their own cell sizes.
