# Your own sprites

Open a fighter's folder, **Add file > Upload files**, commit to `main`. The next Vercel build packs the strips into the
fighter's sheet; nothing has to be run by hand. On a phone, use GitHub in the browser.

Without GitHub: **Custom Sprites** on the start page of the web version takes the same strips, whatever their file names,
and keeps them in that browser only.

| File | Sprites, left to right |
| --- | --- |
| `00_idle.png` | Standing, a loop. The first one sets his size, and his portrait if there is no `portrait.png` |
| `01_walk.png` | Walking, a loop |
| `02_mobility.png` | 1 run, 2 jump, 3 dash, 4 crouch, 5 guard (optional: without it he crouches) |
| `03_attacks.png` | 1 punch with the arm out, 2 kick with the leg out |
| `04_specials.png` | 1 cast with the arm forward, 2 rise with the fist up, 3 power with both arms up |
| `05_hurt.png` | 1 hurt, 2 falling, 3 lying on the back |
| `06_fx.png` | Optional: the frames of **one** effect, see below |
| `portrait.png` | Optional: his face |

- **Order matters.** Sprites after the listed ones are not used.
- **Background** #00FF00 or transparent, with some of it between the sprites. PNG only.
- All sprites face **right** and all strips are drawn at **one size**.
- **Touching sprites:** put their number in the name, `03_attacks@2.png`.
- **A few strips are enough.** What has no strip keeps its present picture.
- **Loops:** most fighters have 16 cells: one for standing (the first sprite) and two for walking. Iron Man, Gamma
  Titan, Spiderman, Ghost Rider, Rick Sanchez, Batman, Eren Yeager (his giant too), Harry Potter, Ash
  Ketchum, Saitama, Light Yagami, Heisenberg and Rick's helper show four of each (Light stands in the second and the last one
  only).
- **Single cells:** `cells_30-33.png` or `cell_40.png` fills just those. Ghost Rider has a [guide](hellfire-rider/README.md)
  with a strip and a prompt for each of his 70 cells.

When a picture cannot be packed the Vercel build fails and the site stays as it was. The end of the build log names the
file and the problem.

## Size

The build uses `size` in `mods/multiverse-pack/fighters/<fighter>.lua`: `small` (55 pixels), `standard` (75), `large` (88) or
`giant` (100). Change it there. The three with data files of their own have fixed sizes: Iron Man 52 pixels, Spiderman
75, Hulk 70.

## What 06_fx.png replaces

| Folder | Effect |
| --- | --- |
| `alien-experiment` | Plasma Blasters |
| `arc-striker` | Arc Bolt: two frames in flight, two bursting |
| `chaos-mage` | Homing Needles |
| `chaos-merc` | Dual Pistols |
| `crystal-chemist` | Volatile Crystal |
| `echo-ringer-beast` | the marks of its common blows |
| `echo-ringer` | the first ring of The Great Toll |
| `feral-claws` | Cross Rake |
| `gamma-titan` | Shockwave Clap |
| `hellfire-rider` | Grease Fire |
| `jack-box` | nothing, he has no specials |
| `lamplighter-agate` | the splinters of Splinter Volley |
| `lamplighter-calder` | the embers of Coal Slide |
| `lamplighter-dunmore` | the wave of Double Applause |
| `lamplighter-whisk` | the whirlwind of Dust Devil |
| `lamplighter` | the flash when he turns a pane or changes form |
| `monster-trainer` | Volt Dash |
| `mystic-sorcerer` | Urchin Volley |
| `notebook-strategist` | Shadow Slash |
| `off-duty-hero` | Draught |
| `portal-scientist` | Laser Pistol |
| `rubber-pirate` | Stretch Axe |
| `shadow-vigilante` | Curved Boomerang |
| `star-sentinel` | Revolving Door |
| `storm-god` | Hammer Throw |
| `titan-shifter-giant` | Roar |
| `titan-shifter` | the lightning of Giant Shift |
| `wand-duelist` | Red Bolt |
| `web-slinger` | Web Shot |

`jack-box` is Rick Sanchez's helper and `titan-shifter-giant` is what Eren Yeager turns into; `echo-ringer-beast` is what Tolliver does,
and `lamplighter-calder`, `-whisk`, `-dunmore` and `-agate` are the four forms of Tobin Wicks. A folder with a new
name makes a new fighter with one simple move.
