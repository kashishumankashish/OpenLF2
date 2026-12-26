-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Overload: the last blow of a form. A long wind-up that any hit stops, while a ball grows in front of him; then it rolls down
-- the lane and goes off at the first enemy it meets. No guard stops it. Whether it hits or not, the form is over: he is himself
-- again, worn out, for as long as `worn` in lib/transform.lua says. The form takes no MP while he does this.
--   keys, name, cells = {winding up, letting go}, windup = 40, recover = 8
--   growing = {file, w, h, rows}, muzzle = {x, y}       the ball while it grows
--   ball = {sprite = {file, w, h, rows}, speed = 12, seconds = 2, depth = 40, reach = 34}
--   burst = {...}    what it goes off as, see lib/blast.lua
--   charge, sound    sounds of the wind-up and of letting go
local attach = require("multiverse-pack/lib/attach")
local blast = require("multiverse-pack/lib/blast")
local data = require("multiverse-pack/lib/data")
local transform = require("multiverse-pack/lib/transform")
local world = require("multiverse-pack/lib/world")
local overload = {}

local function rolling(kit, move)
    local settings = data.copy(move.burst)
    settings.guard = 100
    local burst = blast.object(kit, "burst", settings)
    local ball = move.ball
    local sprite, list = ball.sprite, {}
    for cell = 0, sprite.rows - 1 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 1, center = {math.floor(sprite.w / 2), sprite.h - 3}}
    end
    local function go(match, value, memory)
        value.vx = world.direction(value) * (ball.speed or 12) + 0.0
        local met = memory.age > (ball.seconds or 2) * 30
        for _, enemy in ipairs(world.nearest_enemies(match, value, 400, 8)) do
            local ahead = (enemy.x - value.x) * world.direction(value)
            if ahead > -(ball.reach or 34) and ahead < (ball.reach or 34) + (ball.speed or 12)
                and math.abs(enemy.z - value.z) <= (ball.depth or 40) and enemy.y > -sprite.h then met = true end
        end
        if met then
            blast.at(match, value, burst)
            world.remove(value)
        end
    end
    return kit:object("ball", data.object(move.name, sprite, (data.sequence(1, list, 1)), {go}))
end

function overload.build(kit, move)
    local ball, shown = rolling(kit, move), {}
    local held = {x = move.muzzle[1] * kit.scale, y = -move.muzzle[2] * kit.scale}
    local growing = attach.object(kit, "growing", move.name .. " growing", move.growing, move.id, shown, held)
    local parts, list = move.growing.rows, {}
    for part = 1, parts do
        list[part] = {cell = move.cells[1], wait = math.floor((move.windup or 40) / parts) - 1, saves = true}
    end
    list[1].event = function(match, value)
        attach.show(match, value, growing, held)
        world.sound(match, value, move.charge)
    end
    list[#list + 1] = {cell = move.cells[2], wait = move.recover or 8, saves = true, event = function(match, value)
        world.spawn(match, value, ball.id, {x = 16 * kit.scale, y = -value.y, frame = 1})
        world.sound(match, value, move.sound)
    end}
    list[#list + 1] = {cell = move.cells[2], wait = 1, saves = true, event = function(match, value, memory)
        transform.revert(match, value, memory, true)
    end}
    local first = kit:frames(list)
    for part = 1, parts do shown[first + part - 1] = part - 1 end
    return first
end

return overload
