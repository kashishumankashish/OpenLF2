-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Blip, a blue blob with one eye that got out of a laboratory. Small, quick, and never where you expect him.
return {
    name = "Blip",
    size = "small",
    haste = 1.4,
    erratic = 0.25,
    hp = 420,
    speed = {walk = 7.2, walk_z = 3.4, run = 15, run_z = 2.4, jump = 17.5, jump_far = 11, dash = 11, dash_far = 19},
    moves = {
        {keys = "Fa", kind = "burst", name = "Plasma Blasters", mp = 25, shots = 4, between = 2, spread = 0.8,
            shot = {damage = 11, speed = 17, push = 2, fall = 12, sprite = {file = "fx-plasma", w = 29, h = 19, rows = 3}}},
        {keys = "Fj", kind = "rush", name = "Spinning Furball", mp = 45, speed = 15, beats = 14, bounce = 6, damage = 24,
            push = 11, lift = -6, fall = 70, every = 16, reach = 30, back = 26, height = 58, resist = 70, cells = {"none"},
            after = "crouch", trail_y = -26, trail = {file = "fx-ball", w = 49, h = 49, rows = 4}},
        {keys = "Da", kind = "flurry", name = "Four-Arm Frenzy", mp = 35, beats = 12, wait = 1, damage = 9, push = 1, every = 5,
            fall = 1, reach = 58, cells = {"punch", "power", "cast", "power"}, effect = 1, sound = "fx-slash",
            finish = {damage = 24, push = 10, lift = -7}, trail_y = -30, trail = {file = "fx-claws", w = 119, h = 59, rows = 3}},
        {keys = "Ua", kind = "leap", name = "Wild Chomp", mp = 30, up = 12, forward = 6, recover = 3, windup = 2,
            cells = {"crouch", "rise", "jump", "crouch"},
            rising = {damage = 45, push = 15, lift = -10, reach = 46, height = 84}},
        {keys = "Uj", kind = "leap", name = "Manic Pounce", mp = 45, up = 21, forward = 9, pull = 1.2, aim = 420, wobble = 0.15,
            cells = {"crouch", "jump", "dash", "crouch"}, falling = {damage = 35, push = 3, lift = -6, reach = 34, back = 24},
            shock = {damage = 25, push = 9, lift = -7, depth = 24, sound = "fx-boom",
                sprite = {file = "fx-splat", w = 119, h = 39, rows = 4}}},
    },
}
