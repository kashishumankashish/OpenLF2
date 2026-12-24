-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Hazard: a cloud that stays on the ground for a while and hurts whoever stands in it, again and again.
--   keys, mp, name
--   seconds = 4      how long it stays
--   every = 20       frames between two hits (30 a second)
--   damage = 8       for each of them; each one also stops the victim for a moment
--   ahead = 70       where it appears, pixels in front
--   depth = 30       how far it reaches up and down the stage
--   toss = {...}     comes out of a thrown thing, see lib/toss.lua; `ahead` is then its distance
--   limit = 1        how many at a time; a new one clears the oldest
--   sprite = {file, w, h, rows}      three cells below each other, drifting, and one fading
local data = require("multiverse-pack/lib/data")
local toss = require("multiverse-pack/lib/toss")
local world = require("multiverse-pack/lib/world")
local hazard = {}

function hazard.build(kit, move)
    local sprite = move.sprite or {file = "fx-gas", w = 159, h = 79, rows = 4}
    local life = math.floor((move.seconds or 4) * 30)
    local center = {math.floor(sprite.w / 2), sprite.h - 5}
    local function drift(_, value, memory)
        if memory.age >= life and value.frame < 5 then world.show(value, 5) end
    end
    local list = {}
    for cell = 0, 2 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 5, center = center, hits_with = {{
            box = {-sprite.w * 0.42, -sprite.h * 0.75, sprite.w * 0.84, sprite.h * 0.78},
            damage = move.damage or 8, fall = 1, guard = 0, depth = move.depth or 30, rest = move.every or 20}}}
    end
    local frames = data.sequence(1, list, 1)
    frames[5] = data.frame({picture = 3, state = 3005, wait = 6, next = 1000, center = center})
    local object = kit:object("hazard", data.object(move.name, sprite, frames, {drift}, move.hit_sound or "fx-puff"))

    local function appear(match, value, x)
        local memory = world.memory(world.memory(value).caster or value)
        local cloud = world.spawn(match, value, object.id, {x = x, y = -value.y, z = 2, frame = 1})
        kit.keep(match, memory, move.id, cloud, move.limit or 1, function(old) world.show(old, 5) end)
        world.sound(match, value, move.sound or "fx-puff")
    end
    local thrown
    if move.toss then
        local settings = data.copy(move.toss)
        settings.distance = settings.distance or move.ahead or 70
        move.toss = settings
        thrown = toss.object(kit, "toss", settings, function(match, value) appear(match, value, 0) end)
    end
    local function place(match, value)
        if thrown then toss.throw(match, value, thrown, move.toss) else appear(match, value, move.ahead or 70) end
    end
    return kit:frames({
        {cell = move.cell or "crouch", wait = 3, mp = move.mp},
        {cell = move.release or "cast", wait = 4, event = place},
        {cell = move.release or "cast", wait = 3},
    })
end

return hazard
