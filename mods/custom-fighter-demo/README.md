# Custom fighter demo

Makes one existing fighter, **Davis**, a little faster and his special moves cheaper. It is a small
starting point for your own fighter mod: change the numbers in `tuning.lua`.

| File | What it does |
| --- | --- |
| `package.manifest` | Names the mod, asks for `base@1`, adds `tuning.lua` and extends `base/game/object_data` |
| `tuning.lua` | The fighter's id and the multipliers |
| `object_data.lua` | The decorator: returns a changed copy of that fighter's record |

In the browser, tick **custom-fighter-demo** under **Mods**. Elsewhere, start with
`--mod mods/custom-fighter-demo`.

- The numbers are multipliers on the player's own game files. The mod contains no original assets or data.
- `special_cost` changes the MP taken when a move starts. MP that a move takes later, for example for
  each extra shot, stays as it is.
- The computer's Davis is changed too.
- A recording plays only with the same tuning it was made with, and network players need the same mod.
