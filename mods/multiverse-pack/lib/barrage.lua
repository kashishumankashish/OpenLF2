-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Barrage: quick punches on the spot that go on for as long as Attack is tapped and there are MP for it. Any hit stops him,
-- and nothing behind him is hurt.
--   keys, mp, name
--   drain = 12       MP for every round after the first ones; more = 4: how many of those there can be
--   rounds = 3       how many he does without tapping, of `beats` = 4 punches each, two frames a punch
--   cells = {"punch", "cast"}, cell = "guard", after = "guard"
--   damage = 8, push = 1, fall = 1, every = 5, reach = 70, height = 56, depth = 0 (the game's usual one)
--   finish = {damage = 20, push = 9, lift = -6, fall = 70}
--   recover = 9
--   trail = {file, w, h, rows}, trail_x = 40, trail_y = -34      a picture that goes with him, its cells in turn
local attach = require("multiverse-pack/lib/attach")
local world = require("multiverse-pack/lib/world")
local barrage = {}

-- The computer taps for as long as somebody stands in front of him.
local function taps(match, value, reach)
    if value.human then return value.keys.attack and not value.previous_keys.attack end
    local enemy = world.nearest_enemy(match, value, reach + 10)
    return enemy ~= nil and (enemy.x - value.x) * world.direction(value) > 0
end

function barrage.build(kit, move)
    local cells, beats = move.cells or {"punch", "cast"}, move.beats or 4
    local reach, high = (move.reach or 70) * kit.scale, (move.height or 56) * kit.scale
    local finish = move.finish or {}
    local shown, held = {}, {x = (move.trail_x or 40) * kit.scale, y = (move.trail_y or -34) * kit.lift}
    local trail = move.trail and attach.object(kit, "trail", move.name .. " trail", move.trail, move.id, shown, held)
    local function blow(settings, rest)
        return {{box = {0, -high - 6, reach, high}, damage = settings.damage, push = settings.push, lift = settings.lift,
            fall = settings.fall, guard = settings.guard or 12, depth = move.depth, rest = rest}}
    end
    local first
    local function listen(match, value, memory)
        if taps(match, value, reach) then memory.tapped = true end
    end
    local list = {{cell = move.cell or "guard", wait = move.windup or 3, mp = move.mp, event = function(_, _, memory)
        memory.round, memory.tapped = 0, false
    end}}
    for beat = 1, beats do
        list[#list + 1] = {cell = cells[(beat - 1) % #cells + 1], wait = 1, tick = listen, voiced = true,
            hits_with = blow({damage = move.damage or 8, push = move.push or 1, fall = move.fall or 1}, move.every or 5)}
    end
    list[2].event = function(match, value, memory)
        if trail and memory.round == 0 then attach.show(match, value, trail, held) end
        memory.round = (memory.round or 0) + 1
        world.sound(match, value, move.sound or "fx-throw")
    end
    list[#list + 1] = {cell = cells[1], wait = 2, voiced = true,
        hits_with = blow({damage = finish.damage or 20, push = finish.push or 9, lift = finish.lift or -6, fall = finish.fall or 70}, 20),
        event = function(match, value, memory)
            local rounds, drain = move.rounds or 3, move.drain or 12
            local extra = memory.round >= rounds
            if not extra or memory.tapped and memory.round < rounds + (move.more or 4) and value.mp >= drain then
                if extra and match.running then value.mp, value.mp_spent = value.mp - drain, value.mp_spent + drain end
                if extra then memory.tapped = false end
                return world.show(value, first + 1)
            end
            world.forget_hits(match, world.index(match, value)) -- the last blow lands even right after another one
        end}
    list[#list + 1] = {cell = move.after or "guard", wait = move.recover or 9}
    first = kit:frames(list)
    for beat = 1, beats do shown[first + beat] = (beat - 1) % (move.trail and move.trail.rows or 1) end
    return first
end

return barrage
