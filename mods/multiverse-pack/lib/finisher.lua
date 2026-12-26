-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Finisher: one very slow, very hard punch that no guard stops. Any hit breaks off the wind-up, and a step up or down the
-- stage is enough to be out of its way. If it lands both stand still for a moment. Then a wave of air goes on behind the one
-- he hit, across most of the stage, and he takes his time to recover.
--   keys, mp, name, cell = "guard", release = "punch", after = "idle"
--   windup = 32, recover = 34
--   damage = 200, push = 22, lift = -9, reach = 78, height = 60, depth = 0 (the game's usual one)
--   top = "rise"     another cell for the last third of the wind-up
--   pause = 6        frames both stand still, if it hits
--   wave = {sprite = {file, w, h, rows}, damage = 45, push = 26, lift = -7, depth = 70, speed = 20, seconds = 0.5, guard = 50}
--                    whoever took the punch does not take the wave as well; clears = true: enemy shots burst on it
--   dust = {sprite = ..., count = 3}     clouds on the ground behind it
--   cutin = {file, w, h, rows}           see lib/cutin.lua
--   sound = "fx-boom", yawn = a sound for the end
local blast = require("multiverse-pack/lib/blast")
local constants = require("base/game/constants")
local cutin = require("multiverse-pack/lib/cutin")
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local finisher = {}

-- Whoever has just been hit by the object in slot `index`.
local function struck(match, index)
    local list = {}
    for slot = 0, constants.item_slots - 1 do
        local other = match.items[slot]
        if other and other.record.kind == constants.record_kinds.character and slot ~= index
            and (other.pair_rest[index] or 0) > 0 then list[#list + 1] = other end
    end
    return list
end

function finisher.wave(kit, wave)
    local sprite = wave.sprite
    local center, list = {math.floor(sprite.w / 2), sprite.h - 3}, {}
    for cell = 0, sprite.rows - 1 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 1, center = center, hits_with = {{
            box = {-sprite.w * 0.4, -sprite.h * 0.9, sprite.w * 0.8, sprite.h * 0.9}, damage = wave.damage or 45, push = wave.push or 26,
            lift = wave.lift or -7, fall = 70, guard = wave.guard or 50, depth = wave.depth or 70, rest = 60}}}
    end
    local function go(match, value, memory)
        if wave.clears then world.clear_shots(match, value, sprite.w * 0.5 + (wave.speed or 20), {height = sprite.h, depth = wave.depth}) end
        value.vx = world.direction(value) * (wave.speed or 20) + 0.0
        if memory.age > (wave.seconds or 0.5) * 30 then world.remove(value) end
    end
    return kit:object("wave", data.object("wave", sprite, (data.sequence(1, list, 1)), {go}, wave.hit_sound))
end

function finisher.build(kit, move)
    local wave = finisher.wave(kit, move.wave)
    local dust
    if move.dust then
        local settings = data.copy(move.dust)
        settings.hot, settings.sound = 0, move.dust.sound or "fx-puff"
        dust = blast.object(kit, "dust", settings)
    end
    local face = cutin.object(kit, move)
    local list = cutin.frames(face, {cell = move.cell or "guard", mp = move.mp}, move.windup or 32)
    local parts = #list
    if move.top and not face then
        local whole = list[1].wait
        list[1].wait = whole - math.floor(whole / 3)
        list[2] = {cell = move.top, wait = whole - list[1].wait - 1}
    end
    local reach, high = (move.reach or 78) * kit.scale, (move.height or 60) * kit.scale
    list[#list + 1] = {cell = move.release or "punch", wait = 1, dvx = move.step,
        hits_with = {{box = {0, -high - 6, reach, high}, damage = move.damage or 200, push = move.push or 22, lift = move.lift or -9,
            fall = 70, guard = 100, depth = move.depth, rest = 40}},
        event = function(match, value)
            world.forget_hits(match, world.index(match, value))
            world.sound(match, value, move.sound or "fx-boom")
        end}
    list[#list + 1] = {cell = move.release or "punch", wait = 1, event = function(match, value)
        local pause = move.pause or 6
        local hit = struck(match, world.index(match, value))
        for _, other in ipairs(hit) do other.hit_lag = -pause end
        if #hit > 0 then value.hit_lag = pause end
    end}
    list[#list + 1] = {cell = move.release or "punch", wait = 9, event = function(match, value)
        local hit = struck(match, world.index(match, value))
        local thing = world.spawn(match, value, wave.id, {x = reach * 0.8, y = -value.y, frame = 1})
        if thing then
            local slot = world.index(match, thing)
            for _, other in ipairs(hit) do other.pair_rest[slot] = 90 end
        end
        for number = 1, dust and move.dust.count or 0 do
            blast.at(match, value, dust, {x = reach * 0.6 + (number - 1) * 90, delay = (number - 1) * 4})
        end
    end}
    list[#list + 1] = {cell = move.after or "idle", wait = move.recover or 34, event = function(match, value)
        world.sound(match, value, move.yawn)
    end}
    local first = kit:frames(list)
    cutin.show_in(face, first, parts)
    return first
end

return finisher
