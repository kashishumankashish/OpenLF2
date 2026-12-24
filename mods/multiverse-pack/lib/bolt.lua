-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Bolts: shots that fly straight and burst on the first one they hit.
--   damage = 14, speed = 13, push = 2, fall = 16, guard = 10
--   sprite = {file, w, h, rows}      cells below each other: two in flight, one bursting
--   rise = 0         how fast it goes up; weight = 0: pulls it down again, it breaks on the ground
--   gain = 0         MP the one who shot it gets when it hits
--   life = 90        frames until it is gone
--   effect           see data.attack
--
-- kind = "burst": several, one after the other.
--   keys, mp, name, shots = 3, between = 2 (frames), spread = 0 (up and down the stage)
--   shot = {the settings above}, height = 34, cells = {"cast", "punch"}
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local bolt = {}

function bolt.object(kit, name, shot)
    local sprite = shot.sprite or {file = "fx-bullet", w = 29, h = 19, rows = 3}
    local center = {math.floor(sprite.w / 2), math.floor(sprite.h / 2)}
    local flying = {}
    for cell = 0, 1 do
        flying[cell] = data.frame({picture = cell, state = 3000, wait = 1, next = 1, center = center,
            hits = {a = 12, d = 20}, body = {-sprite.w * 0.3, -sprite.h * 0.4, sprite.w * 0.6, sprite.h * 0.8},
            hits_with = {{box = {-sprite.w * 0.4, -sprite.h * 0.45, sprite.w * 0.9, sprite.h * 0.9},
                damage = shot.damage or 14, push = shot.push or 2, fall = shot.fall or 16, guard = shot.guard or 10,
                rest = 12, effect = shot.effect}}})
    end
    local function fly(match, value, memory)
        if value.frame >= 10 then return end
        value.vy = value.vy + (shot.weight or 0)
        if memory.age > (shot.life or 90) then return world.remove(value) end
        if value.y + value.vy >= 0 and (shot.weight or 0) > 0 then
            value.y, value.vx, value.vy = -4.0, 0.0, 0.0
            world.show(value, 20)
        end
    end
    local function reward(match, _, memory)
        if world.alive(match, memory.caster) then
            memory.caster.mp = math.max(memory.caster.mp, math.min(500, memory.caster.mp + shot.gain))
        end
    end
    for _, struck in ipairs({{10, 3001}, {20, 3002}, {30, 3003}, {40, 3004}}) do
        flying[struck[1]] = data.frame({picture = 2, state = struck[2], wait = 4, next = 1000, center = center,
            event = struck[1] == 10 and shot.gain and reward or nil})
    end
    return kit:object("shot", data.object(name, sprite, flying, {fly}, shot.hit_sound))
end

function bolt.build(kit, move)
    local shot = move.shot or {}
    local object = bolt.object(kit, move.name, shot)
    local cells, spread = move.cells or {"cast", "punch"}, move.spread or 0
    local frames = {{cell = cells[1], wait = move.windup or 2, mp = move.mp}}
    for number = 1, move.shots or 3 do
        frames[#frames + 1] = {cell = cells[(number - 1) % #cells + 1], wait = move.between or 2,
            event = function(match, value)
                world.spawn(match, value, object.id, {x = 26 * kit.scale, y = -(move.height or 34) * kit.scale
                    + (number % 2) * 5, vx = shot.speed or 13, vy = -(shot.rise or 0), vz = (number % 3 - 1) * spread})
                world.sound(match, value, move.sound or "fx-shot")
            end}
    end
    frames[#frames + 1] = {cell = cells[1], wait = move.recover or 3}
    return kit:frames(frames)
end

return bolt
