-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Runs the pack's own rules once a frame for every object that belongs to it: the event of a frame when it is entered,
-- and the `ticks` of its record (record.data.pack.ticks), each a function(match, value, memory).
local world = require("multiverse-pack/lib/world")
local runtime = {}

function runtime.step(match, value)
    local pack = value.record.data.pack
    if not pack then return end
    local memory = world.memory(value)
    local moving = value.hit_lag == 0  -- a hit stops both sides for a moment
    if moving then memory.age = memory.age + 1 end
    if value.frame ~= memory.seen or value.record ~= memory.record then
        memory.seen, memory.record = value.frame, value.record
        local event = value.record.frame(value.frame).event
        if event then event(match, value, memory) end
    end
    if not moving then return end
    -- An event or a tick may have changed the record, so read it again.
    pack = value.record.data.pack
    for _, tick in ipairs(pack and pack.ticks or {}) do tick(match, value, memory) end
end

return runtime
