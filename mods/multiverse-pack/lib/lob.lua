-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Lob: a handful of things thrown in an arc that hop along the ground and go off one after the other.
--   keys, mp, name, count = 3
--   near = 4, far = 10       how fast the first and the last one fly forward
--   up = 9, fuse = 26, between = 8     frames until the first goes off, and from one to the next
--   contact = true   goes off when it touches the ground or an enemy, `fuse` at the latest
--   sprite = {file, w, h, rows}        four cells, turning
--   blast = {...}    what each does when it goes off, see lib/blast.lua
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local blast = require("multiverse-pack/lib/blast")
local lob = {}
local weight = 1.3

function lob.build(kit, move)
    local sprite, count = move.sprite, move.count or 3
    local center = {math.floor(sprite.w / 2), sprite.h - 2}
    local boom = blast.object(kit, "boom", move.blast)
    local function fly(match, value, memory)
        value.vy = value.vy + weight
        local struck
        if move.contact then
            local enemy = world.nearest_enemy(match, value, 40)
            struck = value.y + value.vy >= 0 or enemy and math.abs(enemy.x - value.x) < 24
                and math.abs(enemy.z - value.z) < 16 and value.y > enemy.y - 80
        end
        if value.y + value.vy >= 0 and value.vy > 0 then
            value.y, value.vy = 0.0, value.vy > 3 and -value.vy * 0.55 or 0.0
            value.vx = value.vx * 0.72
        end
        if struck or memory.age >= (memory.fuse or 0) then
            blast.at(match, value, boom, {y = -value.y})
            world.remove(value)
        end
    end
    local spin = {}
    for cell = 0, sprite.rows - 1 do spin[cell + 1] = {picture = cell, state = 3005, wait = 2, center = center} end
    local object = kit:object("lob", data.object(move.name, sprite, (data.sequence(1, spin, 1)), {fly}))

    local function throw(match, value)
        local near, far = move.near or 4, move.far or 10
        for number = 1, count do
            local part = count > 1 and (number - 1) / (count - 1) or 0
            local thrown = world.spawn(match, value, object.id, {x = 20 * kit.scale, y = -42 * kit.scale,
                vx = near + (far - near) * part, vy = -(move.up or 9), frame = 1})
            if thrown then world.memory(thrown).fuse = (move.fuse or 26) + (number - 1) * (move.between or 8) end
        end
        world.sound(match, value, move.sound or "fx-throw")
    end
    return kit:frames({
        {cell = move.cell or "guard", wait = 3, mp = move.mp},
        {cell = move.release or "cast", wait = 4, event = throw},
        {cell = move.release or "cast", wait = 4},
    })
end

return lob
