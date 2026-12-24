# Hellfire Rider: new art in 14 strips

He has 70 cells instead of 16. `mods/multiverse-pack/sheets/hellfire-rider.png` shows them with their numbers.

## 1. The master sprite

Attach your reference sprite in AI Studio:

> Redraw this exact character as a 2D beat-'em-up game sprite: 3/4 side view facing right, relaxed fighting stance, full
> body, feet visible. Crisp dark outline, simple cel shading. Flat pure green #00FF00 background. No shadow, no text, no
> green on the character.

Keep the best one. Every strip starts from it, never from another strip.

## 2. The strips

For each row, attach **two** pictures: first the master, then the pose guide with the same cells from
`tools/multiverse-pack/strips/hellfire-rider/` (for `00_idle.png` that is `cells_0-3.png`). Put the number and the poses of
the row into this prompt:

> Image 1 is the character. Image 2 is a pose guide. Draw the character of image 1 in the NUMBER poses of image 2, in the
> same order from left to right: POSES. Same design, colours, outline and size in every pose, facing right as in the
> guide. One row, wide gaps so that nothing touches. Flat pure green #00FF00 background. No shadow, no text, no motion
> blur, no effects.

| Save as | Number | Poses |
| --- | --- | --- |
| `00_idle.png` | 4 | breathing in a fighting stance: up, sinking, lowest, rising |
| `cells_4-7.png` | 4 | half a walking stride: near leg in front, legs passing, legs passing further, far leg in front |
| `cells_8-13.png` | 6 | guarding; guard knocked open; running with the near leg in front; running, legs passing; running with the far leg in front; braking hard |
| `cells_14-19.png` | 6 | crouching; three steps of a forward roll; standing with both arms straight up; the same stepping with the other leg |
| `cells_20-24.png` | 5 | about to jump; rising in the air; coming down; leaping far forward; the same leap with arms spread |
| `cells_25-29.png` | 5 | in the air with the knee up; flying kick; guarding in the air; bending down to pick something up; drinking |
| `cells_30-33.png` | 4 | near fist pulled back; near fist punching out; far fist pulled back; far fist punching out |
| `cells_34-39.png` | 6 | knee raised; high kick, leg straight; foot coming down; running shoulder strike; the same with the arm out; swinging down a held weapon |
| `cells_40-44.png` | 5 | arm wound up far behind; whipping the arm straight forward; hopping onto a cart; riding it bent forward; riding it lower |
| `cells_45-50.png` | 6 | both arms up holding a pan; pouring it out in front; four steps of swinging a lasso overhead |
| `cells_51-55.png` | 5 | both arms wide open; clapping both hands together in front; holding an enemy by the collar; holding and kneeing him; hanging helpless |
| `cells_56-59.png` | 4 | hit, leaning back; hit harder; hit from behind, bending forward; dizzy, head hanging |
| `cells_60-65.png` | 6 | four steps of being thrown onto the back; two steps of being thrown onto the face |
| `cells_66-69.png` | 4 | lying on the back; lying face down; frozen in a block of ice; on fire |

## 3. Into the game

Upload the PNG files to this folder and commit. The next Vercel build packs them. Start with `00_idle.png`: it sets his size
and his portrait. A strip that is missing keeps the present picture.

- **All strips at one size.** If he comes out larger in one of them, ask for that strip again or resize it.
- **Pure green or transparent only.** Magenta is refused.
- **Two sprites touch?** Put their number in the name: `cells_60-65@6.png`.
- The sausages, trolley, flames, lasso and pot are separate pictures. Leave them out.
- **Custom Sprites** in the browser takes the seven strips of [the general guide](../README.md) only. They fill his 70
  cells too, but with repeats.
