-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Fighters made by hand, with a data file of their own instead of a config: crafted/<name>/. settings.lua has the ids,
-- the keys and everything that is not in data/fighter.txt, sprites.lua the cell every common move shows, and rules.lua,
-- if there is one, what the data file cannot say. Their common moves come from the player's own game files.
local data = require("multiverse-pack/lib/data")
local crafted = {names = {"arc-striker", "gamma-titan", "web-slinger"}}

local combo_fields = {"Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}
local settings, cells = {}, {}
for _, name in ipairs(crafted.names) do
    settings[name] = require("multiverse-pack/crafted/" .. name .. "/settings")
    cells[name] = require("multiverse-pack/crafted/" .. name .. "/sprites")
end
function crafted.settings(name) return settings[name] end

-- Moves the points and areas of a frame made for 79 x 79 cells into larger ones, larger around the feet.
local function enlarge(frame, setting)
    local from_x, from_y, scale = frame.center_x, frame.center_y, setting.body_scale
    local function place(point)
        local copy = data.copy(point)
        copy.x = data.round((point.x - from_x) * scale) + setting.center_x
        copy.y = data.round((point.y - from_y) * scale) + setting.center_y
        return copy
    end
    local function areas(list)
        local copies = {}
        for index, area in ipairs(list) do
            copies[index] = place(area)
            copies[index].width, copies[index].height = data.round(area.width * scale), data.round(area.height * scale)
        end
        return copies, data.bounds(copies)
    end
    frame.bodies, frame.body_bounds = areas(frame.bodies)
    frame.interactions, frame.interaction_bounds = areas(frame.interactions)
    for _, interaction in ipairs(frame.interactions) do
        if interaction.kind == 0 then interaction.injury = data.round(interaction.injury * setting.damage_scale) end
    end
    for _, field in ipairs({"bpoint", "cpoint", "wpoint"}) do
        local point = frame[field]
        if point.x ~= 0 or point.y ~= 0 then frame[field] = place(point) end
    end
    frame.center_x, frame.center_y = setting.center_x, setting.center_y
end

-- A frame of the base fighter without anything that belongs to its own special moves.
local function common_frame(index, original, name)
    local setting, frame = settings[name], data.copy(original)
    local first = setting.first_own_frame
    frame.picture = cells[name][index] or 0
    frame.hits = data.copy(original.hits)
    for _, field in ipairs(combo_fields) do frame.hits[field] = 0 end
    for _, field in ipairs({"a", "d", "j"}) do
        if math.abs(frame.hits[field]) >= first then frame.hits[field] = 0 end
    end
    if math.abs(frame.next) >= first and math.abs(frame.next) < 400 then frame.next = 999 end
    if frame.opoint.kind ~= 0 then
        frame.opoint = data.copy(frame.opoint)
        frame.opoint.kind = 0
    end
    if setting.body_scale then enlarge(frame, setting) end
    return frame
end

local function on_ground(_, _, enemy) return enemy.y > -20 end

function crafted.build(name, base_catalog, base_data)
    local setting = settings[name]
    local entry = assert(base_catalog.objects().by_id[setting.base_fighter_id],
        name .. ": no fighter " .. setting.base_fighter_id)
    local common, own = base_data.load(entry.path), base_data.load(setting.fighter_path)
    local result = data.copy(common)
    result.name = (own.name:gsub("_", " "))
    result.head, result.small, result.sheets = own.head, own.small, own.sheets
    result.movement = data.copy(common.movement)
    for key, value in pairs(own.movement) do result.movement[key] = value end
    result.max_hp, result.guard_limit = setting.max_hp, setting.guard_limit
    result.frames = {}
    for index, frame in pairs(common.frames) do
        if index < setting.first_own_frame then result.frames[index] = common_frame(index, frame, name) end
    end
    local move_frames = {}
    for index, frame in pairs(own.frames) do result.frames[index], move_frames[index] = frame, "own" end
    for _, index in ipairs(setting.special_frames) do
        local frame = result.frames[index]
        if frame then
            for field, target in pairs(setting.specials) do frame.hits[field] = target end
        end
    end
    if setting.resist then
        for _, index in ipairs(setting.resist.frames) do result.frames[index].resist = setting.resist.percent end
    end
    local plans = {}
    for index, plan in ipairs(setting.plans) do
        plans[index] = data.copy(plan)
        plans[index].weight, plans[index].when = plan.weight or 1, plan.grounded and on_ground or nil
    end
    result.pack = {ticks = {}, plans = plans, scale = setting.body_scale or 1, move_frames = move_frames}
    -- Recordings and network games compare this sum, so both sides need the same version of the pack.
    result.token_checksum = common.token_checksum + own.token_checksum
    return result
end

-- Their own rules around the game's physics.
function crafted.rules(base)
    for _, name in ipairs(crafted.names) do
        if settings[name].has_rules then base = require("multiverse-pack/crafted/" .. name .. "/rules").around(base) end
    end
    return base
end

return crafted
