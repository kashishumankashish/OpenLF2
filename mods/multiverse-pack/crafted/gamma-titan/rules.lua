-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Weight: the boulder flies in an arc and breaks on the ground, and the leap ends in a slam where he lands.
local settings = require("multiverse-pack/crafted/gamma-titan/settings")
local constants = require("base/game/constants")
local leap = settings.leap

local rules = {}

-- Returns the game's physics with his own around it.
function rules.around(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end

    function extended.step(match, value)
        local id, frame = value.record.id, value.frame
        local moving = value.hit_lag == 0
        if id == settings.boulder_id then
            base.step(match, value)
            if moving and frame < constants.ball_frames.hitting then
                value.vy = value.vy + settings.boulder_weight
                if value.y >= 0 and value.vy > 0 then
                    value.y, value.y_int, value.vy, value.vx, value.vz = 0.0, 0, 0.0, 0.0, 0.0
                    value.frame, value.wait_counter = constants.ball_frames.hit, 0
                end
            end
            return
        end
        local leaping = id == settings.fighter_id and frame >= leap.first and frame <= leap.last
        if leaping and moving and value.y < 0 and value.vy > 0 then value.vy = value.vy + leap.pull end
        base.step(match, value)
        if leaping and moving and value.y >= 0 and value.vy >= 0 then
            value.vx, value.vy, value.vz = 0.0, 0.0, 0.0
            value.frame, value.wait_counter = leap.land, 0
        end
    end

    return extended
end

return rules
