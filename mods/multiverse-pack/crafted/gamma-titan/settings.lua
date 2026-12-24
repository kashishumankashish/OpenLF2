-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

return {
    -- Record ids: the fighter, the object with the shockwaves, and the boulder. `oid:` in data/fighter.txt names the
    -- last two.
    fighter_id = 63,
    effects_id = 264,
    boulder_id = 265,
    fighter_path = "mods/multiverse-pack/gamma-titan/fighter.txt",
    effects_path = "mods/multiverse-pack/gamma-titan/effects.txt",
    boulder_path = "mods/multiverse-pack/gamma-titan/boulder.txt",
    -- The common moves (walking, punches, falling, holding ...) come from this fighter in the player's own
    -- game files: 11 is Davis. Frames from `first_own_frame` on are only his own.
    base_fighter_id = 11,
    first_own_frame = 235,
    -- The common moves are made for 79 x 79 cells. Here is where his feet are in the larger ones, how much larger
    -- his hit areas and reach are, and how much harder his common attacks hit.
    center_x = 49,
    center_y = 99,
    body_scale = 1.25,
    damage_scale = 1.3,
    -- Other fighters have 500.
    max_hp = 700,
    -- The frames a special move can start from, and the move each key sequence starts
    -- (F forward, U up, D down; a attack, j jump; always after Defend).
    special_frames = {0, 1, 2, 3, 5, 6, 7, 8, 110, 111},
    specials = {Fa = 240, Fj = 250, Da = 260, Uj = 270, Ua = 280},
    -- Frames in which a hit does not stop him, and the percentage of its damage that he takes.
    resist = {percent = 70, frames = {240, 250, 251, 252, 253, 254, 260, 261, 270, 280, 281}},
    -- The leap: its frames in the air, the frame when he lands, and the extra pull downwards.
    leap = {first = 271, last = 273, land = 274, pull = 0.6},
    boulder_weight = 0.5,
    has_rules = true, -- rules.lua
    -- What he puts into a match.
    objects = {{id = 264, path = "mods/multiverse-pack/gamma-titan/effects.txt"}, {id = 265, path = "mods/multiverse-pack/gamma-titan/boulder.txt"}},
    -- When the computer uses each special: how far away and how far up or down the stage the enemy is (pixels);
    -- grounded: only against someone on the ground; around: also behind him. See lib/tactics.lua.
    plans = {
        {keys = "Fa", mp = 60, near = 30, far = 230, depth = 30, grounded = true},
        {keys = "Fj", mp = 60, near = 60, far = 380, depth = 18, grounded = true},
        {keys = "Da", mp = 75, near = 150, far = 320, depth = 14, grounded = true},
        {keys = "Uj", mp = 70, near = 140, far = 290, depth = 30, grounded = true},
        {keys = "Ua", mp = 90, near = 0, far = 100, depth = 26, weight = 2, around = true, grounded = true},
    },
}
