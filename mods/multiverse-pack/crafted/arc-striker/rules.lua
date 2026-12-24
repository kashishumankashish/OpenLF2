-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The jet boots: holding Jump on the way down from a jump or a Jet Boost slows the fall and costs MP.
local settings = require("multiverse-pack/crafted/arc-striker/settings")
local constants = require("base/game/constants")
local hover = settings.hover

local rules = {}

-- Returns the game's physics with his own around it.
function rules.around(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end

    function extended.step(match, value)
        if value.record.id == settings.fighter_id and value.hit_lag == 0 then
            local hovering = value.frame == hover.frame or value.frame == hover.last_frame
            local jumping = value.record.frame(value.frame).state == constants.frame_states.jumping
            if jumping and value.keys.jump and value.y < 0 and value.vy > 0 and value.mp >= hover.mp then
                if match.running then
                    value.mp = value.mp - hover.mp
                    value.mp_spent = value.mp_spent + hover.mp
                end
                if value.vy > hover.sink then value.vy = hover.sink end
                if not hovering then value.frame = hover.frame end
            elseif hovering then
                value.frame = constants.character_frames.jump + 2
            end
        end
        return base.step(match, value)
    end

    return extended
end

return rules
