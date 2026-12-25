-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Saitama, here a capybara in a dressing gown who was about to have a bath. Nothing impresses him, and he is as strong as
-- he is sleepy, but he holds back: his health, speed, stagger and falls are those of any fighter. Everything he does from
-- afar is moved air, moved ground or himself. Only the three big moves (`cutin`) wake him up.
local eyes = {file = "off-duty-hero-cutin", w = 219, h = 79, rows = 3}
return {
    name = "Saitama",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/off-duty-hero.json
    cells = {
        ["flurry"] = 40, ["flurry2"] = 41, ["flick-ready"] = 42, ["flick"] = 43, ["flip-ready"] = 44, ["flip"] = 45, ["hop"] = 46,
        ["big-ready"] = 47, ["big-punch"] = 48, ["yawn"] = 49, ["panic"] = 50, ["sprint"] = 51, ["sprint2"] = 52,
    },
    speed = {walk = 5, run = 10, jump = 16.3, dash = 10, dash_far = 16},
    lunge = {times = 1.5, push = 22, fall = 30},
    voice = {hit = "fx-slap", block = "fx-thud"},
    exit = {sit = "lying", panic = "panic", run = {"sprint", "sprint2"}, speed = 16, sound = "fx-gasp"},
    moves = {
        {keys = "Fa", kind = "barrage", name = "Hundred Yawns", mp = 40, drain = 12, rounds = 3, more = 3, damage = 6, every = 5,
            reach = 72, cells = {"flurry", "flurry2"}, cell = "flick-ready", after = "flick-ready", recover = 9,
            finish = {damage = 22, push = 9, lift = -6, fall = 70}, trail_x = 52, trail_y = -36,
            trail = {file = "fx-knuckles", w = 119, h = 69, rows = 3}},
        {keys = "Ua", kind = "burst", name = "Draught", mp = 30, shots = 1, windup = 3, recover = 5, cell = "flick-ready",
            cells = {"flick"}, release = "flick", muzzle = {38, 42}, sound = "fx-flick",
            shot = {damage = 32, speed = 20, push = 9, fall = 40, guard = 20, hit_sound = "fx-slap",
                sprite = {file = "fx-gust", w = 59, h = 59, rows = 3}}},
        {keys = "Da", kind = "upheave", name = "Wide Awake: Floor Flip", mp = 150, windup = 14, recover = 16, count = 3, ahead = 56, step = 62,
            between = 3, cell = "flip-ready", release = "flip", sound = "fx-rumble", cutin = eyes,
            debris = {damage = 55, push = 3, lift = -16, fall = 70, guard = 50, depth = 40, width = 74, height = 90, sound = "fx-rumble",
                sprite = {file = "fx-upheaval", w = 99, h = 119, rows = 4}}},
        {keys = "Fj", kind = "hops", name = "Wide Awake: Side Hops", mp = 100, way = "ahead", legs = 4, beats = 4, speed = 17, sway = 7,
            windup = 6, recover = 13, cell = "hop", cutin = eyes, image = {damage = 14, push = 5, fall = 25, life = 16}},
        {keys = "Dj", kind = "hops", name = "Wide Awake: Side Hops", mp = 100, way = "across", legs = 4, beats = 4, speed = 15, sway = 7,
            windup = 6, recover = 13, cell = "hop", cutin = eyes, image = {damage = 14, push = 5, fall = 25, life = 16}},
        {keys = "ja", kind = "finisher", name = "Wide Awake: Alarm Clock", mp = 500, windup = 34, recover = 38, damage = 240, push = 24, lift = -10,
            cell = "big-ready", release = "big-punch", after = "yawn", sound = "fx-sonic", yawn = "fx-yawn", cutin = eyes, pause = 7,
            wave = {damage = 45, push = 27, lift = -8, depth = 75, speed = 22, seconds = 0.5,
                sprite = {file = "fx-airwall", w = 119, h = 149, rows = 3}},
            dust = {count = 3, sprite = {file = "fx-dustcloud", w = 119, h = 79, rows = 4}}},
    },
}
