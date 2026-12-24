-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Decorates base/game/object_data: loading the tuned fighter returns a changed copy, every other
-- file passes through. The base module's cached record is never written to.
local tuning = require("custom-fighter-demo/tuning")

local hit_fields = {"Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}
-- A frame's mp holds both costs: thousands are HP (in tens), the rest is MP.
local hp_radix = 1000

local function shallow_copy(source)
    local copy = {}
    for key, value in pairs(source) do copy[key] = value end
    return copy
end

local function tuned_movement(original)
    local movement = shallow_copy(original)
    for name, factor in pairs(tuning.movement) do
        assert(type(original[name]) == "number", "custom-fighter-demo: the fighter has no " .. name)
        movement[name] = original[name] * factor
    end
    return movement
end

-- A special starts by entering the frame its hit_ field names, and entering that frame is what costs MP.
local function tuned_frames(original)
    local frames, done = shallow_copy(original), {}
    for _, field in ipairs(hit_fields) do
        local factor = tuning.special_cost[field]
        if factor then
            for _, frame in pairs(original) do
                local target = math.abs(frame.hits[field])
                local entry = original[target]
                if target ~= 0 and entry and entry.mp > 0 and not done[target] then
                    local mp = entry.mp % hp_radix
                    local changed = shallow_copy(entry)
                    changed.mp = entry.mp - mp + math.min(hp_radix - 1, math.floor(mp * factor + 0.5))
                    frames[target], done[target] = changed, true
                end
            end
        end
    end
    return frames
end

-- Recordings and network games compare this sum, so games with other tuning are refused instead of
-- drifting apart.
local function tuned_checksum(original)
    local sum = original
    for _, group in ipairs({tuning.movement, tuning.special_cost}) do
        for name, factor in pairs(group) do
            local weight = 0
            for index = 1, #name do weight = weight + name:byte(index) * index end
            sum = sum + weight * math.floor(factor * 1000 + 0.5)
        end
    end
    return sum
end

return function(base)
    local extended = shallow_copy(base)
    local tuned, tuned_path

    function extended.load(path)
        local original = base.load(path)
        if not tuned_path then
            local entry = require("base/game/catalog").objects().by_id[tuning.fighter_id]
            tuned_path = assert(entry, "custom-fighter-demo: no fighter " .. tuning.fighter_id).path
        end
        -- The base caches by its cleaned-up path, so one file always gives the same record.
        if original ~= base.load(tuned_path) then return original end
        if not tuned then
            tuned = shallow_copy(original)
            tuned.movement = tuned_movement(original.movement)
            tuned.frames = tuned_frames(original.frames)
            tuned.token_checksum = tuned_checksum(original.token_checksum)
        end
        return tuned
    end

    return extended
end
