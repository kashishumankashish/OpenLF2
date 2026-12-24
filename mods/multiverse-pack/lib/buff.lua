-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Buff: an aura for a while. His attacks are faster and the aura hurts whoever touches him.
--   keys, mp, name
--   seconds = 8, haste = 1.5         how many times as fast he attacks, see lib/haste.lua
--   swift = 1        how many times as fast he walks, runs and dashes
--   resist           percent of the damage that gets through in his heavy blows, which hits do not stop meanwhile;
--                    see lib/rush.lua
--   damage = 7, every = 18, push = 3, fall = 10, depth = 16      what the aura does, frames between two hits
--   sprite = {file, w, h, rows}      cells below each other, in turn
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local buff = {}
local faster = {"walking_speed", "walking_speedz", "running_speed", "running_speedz", "dash_distance", "dash_distancez",
    "jump_distance", "jump_distancez"}
-- The common frames of heavy blows: the finishing kick, and the ones out of a run, a jump and a dash.
local first_heavy, last_heavy = 70, 94
local attacking = {[3] = true, [15] = true}

-- His record while it lasts: the same frames and pictures, quicker, and heavy blows with `resist`.
local function excited(record, move)
    local copy, movement, changed = data.copy(record), data.copy(record.movement), {}
    for _, field in ipairs(faster) do
        if movement[field] then movement[field] = movement[field] * (move.swift or 1) end
    end
    if move.resist then
        for index, frame in pairs(record.frames) do
            local heavy = index >= first_heavy and index <= last_heavy or record.data.pack.move_frames[index]
            if heavy and attacking[frame.state] and not frame.resist and #frame.interactions > 0 then
                changed[index] = data.copy(frame)
                changed[index].resist = move.resist
            end
        end
    end
    copy.movement = movement
    function copy.frame(index) return changed[index] or record.frame(index) end
    return copy
end

-- The frame he is in has begun already, so its event must not run again with the other record.
local function change(value, memory, record) value.record, memory.record = record, record end

function buff.build(kit, move)
    local sprite, life = move.sprite, math.floor((move.seconds or 8) * 30)
    local center = {math.floor(sprite.w / 2), sprite.h - 3}
    local function follow(match, value, memory)
        local caster = memory.caster
        local state = world.alive(match, caster) and world.memory(caster).buff
        if not state or state.aura ~= value then return world.remove(value) end
        value.facing = caster.facing
        value.x, value.y, value.z = caster.x, caster.y, caster.z + 1
    end
    local list = {}
    for cell = 0, sprite.rows - 1 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 2, center = center, hits_with = {{
            box = {-sprite.w * 0.42, -sprite.h * 0.85, sprite.w * 0.84, sprite.h * 0.85}, damage = move.damage or 7,
            push = move.push or 3, fall = move.fall or 10, guard = 8, depth = move.depth or 16, rest = move.every or 18}}}
    end
    local object = kit:object("aura", data.object(move.name, sprite, (data.sequence(1, list, 1)), {follow},
        move.hit_sound or "fx-zap"))
    kit:tick(function(_, value, memory)
        local state = memory.buff
        if state and (memory.age >= state.ends or value.hp <= 0) then
            memory.buff = nil
            if state.home and value.record == state.quick then change(value, memory, state.home) end
        end
    end)
    return kit:frames({
        {cell = "crouch", wait = 3, mp = move.mp},
        {cell = move.cell or "power", wait = 9, event = function(match, value, memory)
            local aura = world.spawn(match, value, object.id, {frame = 1})
            local before = memory.buff
            local home = before and before.home or value.record
            memory.buff = {ends = memory.age + life, haste = move.haste or 1.5, aura = aura}
            if move.swift or move.resist then
                memory.buff.home, memory.buff.quick = home, excited(home, move)
                change(value, memory, memory.buff.quick)
            end
            world.sound(match, value, move.sound or "fx-roar")
        end},
    })
end

return buff
