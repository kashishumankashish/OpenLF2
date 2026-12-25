-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Light Yagami, in a tan jacket and a red tie. Frail, but what he writes into his black notebook tends to happen.
local ink = {file = "fx-ink", w = 219, h = 79, rows = 4}
return {
    name = "Light Yagami",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/notebook-strategist.json
    idle = {1, 1, 3, 3}, -- in 0 his far arm hangs down and in 2 he bares his teeth, which would twitch; 0 is his menu picture
    cells = {
        ["slash-command"] = 40, ["slash-sweep"] = 41, ["sidestep"] = 42, ["sidestep-halt"] = 43, ["apple-held"] = 44,
        ["apple-tossed"] = 45, ["aura-crouch"] = 46, ["aura-open"] = 47, ["pen-raised"] = 48, ["writing"] = 49,
        ["writing-fast"] = 50, ["last-stroke"] = 51, ["judged"] = 52,
    },
    hp = 400,
    power = 0.7,
    guard = 22,
    speed = {walk = 5.6, run = 11.5, jump = 16.8, dash = 10.5, dash_far = 18},
    moves = {
        {keys = "Fa", kind = "swing", name = "Shadow Slash", mp = 40, sprite = {file = "fx-spirit", w = 259, h = 139, rows = 4},
            x = 20, y = -68, behind = true, windup = 1, recover = 5, cell = "slash-command", after = "slash-sweep", steps = {
                {cell = "slash-command", wait = 3, show = 0, sound = "fx-roar"}, {cell = "slash-command", wait = 2, show = 1},
                {cell = "slash-sweep", wait = 3, show = 2, sound = "fx-slash", hit = {box = {10, 96, 134, 96}, damage = 48, push = 9,
                    lift = -5, fall = 70, depth = 26, effect = 1}},
                {cell = "slash-sweep", wait = 3, show = 3}}},
        {keys = "Fj", kind = "rush", name = "Tactical Sidestep", mp = 15, speed = 19, beats = 5, windup = 0, recover = 1,
            dodge = true, cell = "sidestep", cells = {"sidestep"}, after = "sidestep-halt",
            trail = {file = "fx-blur", w = 99, h = 69, rows = 2}, trail_y = -32},
        {keys = "Da", kind = "burst", name = "Apple Toss", mp = 20, shots = 1, height = 40, sound = "fx-throw",
            cell = "apple-held", cells = {"apple-tossed"}, release = "apple-tossed",
            shot = {damage = 15, speed = 13, rise = 3, weight = 0.4, push = 1, fall = 45, gain = 45,
                sprite = {file = "fx-apple", w = 21, h = 21, rows = 3}}},
        {keys = "Ua", kind = "blast", name = "Repel Aura", mp = 40, windup = 2, recover = 7, damage = 28, push = 17, lift = -6,
            depth = 34, sound = "fx-boom", cell = "aura-crouch", release = "aura-open", sprite = ink},
        {keys = "ja", kind = "channel", name = "Channeled Judgment", mp = 200, seconds = 2.5, range = 800, damage = 180, finish_below = 0.35,
            cells = {"pen-raised", "pen-raised", "writing", "writing", "writing-fast", "writing-fast", "writing", "writing",
                "writing-fast", "writing-fast", "writing", "writing-fast", "writing", "writing-fast", "last-stroke"},
            release = "judged",
            sprite = {file = "fx-quill", w = 39, h = 49, rows = 4}, aura = {file = "fx-pages", w = 99, h = 89, rows = 4},
            blow = {push = 4, lift = -8, sound = "fx-thunder", sprite = {file = "fx-blot", w = 99, h = 99, rows = 4}}},
    },
}
