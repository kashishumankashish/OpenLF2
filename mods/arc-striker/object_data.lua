-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Builds the fighter's record when the game loads its file: the common moves of a base fighter from the
-- player's own game files, shown with this mod's sprites, plus everything data/fighter.txt sets.
local settings = require("arc-striker/settings")
local cells = require("arc-striker/sprites")

local return_to_standing = 999
local combo_fields = {"Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}

local function shallow_copy(source)
    local copy = {}
    for key, value in pairs(source) do copy[key] = value end
    return copy
end

-- A frame of the base fighter without anything that belongs to its own special moves.
local function common_frame(index, original)
    local frame = shallow_copy(original)
    frame.picture = cells[index] or 0
    frame.hits = shallow_copy(original.hits)
    for _, field in ipairs(combo_fields) do frame.hits[field] = 0 end
    for _, field in ipairs({"a", "d", "j"}) do
        if math.abs(frame.hits[field]) >= settings.first_own_frame then frame.hits[field] = 0 end
    end
    if math.abs(frame.next) >= settings.first_own_frame and math.abs(frame.next) < 400 then frame.next = return_to_standing end
    if frame.opoint.kind ~= 0 then
        frame.opoint = shallow_copy(frame.opoint)
        frame.opoint.kind = 0
    end
    return frame
end

local function build(base)
    local entry = assert(require("base/game/catalog").objects().by_id[settings.base_fighter_id],
        "arc-striker: no fighter " .. settings.base_fighter_id)
    local common, own = base.load(entry.path), base.load(settings.fighter_path)
    local data = shallow_copy(common)
    data.name = (own.name:gsub("_", " "))
    data.head, data.small, data.sheets = own.head, own.small, own.sheets
    data.movement = shallow_copy(common.movement)
    for key, value in pairs(own.movement) do data.movement[key] = value end
    data.frames = {}
    for index, frame in pairs(common.frames) do
        if index < settings.first_own_frame then data.frames[index] = common_frame(index, frame) end
    end
    for index, frame in pairs(own.frames) do data.frames[index] = frame end
    for _, index in ipairs(settings.special_frames) do
        local frame = data.frames[index]
        if frame then
            for field, target in pairs(settings.specials) do frame.hits[field] = target end
        end
    end
    data.guard_limit = settings.guard_limit
    -- Recordings and network games compare this sum, so both sides need the same version of the mod.
    data.token_checksum = common.token_checksum + own.token_checksum
    return data
end

return function(base)
    local extended = shallow_copy(base)
    local fighter
    function extended.load(path)
        if path ~= settings.fighter_path then return base.load(path) end
        fighter = fighter or build(base)
        return fighter
    end
    return extended
end
