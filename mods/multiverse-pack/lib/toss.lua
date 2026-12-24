-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Toss: a small thing thrown in an arc that makes something happen where it comes down: a capsule that opens, a flask
-- that breaks. Used by other moves, with toss = {settings}.
--   sprite = {file, w, h, rows}      cells below each other, turning
--   distance = 70, frames = 9        how far it goes, and for how long
--   sound = "fx-throw"
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local toss = {}
local hand = 50

-- opened: function(match, value), called with the thing itself, standing where it came down.
function toss.object(kit, name, settings, opened)
    local sprite = settings.sprite
    local steps, center = settings.frames or 9, {math.floor(sprite.w / 2), math.floor(sprite.h / 2)}
    local weight = 1.4
    local up = (weight * steps * (steps + 1) / 2 - hand) / steps
    local function fly(match, value, memory)
        memory.step = (memory.step or 0) + 1
        if memory.step > steps then
            value.y, value.vx, value.vy = 0.0, 0.0, 0.0
            opened(match, value)
            return world.remove(value)
        end
        value.vx = world.direction(value) * (settings.distance or 70) / steps
        value.vy = -up + weight * memory.step
    end
    local spin = {}
    for cell = 0, sprite.rows - 1 do spin[cell + 1] = {picture = cell, state = 3005, wait = 1, center = center} end
    return kit:object(name, data.object(name, sprite, (data.sequence(1, spin, 1)), {fly}))
end

function toss.throw(match, value, object, settings)
    world.sound(match, value, settings.sound or "fx-throw")
    return world.spawn(match, value, object.id, {x = 14, y = -hand, frame = 1})
end

return toss
