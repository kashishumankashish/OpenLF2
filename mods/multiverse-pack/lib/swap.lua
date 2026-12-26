-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Swap: gone in a puff of smoke, and a short way off. What was in his place falls to the ground.
--   keys, mp, name
--   way = "ahead"    down the lane, through whoever stands there; "across": to the side of the stage with more room
--   distance = 150, hidden = 5 (frames nothing can hit him), recover = 9 (he stands still afterwards)
--   cells = {before, after}
--   left = {file, w, h, rows}        the thing he leaves: cells in the air (all but the last), on the ground (the last)
--   trail = {file, w, h, rows}       a streak along the way, for lib/echo.lua's `sprite`
--   sound = "fx-puff", land_sound = "fx-clank"
local data = require("multiverse-pack/lib/data")
local smoke = require("multiverse-pack/lib/smoke")
local world = require("multiverse-pack/lib/world")
local swap = {}

local function falling(kit, move)
    local sprite, list = move.left, {}
    local center = {math.floor(sprite.w / 2), sprite.h - 3}
    for cell = 0, sprite.rows - 1 do list[cell + 1] = {picture = cell, state = 3005, wait = 2, center = center} end
    list[#list].wait = 24
    local frames = data.sequence(1, list, 1000)
    frames[sprite.rows - 1].next = 1 -- turns over until it lands
    local function drop(match, value, memory)
        if value.frame >= sprite.rows then value.vy = 0.0 return end
        value.vy = value.vy + 1.4
        if value.y + value.vy >= 0 and value.vy > 0 then
            value.y, value.vy = 0.0, 0.0
            world.show(value, sprite.rows)
            if not memory.down then world.sound(match, value, move.land_sound or "fx-clank") end
            memory.down = true
        end
    end
    return kit:object("left", data.object(move.name .. " left behind", sprite, frames, {drop}))
end

local function streak(kit, move)
    local sprite, list = move.trail, {}
    for cell = 0, sprite.rows - 1 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 2, center = {math.floor(sprite.w / 2), sprite.h - 3}}
    end
    return kit:object("trail", data.object(move.name .. " trail", sprite, (data.sequence(1, list, 1000))))
end

function swap.build(kit, move)
    local thing, trail = move.left and falling(kit, move), move.trail and streak(kit, move)
    local far, cells = move.distance or 150, move.cells or {"crouch", "crouch"}
    return kit:frames({
        {cell = cells[1], wait = 1, mp = move.mp},
        {invisible = true, wait = (move.hidden or 5) - 1, event = function(match, value)
            if thing then world.spawn(match, value, thing.id, {y = -46 - value.y, vy = -2, z = 0, frame = 1}) end
            smoke.at(match, value, move.sound or "fx-puff")
        end},
        {cell = cells[2], wait = move.recover or 9, event = function(match, value)
            local x, z = value.x, value.z
            if move.way == "across" then
                local zone = match.stage.zboundary
                z = z + (value.z - (zone[1] or value.z) > (zone[2] or value.z) - value.z and -far or far)
            else x = x + world.direction(value) * far end
            if trail then
                world.spawn(match, value, trail.id, {x = (x - value.x) * world.direction(value) / 2, z = (z - value.z) / 2, frame = 1})
            end
            world.place(match, value, x, z)
            smoke.at(match, value)
        end},
    })
end

return swap
