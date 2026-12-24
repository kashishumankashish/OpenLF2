-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Float: `float = 5` in a config: while he runs he glides this many pixels above the ground, up and down like a boat, in
-- one picture instead of steps.
local constants = require("base/game/constants")
local lean = require("multiverse-pack/lib/lean")
local float = {}

-- Only the pictures change: his feet are lower in the cell, so that he is drawn higher.
function float.frames(frames, height)
    local beat = 0
    for index = constants.character_frames.running, constants.character_frames.running + 2 do
        local frame = frames[index]
        if frame then
            local up = height + (beat % 2) * 2
            frame.picture, frame.center_y = lean.cells.run, frame.center_y + up
            for _, list in ipairs({frame.bodies, frame.interactions}) do
                for _, area in ipairs(list) do area.y = area.y + up end
            end
            frame.body_bounds.y, frame.interaction_bounds.y = frame.body_bounds.y + up, frame.interaction_bounds.y + up
            beat = beat + 1
        end
    end
end

return float
