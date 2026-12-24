-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Adds three records to the game's object list and the fighter to the character picker.
local settings = require("arc-striker/settings")

return function(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end
    local listed, picked = false, false

    function extended.objects()
        local catalog = base.objects()
        if not listed then
            for _, entry in ipairs({
                {id = settings.fighter_id, kind = 0, path = settings.fighter_path},
                {id = settings.effects_id, kind = 3, path = settings.effects_path},
                {id = settings.missile_id, kind = 3, path = settings.missile_path},
            }) do
                assert(not catalog.by_id[entry.id], "arc-striker: id " .. entry.id .. " is already in use")
                catalog.list[#catalog.list + 1] = entry
                catalog.by_id[entry.id] = entry
            end
            listed = true
        end
        return catalog
    end

    function extended.load()
        local fighters = base.load()
        if not picked then
            local record
            for position, entry in ipairs(extended.objects().list) do
                if entry.id == settings.fighter_id then record = position - 1 end
            end
            local header = assert(engine.read_resource(settings.fighter_path):match("<bmp_begin>(.-)<bmp_end>"))
            fighters[#fighters + 1] = {id = settings.fighter_id, record = record, path = settings.fighter_path,
                name = (assert(header:match("name:%s*(%S+)")):gsub("_", " ")), hidden = false,
                portrait = assert(header:match("head:%s*(%S+)")), small = header:match("small:%s*(%S+)")}
            picked = true
        end
        return fighters
    end

    return extended
end
