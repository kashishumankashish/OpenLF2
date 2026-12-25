-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Assist: something that comes for one attack and goes again: a creature that runs through, a barrel that rolls, vines
-- that shoot up.
--   keys, mp, name
--   sprite = {file, w, h, rows}      cells below each other, in turn; the bottom middle stands on the ground
--   wait = 2         frames each cell stays, less one
--   beats = {0, 1, 2, 1}       the cells in the order they are shown, if not simply one after the other
--   once = true      shows its cells one time and is gone; otherwise it stays `seconds` = 1.5
--   speed = 0        pixels a frame, forward
--   ahead = 40, fly = 0        where it starts: pixels in front, pixels above the ground
--   grind            as in lib/rush.lua: how much of the speed is left while it hits someone
--   near             how close that someone is; if left out, half the picture
--   box = {x, up, width, height}     the area that hurts, from its feet; if left out, most of the picture
--   hot = {from, to} only these cells hurt, 0 is the first; with beats: only these beats
--   damage = 20, push = 6, lift = 0, fall = 20, guard = 16, depth = 20, effect
--   every = 60       frames between two hits on the same enemy
--   toss = {...}     comes out of a thrown thing, see lib/toss.lua
--   limit = 2        how many at a time
--   cell = "guard", release = "cast"     the fighter's sprites
--   cells = {up to four of them} in place of cell and release: two before it comes (the second may be false), one as it
--                    does, one after that; ready: how many frames the first stays, less one
local data = require("multiverse-pack/lib/data")
local smoke = require("multiverse-pack/lib/smoke")
local toss = require("multiverse-pack/lib/toss")
local world = require("multiverse-pack/lib/world")
local assist = {}

function assist.object(kit, name, move)
    local sprite = move.sprite
    local center, life = {math.floor(sprite.w / 2), sprite.h - 2}, math.floor((move.seconds or 1.5) * 30)
    local box = move.box or {-sprite.w * 0.42, sprite.h * 0.92, sprite.w * 0.84, sprite.h * 0.9}
    local beats = move.beats
    if not beats then
        beats = {}
        for cell = 0, sprite.rows - 1 do beats[cell + 1] = cell end
    end
    local speed, hot = move.speed or 0, move.hot or {0, #beats - 1}
    local function run(match, value, memory)
        local width = match.stage.width or 794
        if not move.once and memory.age >= life or value.x < -60 or value.x > width + 60 then
            if not move.once and memory.age >= life then smoke.at(match, value) end
            return world.remove(value)
        end
        local fast = speed
        if move.grind then
            local enemy = world.nearest_enemy(match, value, move.near or sprite.w * 0.5)
            if enemy and math.abs(enemy.z - value.z) < (move.depth or 20) then fast = fast * move.grind end
        end
        value.vx, value.vy = world.direction(value) * fast + 0.0, 0.0
    end
    local list = {}
    for beat, cell in ipairs(beats) do
        local frame = {picture = cell, state = 3005, wait = move.wait or 2, center = center}
        if beat - 1 >= hot[1] and beat - 1 <= hot[2] then
            frame.hits_with = {{box = {box[1], -box[2], box[3], box[4]}, damage = move.damage or 20, push = move.push or 6,
                lift = move.lift or 0, fall = move.fall or 20, guard = move.guard or 16, depth = move.depth or 20,
                rest = move.every or 60, effect = move.effect}}
        end
        list[#list + 1] = frame
    end
    list[1].event = function(match, value, memory)
        if not memory.called then world.sound(match, value, move.sound) end
        memory.called = true
    end
    return kit:object(name, data.object(move.name, sprite, (data.sequence(1, list, move.once and 1000 or 1)), {run},
        move.hit_sound))
end

function assist.build(kit, move)
    local object = assist.object(kit, "assist", move)
    local function appear(match, value, x)
        local caster = world.memory(value).caster or value
        local helper = world.spawn(match, value, object.id, {x = x, y = -value.y - (move.fly or 0), z = 2, frame = 1})
        if helper and not move.quiet then smoke.at(match, helper, "fx-puff") end
        kit.keep(match, world.memory(caster), move.id, helper, move.limit or 2, world.remove)
    end
    local thrown = move.toss and toss.object(kit, "toss", move.toss, function(match, value) appear(match, value, 0) end)
    local cells, windup = move.cells or {move.cell or "guard", nil, move.release or "cast"}, move.windup or 2
    local list = {{cell = cells[1], wait = windup, mp = move.mp}}
    if cells[2] then -- the same time, in two pictures; a frame stays for its wait and one more
        list[1].wait = move.ready or math.floor(windup * 2 / 3)
        list[2] = {cell = cells[2], wait = windup - list[1].wait - 1}
    end
    local release = #list
    for index, frame in ipairs({
        {cell = cells[3], wait = 4, event = function(match, value)
            if thrown then toss.throw(match, value, thrown, move.toss)
            else appear(match, value, move.ahead or 40) end
        end},
        {cell = cells[4] or cells[3], wait = move.recover or 4},
    }) do list[release + index] = frame end
    return kit:frames(list)
end

return assist
