-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Adds the pack's fighters and objects to the game's lists.
local registry = require("multiverse-pack/registry")

return function(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end
    local listed, picked = false, false

    function extended.objects()
        local catalog = base.objects()
        if not listed then
            listed = true
            registry.build(base, require("base/game/object_data"))
            for _, entry in ipairs(registry.entries()) do
                assert(not catalog.by_id[entry.id], "multiverse-pack: id " .. entry.id .. " is already in use")
                catalog.list[#catalog.list + 1] = entry
                catalog.by_id[entry.id] = entry
            end
        end
        return catalog
    end

    function extended.load()
        local fighters = base.load()
        if not picked then
            picked = true
            local position = {}
            for index, entry in ipairs(extended.objects().list) do position[entry.id] = index - 1 end
            for _, fighter in ipairs(registry.playable()) do
                fighters[#fighters + 1] = {id = fighter.id, record = position[fighter.id], path = fighter.path,
                    name = fighter.name, hidden = false, portrait = fighter.portrait, small = fighter.small,
                    random = true}
            end
        end
        return fighters
    end

    return extended
end
