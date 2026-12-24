-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Teleport: goes up in smoke and steps out behind the nearest enemy, facing his back.
--   keys, mp, name
--   range = 700      how far away the enemy may be; with nobody there it is a step forward of `hop` pixels
--   gap = 46         pixels between the two
--   hidden = 8       frames he cannot be seen or hit
--   gate = {file, w, h, rows}        a picture instead of the smoke, played once
--   strike = {damage =, push =, lift =, fall =, reach = 44}     optional hit right after it
--   cell = "crouch", arrive = "dash", strike_cell = "punch"
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local smoke = require("multiverse-pack/lib/smoke")
local teleport = {}

function teleport.to_nearest_enemy(match, value, range, gap, hop)
    local enemy = world.nearest_enemy(match, value, range)
    if enemy then
        world.place(match, value, enemy.x - world.direction(enemy) * gap, enemy.z + 1)
        value.facing = enemy.x >= value.x and 0 or 1
    else
        world.place(match, value, value.x + world.direction(value) * hop, value.z)
    end
    return enemy
end

function teleport.build(kit, move)
    local gate
    if move.gate then
        local sprite, list = move.gate, {}
        for cell = 0, sprite.rows - 1 do
            list[cell + 1] = {picture = cell, state = 3005, wait = 3, center = {math.floor(sprite.w / 2), sprite.h - 3}}
        end
        gate = kit:object("gate", data.object(move.name .. " gate", sprite, (data.sequence(1, list, 1000))))
    end
    local function puff(match, value)
        if not gate then return smoke.at(match, value, move.sound or "fx-puff") end
        world.spawn(match, value, gate.id, {z = 2, frame = 1})
        world.sound(match, value, move.sound or "fx-puff")
    end
    local frames = {
        {cell = move.cell or "crouch", wait = 2, mp = move.mp},
        {invisible = true, wait = (move.hidden or 8) - 1, event = puff},
        {cell = move.arrive or "dash", wait = 2, event = function(match, value)
            teleport.to_nearest_enemy(match, value, move.range or 700, move.gap or 46, move.hop or 160)
            puff(match, value)
        end},
    }
    local strike = move.strike
    if strike then
        frames[#frames + 1] = {cell = move.strike_cell or "punch", wait = 3, hits_with = {{
            box = {0, -54 * kit.scale, strike.reach or 44, 44 * kit.scale}, damage = strike.damage or 30,
            push = strike.push or 8, lift = strike.lift or -6, fall = strike.fall or 70, guard = strike.guard or 30,
            depth = strike.depth}}}
        frames[#frames + 1] = {cell = move.strike_cell or "punch", wait = 5}
    end
    return kit:frames(frames)
end

return teleport
