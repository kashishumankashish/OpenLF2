-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Teleport: goes up in smoke and steps out behind the nearest enemy, facing his back.
--   keys, mp, name
--   range = 700      how far away the enemy may be; with nobody there it is a step forward of `hop` pixels
--   gap = 46         pixels between the two
--   hidden = 8       frames he cannot be seen or hit
--   strike = {damage =, push =, lift =, fall =, reach = 44}     optional hit right after it
--   cell = "crouch", arrive = "dash", strike_cell = "punch"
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
    local frames = {
        {cell = move.cell or "crouch", wait = 2, mp = move.mp},
        {invisible = true, wait = (move.hidden or 8) - 1, event = function(match, value)
            smoke.at(match, value, move.sound or "fx-puff")
        end},
        {cell = move.arrive or "dash", wait = 2, event = function(match, value)
            teleport.to_nearest_enemy(match, value, move.range or 700, move.gap or 46, move.hop or 160)
            smoke.at(match, value, move.sound or "fx-puff")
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
