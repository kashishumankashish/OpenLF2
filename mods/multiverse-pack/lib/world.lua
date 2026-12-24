-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- What the moves need to know about a running match: who is near, making things appear, making them go.
local objects = require("base/game/objects")
local constants = require("base/game/constants")
local sounds = require("base/game/sounds")
local data = require("multiverse-pack/lib/data")
local world = {}
local slots = constants.item_slots
local states = constants.frame_states

local function trunc(value) return value >= 0 and math.floor(value) or math.ceil(value) end

-- Things the pack remembers about one object of a match.
function world.memory(value)
    local memory = value.pack_memory
    if not memory then
        memory = {seen = -1, age = 0}
        value.pack_memory = memory
    end
    return memory
end

function world.index(match, value)
    local memory = world.memory(value)
    if memory.index and match.items[memory.index] == value then return memory.index end
    for index = 0, slots - 1 do
        if match.items[index] == value then
            memory.index = index
            return index
        end
    end
    return -1
end

function world.present(match, value) return value ~= nil and world.index(match, value) >= 0 end
function world.alive(match, value) return world.present(match, value) and value.hp > 0 end
function world.direction(value) return value.facing == constants.facings.right and 1 or -1 end
function world.state(value) return value.record.frame(value.frame).state end

-- The nearest living enemy within `range` pixels, or nil. Lying and blinking ones cannot be hit, so they do not count.
function world.nearest_enemy(match, value, range)
    local best, distance = nil, range or math.huge
    for index = 0, slots - 1 do
        local other = match.items[index]
        if other and other ~= value and other.record.kind == constants.record_kinds.character and other.hp > 0
           and other.team ~= value.team and other.blink == 0 and world.state(other) ~= states.lying then
            local away = math.abs(other.x - value.x) + math.abs(other.z - value.z)
            if away < distance then best, distance = other, away end
        end
    end
    return best
end

-- Up to `limit` of them, the nearest first.
function world.nearest_enemies(match, value, range, limit)
    local list = {}
    for index = 0, slots - 1 do
        local other = match.items[index]
        if other and other ~= value and other.record.kind == constants.record_kinds.character and other.hp > 0
           and other.team ~= value.team and other.blink == 0 and world.state(other) ~= states.lying then
            local away = math.abs(other.x - value.x) + math.abs(other.z - value.z)
            if away <= range then list[#list + 1] = {other = other, away = away, index = index} end
        end
    end
    table.sort(list, function(a, b)
        if a.away ~= b.away then return a.away < b.away end
        return a.index < b.index
    end)
    local nearest = {}
    for index = 1, math.min(limit, #list) do nearest[index] = list[index].other end
    return nearest
end

-- Puts an object into the match, seen from `from`. options: x (forward), y (up is negative), z, vx (forward), vy, vz,
-- frame, facing. Returns it, or nil if the match is full.
function world.spawn(match, from, id, options)
    local direction = world.direction(from)
    local x = trunc(from.x + direction * (options.x or 0))
    local y, z = trunc(from.y + (options.y or 0)), trunc(from.z + (options.z or 1))
    local slot = objects.create(match, id, from.owner, options.frame or 0, from.team, x, y, z,
        direction * (options.vx or 0) + 0.0, (options.vy or 0) + 0.0, (options.vz or 0) + 0.0,
        options.facing or from.facing)
    if slot == -1 then return nil end
    world.forget_hits(match, slot)
    local value = match.items[slot]
    local memory = world.memory(value)
    memory.index, memory.caster = slot, world.memory(from).caster or from
    return value
end

-- Lets the object in `slot` hit everyone again.
function world.forget_hits(match, slot)
    for index = 0, slots - 1 do
        local other = match.items[index]
        if other then other.pair_rest[slot] = 0 end
    end
end

-- Makes enemy shots burst that are within `reach` pixels to either side, or only in front with `ahead`.
function world.clear_shots(match, value, reach, options)
    options = options or {}
    for index = 0, slots - 1 do
        local other = match.items[index]
        if other and other.team ~= value.team and other.record.kind == constants.record_kinds.ball
           and world.state(other) == states.flying_ball then
            local ahead = (other.x - value.x) * world.direction(value)
            if ahead <= reach and ahead >= (options.ahead and -10 or -reach) and math.abs(other.z - value.z) <= (options.depth or 30)
               and other.y >= value.y - (options.height or 90) then
                other.vx, other.vy, other.vz = 0.0, 0.0, 0.0
                world.show(other, constants.ball_frames.hit)
            end
        end
    end
end

-- Whoever holds something lets go of it. Returns whether he held anything.
function world.disarm(match, value)
    local held = value.weapon > 0 and match.items[value.held_item]
    if value.weapon <= 0 then return false end
    value.weapon = constants.weapon_holder_codes.none
    if held then
        held.weapon, held.frame, held.vy = constants.weapon_holder_codes.none, 0, -5.0
        held.vx = world.direction(value) * -4.0
    end
    return true
end

function world.show(value, frame)
    value.frame, value.wait_counter = frame, 0
end

function world.remove(value) world.show(value, data.removed_frame) end

function world.sound(match, value, name)
    if name then sounds.item(match, value.x_int, data.asset(name, "wav")) end
end

-- Moves a fighter at once, inside the stage and on the ground.
function world.place(match, value, x, z)
    local width = match.stage.width or constants.screen.width
    local zone = match.stage.zboundary
    x = math.max(20, math.min(width - 20, x))
    z = math.max(zone[1] or z, math.min(zone[2] or z, z))
    value.x, value.y, value.z = x + 0.0, 0.0, z + 0.0
    value.vx, value.vy, value.vz = 0.0, 0.0, 0.0
    value.x_int, value.y_int, value.z_int = trunc(value.x), 0, trunc(value.z)
end

return world
