-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Batman, in a dark cape and cowl. Walks the roofs with a grapple gun and hits like a slammed door.
return {
    name = "Batman",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/shadow-vigilante.json
    cells = {
        ["boomerang-ready"] = 40, ["boomerang-thrown"] = 41, ["grapple-aim"] = 42, ["grapple-pull"] = 43, ["grapple-kick"] = 44,
        ["vanish"] = 45, ["reappear"] = 46, ["uppercut-ready"] = 47, ["uppercut"] = 48, ["uppercut-top"] = 49,
        ["swoop-spread"] = 50, ["swoop-dive"] = 51, ["swoop-landed"] = 52,
    },
    guard = 55,
    power = 1.1,
    haste = 1.2,
    speed = {walk = 5.6, run = 12, jump = 17.2, jump_far = 10, dash = 11.2, dash_far = 18},
    moves = {
        {keys = "Fa", kind = "boomerang", name = "Curved Boomerang", mp = 35, damage = 30, range = 290, speed = 17, curve = 14,
            depth = 24, cell = "boomerang-ready", release = "boomerang-thrown", hand = {36, 46},
            sprite = {file = "fx-moon", w = 39, h = 39, rows = 4}},
        {keys = "Fj", kind = "rush", name = "Grapple Kick", mp = 40, speed = 0, beats = 9, cell = "grapple-aim",
            cells = {"grapple-pull", "grapple-pull", "grapple-pull", "grapple-kick", "grapple-kick", "grapple-kick",
                "grapple-kick", "grapple-kick", "grapple-kick"},
            damage = 14, push = 2, fall = 5, every = 20,
            wire = {range = 330, speed = 30, cell = "grapple-aim", beats = 3, muzzle = {40, 58}, pull = {40, 51},
                limb = {file = "fx-line", w = 319, h = 19, rows = 3}},
            finish = {damage = 45, push = 15, lift = -8, fall = 70}, reach = 46, sound = "fx-throw"},
        {keys = "Da", kind = "teleport", name = "Smoke Vanish", mp = 45, range = 700, hidden = 16, gap = 44,
            cell = "vanish", arrive = "reappear"},
        {keys = "Ua", kind = "leap", name = "Shock Uppercut", mp = 40, up = 14, forward = 3,
            cells = {"uppercut-ready", "uppercut", "uppercut-top", "crouch"},
            sound = "fx-zap", recover = 3, rising = {damage = 48, push = 1, lift = -1, fall = 46, reach = 44, height = 84},
            trail = {file = "fx-volt", w = 79, h = 99, rows = 2}, trail_x = 22},
        {keys = "Uj", kind = "leap", name = "Cape Swoop", mp = 40, up = 19, forward = 5,
            cells = {"crouch", "swoop-spread", "swoop-dive", "swoop-landed"},
            recover = 4, dive = {forward = 13, down = 9, aim = 340, damage = 55, push = 12, lift = -6, reach = 46, depth = 26}},
    },
}
