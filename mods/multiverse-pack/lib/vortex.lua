-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Vortex: a whirl in front of the fighter that drags everyone near into its middle, then goes off.
--   keys, mp, name
--   seconds = 1.2    how long it pulls
--   ahead = 110      where its middle is
--   range = 230      how far it reaches; depth = 70: up and down the stage
--   pull = 6         pixels a frame
--   sprite = {file, w, h, rows}      its cells in turn; behind = true draws it behind him
--   burst = {...}    how it goes off, see lib/blast.lua
--   cell = "cast", release = "power"; cells = {"cast", "guard"}: his own while it pulls, in turn; turn = 5: how long each stays, less one
local blast = require("multiverse-pack/lib/blast")
local constants = require("base/game/constants")
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local vortex = {}

function vortex.build(kit, move)
    local sprite, life, pull = move.sprite, math.floor((move.seconds or 1.2) * 30), move.pull or 6
    local burst = blast.object(kit, "burst", move.burst)
    local function draw_in(match, value, memory)
        local width = match.stage.width or constants.screen.width
        for _, enemy in ipairs(world.nearest_enemies(match, value, (move.range or 230) + (move.depth or 70), 20)) do
            local dx, dz = value.x - enemy.x, value.z - enemy.z
            if math.abs(dx) <= (move.range or 230) and math.abs(dz) <= (move.depth or 70) then
                enemy.x = math.max(10, math.min(width - 10, enemy.x + math.max(-pull, math.min(pull, dx)))) + 0.0
                enemy.z = enemy.z + math.max(-pull / 3, math.min(pull / 3, dz)) + 0.0
            end
        end
        if memory.age >= life then
            blast.at(match, value, burst)
            world.remove(value)
        end
    end
    local list = {}
    for cell = 0, sprite.rows - 1 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 2, center = {math.floor(sprite.w / 2), sprite.h - 3}}
    end
    local object = kit:object("vortex", data.object(move.name, sprite, (data.sequence(1, list, 1)), {draw_in}))
    local cells, turn = move.cells or {"cast", "guard"}, move.turn or 5
    local steps = math.floor(life / (turn + 1))
    local frames = {{cell = move.cell or "cast", wait = 3, mp = move.mp}}
    for step = 1, steps do
        frames[#frames + 1] = {cell = cells[(step - 1) % #cells + 1], wait = turn, event = step == 1 and function(match, value)
            world.spawn(match, value, object.id, {x = move.ahead or 110, z = move.behind and -1 or 2, frame = 1})
            world.sound(match, value, move.sound or "fx-portal")
        end or nil}
    end
    frames[#frames + 1] = {cell = move.release or "power", wait = 8}
    return kit:frames(frames)
end

return vortex
