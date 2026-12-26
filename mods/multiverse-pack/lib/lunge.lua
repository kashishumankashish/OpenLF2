-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Lunge: another running attack. `lunge = {times = 1.5, push = 20, fall = 30}` in a config: its blow does `times` the damage of
-- his common punch and sends whoever it hits this fast along the ground. A `fall` of 40 or less leaves him on his feet, so
-- that he skids. `speed = 14` makes him dart forward with it. Everything else about the running attack stays as it is, its timing too.
local data = require("multiverse-pack/lib/data")
local lunge = {}

local function hardest(frames, first, last)
    local most = 0
    for index = first, last do
        for _, attack in ipairs(frames[index] and frames[index].interactions or {}) do
            if attack.kind == 0 then most = math.max(most, attack.injury) end
        end
    end
    return most
end

function lunge.frames(frames, settings)
    local punch = hardest(frames, 60, 69)
    for index = 85, 89 do
        if settings.speed and index < 88 and frames[index] then frames[index].dvx = settings.speed end
        for _, attack in ipairs(frames[index] and frames[index].interactions or {}) do
            if attack.kind == 0 then
                attack.injury = data.round(punch * (settings.times or 1.5))
                attack.dvx, attack.fall = settings.push or 20, settings.fall or 30
            end
        end
    end
end

return lunge
