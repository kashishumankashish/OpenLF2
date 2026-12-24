-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Drop: something heavy falls on the nearest enemy from high above and hits everyone where it lands.
--   keys, mp, name
--   range = 500      how far away the enemy may be; with nobody there it falls `ahead` = 120 pixels in front
--   height = 280     where it starts
--   follow = 10      frames it stays above him before it falls
--   weight = 1.6     how fast it gets faster
--   stay = 16        frames it lies there afterwards
--   sprite = {file, w, h, rows}      cells: falling, lying (or only one)
--   gate = {file, w, h, rows}        a picture where it comes out, its cells in turn
--   shock = {...}    what the landing does, see lib/blast.lua
--   toss = {...}     called by a thrown thing, see lib/toss.lua
--   cell = "crouch", release = "rise"    the fighter's sprites
--   cells = {five of them} in place of cell and release: two before he calls it, one as he does, two after that
local blast = require("multiverse-pack/lib/blast")
local data = require("multiverse-pack/lib/data")
local smoke = require("multiverse-pack/lib/smoke")
local toss = require("multiverse-pack/lib/toss")
local world = require("multiverse-pack/lib/world")
local drop = {}

function drop.build(kit, move)
    local sprite, gate = move.sprite, move.gate
    local shock, height, follow = blast.object(kit, "shock", move.shock), move.height or 280, move.follow or 10
    local center = {math.floor(sprite.w / 2), sprite.h - 2}
    local function above(match, value, memory)
        local target = memory.target
        if world.alive(match, target) then value.x, value.z = target.x, target.z + 1 end
    end
    local function fall(match, value, memory)
        if value.frame >= 3 then return end -- it is down
        if memory.age <= follow then
            value.vy = 0.0
            return above(match, value, memory)
        end
        value.vy = value.vy + (move.weight or 1.6)
        if value.y + value.vy >= 0 then
            value.y, value.vy = 0.0, 0.0
            blast.at(match, value, shock, {y = 0})
            world.show(value, 3)
        end
    end
    local frames = {
        [1] = data.frame({picture = gate and -1 or 0, state = 3005, wait = follow, next = 2, center = center}),
        [2] = data.frame({picture = 0, state = 3005, wait = 90, next = 2, center = center}),
        [3] = data.frame({picture = sprite.rows > 1 and 1 or 0, state = 3005, wait = move.stay or 16, next = 4, center = center}),
        [4] = data.frame({picture = -1, state = 3005, wait = 1, next = 1000, center = center,
            event = function(match, value) smoke.at(match, value, "fx-puff") end}),
    }
    local object = kit:object("drop", data.object(move.name, sprite, frames, {fall}))
    local hole
    if gate then
        local list, middle = {}, {math.floor(gate.w / 2), math.floor(gate.h / 2)}
        for beat = 0, 7 do
            list[beat + 1] = {picture = beat % gate.rows, state = 3005, wait = 2, center = middle}
        end
        hole = kit:object("gate", data.object(move.name .. " gate", gate, (data.sequence(1, list, 1000)), {
            function(match, value, memory) if memory.age <= follow then above(match, value, memory) end end}))
    end
    local function call(match, value)
        local caster = world.memory(value).caster or value
        local enemy = world.nearest_enemy(match, caster, move.range or 500)
        local x, z = move.ahead or 120, 1
        if value ~= caster then x = 0 end
        if enemy then x, z = (enemy.x - value.x) * world.direction(value), enemy.z - value.z + 1 end
        for _, part in ipairs({hole or false, object}) do
            local thing = part and world.spawn(match, value, part.id, {x = x, y = -value.y - height, z = z, frame = 1})
            if thing then world.memory(thing).target = enemy end
        end
        world.sound(match, value, move.sound or "fx-throw")
    end
    local thrown = move.toss and toss.object(kit, "toss", move.toss, call)
    local function release(match, value)
        if thrown then toss.throw(match, value, thrown, move.toss) else call(match, value) end
    end
    local cells = move.cells
    if cells then -- the same time, in five pictures; a frame stays for its wait and one more
        return kit:frames({
            {cell = cells[1], wait = 1, mp = move.mp}, {cell = cells[2], wait = 1},
            {cell = cells[3], wait = 3, event = release}, {cell = cells[4], wait = 2},
            {cell = cells[5], wait = move.recover or 4},
        })
    end
    return kit:frames({
        {cell = move.cell or "crouch", wait = 3, mp = move.mp},
        {cell = move.release or "rise", wait = 6, event = release},
        {cell = move.release or "rise", wait = move.recover or 4},
    })
end

return drop
