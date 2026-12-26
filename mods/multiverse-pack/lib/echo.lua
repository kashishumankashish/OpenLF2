-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Echoes: pictures of the fighter himself, from his own sheet, that step out of him for one blow and are gone. Nothing can
-- hit them. Moves use them (lib/peal.lua, `echo` of lib/rush.lua), and `encore` in a config adds one to his common blows:
--   encore = {every = 3, cells = {"kick"}, x = 30, damage = 10, push = 3, fall = 1, heavy = {damage =, push =, fall =}}
--                    with every third blow of a combo, and with the finishing kick (`heavy`)
--   encore = {every = 1, sprite = {file, w, h, rows}, x = 40, y = -40}      a picture instead, that hurts nobody
local data = require("multiverse-pack/lib/data")
local smoke = require("multiverse-pack/lib/smoke")
local world = require("multiverse-pack/lib/world")
local echo = {}

-- settings: cells = {...}, wait = 2 (frames each stays, less one), hot = {from, to} (which of them hurt, 1 is the first),
-- damage, push, lift, fall, guard, depth, reach = 44, high = 66, vx, vy (how it moves), ends = "puff" (it goes in smoke)
function echo.object(kit, name, settings)
    local list, hot = {}, settings.hot or {1, #settings.cells}
    for number, cell in ipairs(settings.cells) do
        local frame = {picture = kit.layout.cell(cell), state = 3005, wait = settings.wait or 2, center = kit.center}
        if settings.damage and number >= hot[1] and number <= hot[2] then
            local high, reach = (settings.high or 66) * kit.scale, (settings.reach or 44) * kit.scale
            frame.hits_with = {{box = {-8, -high, reach + 8, high}, damage = settings.damage, push = settings.push, lift = settings.lift,
                fall = settings.fall, guard = settings.guard, depth = settings.depth, rest = 40}}
        end
        list[number] = frame
    end
    list[#list + 1] = {picture = -1, state = 3005, wait = 0, center = kit.center, event = settings.ends == "puff" and function(match, value)
        smoke.at(match, value)
    end or nil}
    local function move(_, value)
        value.vx, value.vy = world.direction(value) * (settings.vx or 0) + 0.0, (settings.vy or 0) + 0.0
    end
    return kit:object(name, data.object(kit.name .. " echo", {file = kit.sheet, w = kit.cell, h = kit.cell, columns = kit.layout.columns,
        rows = kit.layout.rows}, (data.sequence(1, list, 1000)), {move}))
end

local starts = {[60] = 1, [65] = 1, [70] = 2} -- the common punches, the finishing kick

function echo.encore(kit, settings)
    kit.move_id = "encore"
    local usual, heavy
    if settings.sprite then
        local sprite, list = settings.sprite, {}
        for cell = 0, sprite.rows - 1 do
            list[cell + 1] = {picture = cell, state = 3005, wait = 1, center = {math.floor(sprite.w / 2), math.floor(sprite.h / 2)}}
        end
        usual = kit:object("trail", data.object(kit.name .. " trail", sprite, (data.sequence(1, list, 1000))))
        heavy = usual
    else
        local function blow(own)
            local all = {cells = settings.cells, wait = settings.wait, ends = "puff"}
            for _, field in ipairs({"damage", "push", "lift", "fall"}) do all[field] = own[field] end
            return all
        end
        usual = echo.object(kit, "usual", blow(settings))
        heavy = echo.object(kit, "heavy", blow(settings.heavy or settings))
    end
    return function(match, value, memory)
        local kind = starts[value.frame]
        if not kind then
            if value.frame < 60 or value.frame > 79 then memory.blow = nil end
            return
        end
        if memory.blow == value.frame then return end
        memory.blow = value.frame
        if memory.age - (memory.blow_at or -100) > 45 then memory.blows = 0 end
        memory.blow_at, memory.blows = memory.age, (memory.blows or 0) + 1
        if kind == 1 and memory.blows < (settings.every or 3) then return end
        memory.blows = 0
        world.spawn(match, value, (kind == 2 and heavy or usual).id, {x = (settings.x or 30) * kit.scale, y = settings.y or 0, z = 2, frame = 1})
        world.sound(match, value, settings.sound)
    end
end

return echo
