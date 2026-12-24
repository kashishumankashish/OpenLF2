-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Boomerang: flies out through everyone, turns, and comes back to whoever threw it, hitting once each way.
--   keys, mp, damage, name
--   range = 260      how far it goes (pixels)
--   speed = 15       pixels a frame
--   curve = 0        flies a bow this many pixels wide, one side out, the other back
--   push, fall, guard, depth     see data.attack
--   cell = "cast", release = "punch"     the fighter's sprites
--   hand = {24, 42}  pixels in front of him and above the ground where it leaves his hand; it turns at the same place
--   sprite = {file, w, h, rows}          four cells below each other, turning
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local boomerang = {}

function boomerang.build(kit, move)
    local sprite = move.sprite or {file = "fx-moon", w = 39, h = 39, rows = 4}
    local speed, range = move.speed or 15, move.range or 260
    local center = {math.floor(sprite.w / 2), math.floor(sprite.h / 2)}
    local ahead, hand = 24 * kit.scale, 34 * kit.lift
    if move.hand then ahead, hand = move.hand[1] * kit.scale, move.hand[2] * kit.scale end

    local function fly(match, value, memory)
        local caster = memory.caster
        memory.gone = (memory.gone or ahead - 24 * kit.scale) + speed
        if memory.phase == nil then
            memory.phase, memory.away = "out", world.direction(value)
        end
        if memory.phase == "out" then
            local width = match.stage.width or 794
            value.vx = memory.away * speed * math.max(0.35, 1 - (memory.gone / range) ^ 4)
            value.vz = (move.curve or 0) * math.pi / range * speed * math.cos(math.pi * math.min(1, memory.gone / range))
            if memory.gone >= range or value.x < 10 or value.x > width - 10 then
                memory.phase = "back"
                world.forget_hits(match, world.index(match, value))
                world.sound(match, value, move.sound or "fx-throw")
            end
            return
        end
        if not world.alive(match, caster) or memory.age > 240 then return world.remove(value) end
        local dx, dy, dz = caster.x - value.x, caster.y - hand - value.y, caster.z + 1 - value.z
        local steps = math.max(1, (math.abs(dx) + math.abs(dz) * 0.5) / speed)
        if math.abs(dx) < speed + 8 and math.abs(dz) < 12 then
            world.memory(caster)[move.id] = nil
            return world.remove(value)
        end
        value.vx, value.vy, value.vz = dx / steps, dy / steps, dz / steps
        -- The bow on the way back: strongest at its far end.
        if move.curve and math.abs(dx) > range * 0.4 then value.vz = value.vz - move.curve * 0.12 end
        value.facing = value.vx >= 0 and 0 or 1
    end

    local spin = {}
    for cell = 0, 3 do
        spin[cell + 1] = {picture = cell, state = 3002, wait = 1, center = center, hits_with = {{
            box = {-sprite.w * 0.45, -sprite.h * 0.4, sprite.w * 0.9, sprite.h * 0.8},
            damage = move.damage or 25, push = move.push or 4, fall = move.fall or 25, guard = move.guard or 16,
            depth = move.depth or 14, rest = 60, effect = 1}}}
    end
    local object = kit:object("boomerang", data.object(move.name, sprite, (data.sequence(0, spin, 0)), {fly}))
    object.frames[3].next = 1 -- 0 would mean: stay in this frame

    local function throw(match, value, memory)
        if world.present(match, memory[move.id]) then -- one at a time
            value.mp = value.mp + (move.mp or 0)
            return
        end
        memory[move.id] = world.spawn(match, value, object.id,
            {x = ahead, y = -hand, vx = speed})
        world.sound(match, value, move.sound or "fx-throw")
    end
    return kit:frames({
        {cell = move.cell or "cast", wait = 2, mp = move.mp},
        {cell = move.release or "punch", wait = 3, event = throw},
        {cell = move.release or "punch", wait = 2},
    })
end

return boomerang
