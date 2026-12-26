-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Peal: an uppercut, echoes of himself that keep the enemy in the air, one after the other, and a kick down from above.
--   keys, mp, name
--   cells = {ready, uppercut, up, heel}      his own sprites; "up" also while he follows into the air
--   rise = {damage =, push =, lift =}        the uppercut; reach = 52
--   echoes = {count = 2, between = 5, cells = {...}, damage =, lift =}        see lib/echo.lua
--   heel = {damage =, push =, lift = 9}      lift is downwards here
--   recover = 10
local echo = require("multiverse-pack/lib/echo")
local world = require("multiverse-pack/lib/world")
local peal = {}

function peal.build(kit, move)
    local cells, rise, heel, many = move.cells, move.rise, move.heel, move.echoes
    local reach = (move.reach or 52) * kit.scale
    local settings = {}
    for key, value in pairs(many) do settings[key] = value end
    settings.fall, settings.ends = 70, "puff"
    local figure = echo.object(kit, "echo", settings)
    local first
    local function call(number)
        return function(match, value)
            local enemy = world.nearest_enemy(match, value, 150)
            local side = number % 2 == 1 and 1 or -1 -- the first from beyond him, the second from this side
            local x, y, z = reach + side * 26, -34, 2
            if enemy then
                x = (enemy.x - value.x) * world.direction(value) + side * 26
                y, z = math.min(-6, enemy.y + 14) - value.y, enemy.z - value.z + 1
            end
            world.spawn(match, value, figure.id, {x = x, y = y, z = z, frame = 1, facing = side == 1 and 1 - value.facing or value.facing})
            world.sound(match, value, many.sound or "fx-puff")
        end
    end
    local list = {
        {cell = cells[1], wait = move.windup or 3, mp = move.mp},
        {cell = cells[2], wait = 3, event = function(match, value) world.sound(match, value, move.sound or "fx-throw") end,
            hits_with = {{box = {-6, -74 * kit.scale, reach + 6, 72 * kit.scale}, damage = rise.damage, push = rise.push or 1, lift = rise.lift,
                fall = 70, guard = 40, rest = 40}}},
    }
    for number = 1, many.count or 2 do
        list[#list + 1] = {cell = cells[2], wait = (many.between or 5) - 1, event = call(number)}
    end
    local function follow(match, value)
        value.vy, value.vx = -12.0, world.direction(value) * 4.0
        local enemy = world.nearest_enemy(match, value, 130)
        if enemy then value.vx = math.max(-9, math.min(9, (enemy.x - value.x - world.direction(value) * 26) / 6)) + 0.0 end
    end
    list[#list + 1] = {cell = cells[3], wait = 4, event = follow}
    local kick = #list + 1
    list[kick] = {cell = cells[4], wait = 60, event = function(match, value)
        world.forget_hits(match, world.index(match, value))
        value.vy = 5.0
        world.sound(match, value, move.sound or "fx-throw")
    end, hits_with = {{box = {-16, -80 * kit.scale, reach + 26, 88 * kit.scale}, damage = heel.damage, push = heel.push or 6,
        lift = heel.lift or 9, fall = 70, guard = 40, rest = 40}}}
    list[#list + 1] = {cell = move.after or "crouch", wait = move.recover or 10, event = function(_, value) value.vx = 0.0 end}
    first = kit:frames(list)
    kit.own[first + kick - 1].land = first + kick
    kit.own[first + kick - 2].land = first + kick
    return first
end

return peal
