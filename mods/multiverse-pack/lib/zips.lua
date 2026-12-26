-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Zips: crosses the lane again and again at full speed, each time towards the nearest enemy, and hits everyone on the way many
-- times. The last time throws them over.
--   keys, mp, name
--   passes = 5, beats = 5, speed = 32      how often, how many steps of two frames each time, pixels a frame
--   damage = 8, every = 3, fall = 4, depth = 26, reach = 44, height = 60       each hit; every: frames between two on the same enemy
--   finish = {damage = 40, push = 14, lift = -9}
--   resist = 40      percent of the damage that gets through while hits do not stop him; nothing: hits stop him
--   cell = "crouch", windup = 12, cells = {"dash"}, after = "crouch", recover = 6
--   image = {...}    pictures of him that stay behind for a moment, see lib/hops.lua
local hops = require("multiverse-pack/lib/hops")
local world = require("multiverse-pack/lib/world")
local zips = {}

function zips.build(kit, move)
    local cells, passes, beats = move.cells or {"dash"}, move.passes or 5, move.beats or 5
    local reach, high, speed = (move.reach or 44) * kit.scale, (move.height or 60) * kit.scale, move.speed or 32
    local finish = move.finish or {}
    local image = move.image and hops.image(kit, move, move.image, cells[1])
    local list = {{cell = move.cell or "crouch", wait = move.windup or 12, mp = move.mp}}
    for pass = 1, passes do
        for beat = 1, beats do
            local final = pass == passes
            list[#list + 1] = {cell = cells[(beat - 1) % #cells + 1], wait = 1, resist = move.resist, tick = function(match, value, memory)
                value.vx = world.direction(value) * speed + 0.0
                local enemy = world.nearest_enemy(match, value, 700)
                value.vz = enemy and math.max(-6, math.min(6, (enemy.z - value.z) / 2)) + 0.0 or 0.0
                if image and memory.age % 3 == 0 then world.spawn(match, value, image.id, {frame = 1, z = -1}) end
            end,
            hits_with = {{box = {-reach, -high, reach * 2, high}, damage = final and finish.damage or move.damage or 8,
                push = final and (finish.push or 14) or 1, lift = final and (finish.lift or -9) or 0, fall = final and 70 or move.fall or 4,
                guard = move.guard or 8, depth = move.depth or 26, rest = final and 30 or move.every or 3, effect = 1}},
            event = beat == 1 and function(match, value)
                local enemy = pass > 1 and world.nearest_enemy(match, value, 700)
                if enemy then value.facing = enemy.x >= value.x and 0 or 1
                elseif pass > 1 then value.facing = 1 - value.facing end
                if final then world.forget_hits(match, world.index(match, value)) end
                world.sound(match, value, move.sound or "fx-throw")
            end or nil}
        end
    end
    list[#list + 1] = {cell = move.after or "crouch", wait = move.recover or 6, event = function(_, value)
        value.vx, value.vz = value.vx * 0.2, 0.0
    end}
    return kit:frames(list)
end

return zips
