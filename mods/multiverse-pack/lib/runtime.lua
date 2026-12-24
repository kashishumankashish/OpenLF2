-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Runs the pack's own rules once a frame for every object that belongs to it, each a function(match, value, memory):
--   event   of a frame, when it is entered
--   tick    of a frame, every time while it is shown
--   land    of a frame, when he comes down on the ground in it: a frame number to go to, or a function
--   ticks   of the record (record.data.pack.ticks), always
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
    local tick_now = value.record.frame(value.frame).tick
    if tick_now then tick_now(match, value, memory) end
    -- An event or a tick may have changed the record, so read it again.
    pack = value.record.data.pack
    for _, tick in ipairs(pack and pack.ticks or {}) do tick(match, value, memory) end
end

-- After the object has moved. `before`: the frame it was in; the game itself has a landing of its own.
function runtime.landed(match, value, before, record)
    local land = record.frame(before).land
    if not land or value.record ~= record or value.y < 0 or value.vy < 0 then return end
    world.show(value, before)
    value.y, value.y_int, value.vy = 0.0, 0, 0.0
    if type(land) == "number" then world.show(value, land)
    else land(match, value, world.memory(value)) end
end

return runtime
