-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Buff: an aura for a while. His attacks are faster and the aura hurts whoever touches him.
--   keys, mp, name
--   seconds = 8, haste = 1.5         how many times as fast he attacks, see lib/haste.lua
--   damage = 7, every = 18, push = 3, fall = 10, depth = 16      what the aura does, frames between two hits
--   sprite = {file, w, h, rows}      cells below each other, in turn
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local buff = {}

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
        if state and (memory.age >= state.ends or value.hp <= 0) then memory.buff = nil end
    end)
    return kit:frames({
        {cell = "crouch", wait = 3, mp = move.mp},
        {cell = move.cell or "power", wait = 9, event = function(match, value, memory)
            local aura = world.spawn(match, value, object.id, {frame = 1})
            memory.buff = {ends = memory.age + life, haste = move.haste or 1.5, aura = aura}
            world.sound(match, value, move.sound or "fx-roar")
        end},
    })
end

return buff
