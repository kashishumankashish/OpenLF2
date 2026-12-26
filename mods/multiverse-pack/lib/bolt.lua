-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Bolts: shots that fly straight and burst on the first one they hit.
--   damage = 14, speed = 13, push = 2, fall = 16, guard = 10
--   sprite = {file, w, h, rows}      cells below each other: two in flight, one bursting
--   rise = 0         how fast it goes up; weight = 0: pulls it down again, it breaks on the ground
--   gain = 0         MP the one who shot it gets when it hits
--   life = 90        frames until it is gone
--   home = 0         how sharply it turns towards the nearest enemy in front, 0.4 is a gentle curve; seek = 420: from how far
--   stun = {...}     holds whoever it hits, see lib/grip.lua
--   disarm = true    whoever it hits drops what he holds
--   effect           see data.attack
--
-- kind = "burst": several, one after the other.
--   keys, mp, name, shots = 3, between = 2 (frames), spread = 0 (up and down the stage)
--   shot = {the settings above}, height = 34, cells = {"cast", "punch"}
--   cell, release    before the first shot and after the last one, if not the first of `cells`
--   taps = 1         only this many by themselves; each of the others needs a tap on Attack, and costs nothing more
--   muzzle = {x, y}  pixels in front of him and above the ground where the shots start, in place of `height`
local data = require("multiverse-pack/lib/data")
local grip = require("multiverse-pack/lib/grip")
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
        if (shot.home or 0) > 0 then
            local enemy = world.nearest_enemy(match, value, shot.seek or 420)
            local ahead = enemy and (enemy.x - value.x) * world.direction(value) or 0
            if ahead > 0 then
                local steps = math.max(1, ahead / math.max(1, math.abs(value.vx)))
                local function turn(speed, way) return speed + math.max(-shot.home, math.min(shot.home, way / steps - speed)) end
                value.vz, value.vy = turn(value.vz, enemy.z - value.z), turn(value.vy, enemy.y - 38 - value.y)
            end
        end
        if memory.age > (shot.life or 90) then return world.remove(value) end
        if value.y + value.vy >= 0 and (shot.weight or 0) > 0 then
            value.y, value.vx, value.vy = -4.0, 0.0, 0.0
            world.show(value, 20)
        end
    end
    local hold = shot.stun and grip.object(kit, "stun", shot.stun)
    local function struck_someone(match, value, memory)
        local enemy = (hold or shot.disarm) and world.nearest_enemy(match, value, 70)
        if enemy and shot.disarm then world.disarm(match, enemy) end
        if enemy and hold then grip.on(match, value, hold, enemy) end
        if shot.gain and world.alive(match, memory.caster) then
            memory.caster.mp = math.max(memory.caster.mp, math.min(500, memory.caster.mp + shot.gain))
        end
    end
    for _, struck in ipairs({{10, 3001}, {20, 3002}, {30, 3003}, {40, 3004}}) do
        flying[struck[1]] = data.frame({picture = 2, state = struck[2], wait = 4, next = 1000, center = center,
            event = struck[1] == 10 and struck_someone or nil})
    end
    return kit:object("shot", data.object(name, sprite, flying, {fly}, shot.hit_sound))
end

function bolt.build(kit, move)
    local shot = move.shot or {}
    local object = bolt.object(kit, move.name, shot)
    local cells, spread = move.cells or {"cast", "punch"}, move.spread or 0
    local start = {x = 26 * kit.scale, y = -(move.height or 34) * kit.lift}
    local step = 5 -- every other shot starts this much lower
    if move.muzzle then start, step = {x = move.muzzle[1] * kit.scale, y = -move.muzzle[2] * kit.scale}, 0 end
    local first, stop
    local function listen(_, value, memory) -- the computer always taps
        if not value.human or value.keys.attack and not value.previous_keys.attack then memory.tapped = true end
    end
    local frames = {{cell = move.cell or cells[1], wait = move.windup or 2, mp = move.mp}}
    if move.taps then frames[1].event = function(_, _, memory) memory.tapped = false end end
    for number = 1, move.shots or 3 do
        frames[#frames + 1] = {cell = cells[(number - 1) % #cells + 1], wait = move.between or 2, tick = move.taps and listen or nil,
            event = function(match, value, memory)
                if move.taps and number > move.taps then
                    if not memory.tapped then return world.show(value, stop) end
                    memory.tapped = false
                end
                world.spawn(match, value, object.id, {x = start.x, y = start.y + (number % 2) * step,
                    vx = shot.speed or 13, vy = -(shot.rise or 0), vz = (number % 3 - 1) * spread})
                world.sound(match, value, move.sound or "fx-shot")
            end}
    end
    frames[#frames + 1] = {cell = move.release or cells[1], wait = move.recover or 3}
    first = kit:frames(frames)
    stop = first + #frames - 1
    return first
end

return bolt
