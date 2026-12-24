-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Harry Potter, in a black robe with a red and gold tie. Keeps everyone at the length of a wand. The pictures of his spells are
-- drawn by tools/multiverse-pack/wand_effects.py; the moves keep the names they had.
return {
    name = "Harry Potter",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/wand-duelist.json
    cells = {
        ["note-ready"] = 40, ["note-shot"] = 41, ["note-flick"] = 42, ["slide-hop"] = 43, ["slide-ride"] = 44, ["slide-landed"] = 45,
        ["rest-raise"] = 46, ["rest-shot"] = 47, ["wall-crouch"] = 48, ["wall-open"] = 49,
        ["brass-raise"] = 50, ["brass-lean"] = 51, ["brass-lunge"] = 52,
    },
    hp = 460,
    haste = 1.25,
    melee_reach = 1.2,
    speed = {walk = 5.8, run = 12, jump = 18, jump_far = 11, dash = 11.5, dash_far = 18},
    moves = {
        {keys = "Fa", kind = "burst", name = "Sharp Note", mp = 25, shots = 1, windup = 1, recover = 3, sound = "fx-laser",
            cell = "note-ready", cells = {"note-shot"}, release = "note-flick", muzzle = {51, 45},
            shot = {damage = 30, speed = 21, push = 11, fall = 45, guard = 20, disarm = true,
                sprite = {file = "fx-sharpnote", w = 49, h = 39, rows = 3}}},
        {keys = "Fj", kind = "rush", name = "Trombone Slide", mp = 45, speed = 20, beats = 11, fly = 24, resist = 60, damage = 40, push = 12,
            lift = -7, fall = 70, every = 18, reach = 56, back = 20, height = 60, depth = 26, sound = "fx-squeak",
            cell = "slide-hop", cells = {"slide-ride"}, after = "slide-landed",
            trail_y = 6, trail = {file = "fx-trombone", w = 159, h = 59, rows = 3}},
        {keys = "Da", kind = "burst", name = "Long Rest", mp = 45, shots = 1, windup = 3, recover = 4, sound = "fx-portal",
            cell = "rest-raise", cells = {"rest-shot"}, release = "rest-shot", muzzle = {47, 39},
            shot = {damage = 12, speed = 14, push = 0, fall = 1, guard = 12, life = 40,
                sprite = {file = "fx-longrest", w = 49, h = 39, rows = 3},
                stun = {seconds = 1.1, y = 74, sprite = {file = "fx-dizzynotes", w = 69, h = 29, rows = 3}}}},
        {keys = "Ua", kind = "blast", name = "Wall of Sound", mp = 45, windup = 1, recover = 20, safe = true, damage = 16, push = 15, lift = -5,
            depth = 40, hot = 4, wait = 5, clears = true, sound = "fx-beam", cell = "wall-crouch", release = "wall-open",
            sprite = {file = "fx-soundwall", w = 139, h = 119, rows = 4}},
        {keys = "ja", kind = "assist", name = "Brass Stampede", mp = 190, sprite = {file = "fx-brass-elephant", w = 219, h = 149, rows = 4},
            speed = 17, seconds = 3.5, ahead = 20, wait = 2, windup = 6, damage = 90, push = 20, lift = -10, fall = 70, guard = 90,
            depth = 70, limit = 1, cells = {"brass-raise", "brass-lean", "brass-lunge"}, recover = 8, sound = "fx-roar", hit_sound = "fx-boom"},
    },
}
