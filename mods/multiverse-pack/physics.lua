-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Once a frame, before an object moves, its own rules run, and after it those for landing (lib/runtime.lua).
local crafted = require("multiverse-pack/lib/crafted")
local runtime = require("multiverse-pack/lib/runtime")

return function(base)
    base = crafted.rules(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end
    function extended.step(match, value)
        runtime.step(match, value)
        local before, record, moving = value.frame, value.record, value.hit_lag == 0
        local result = base.step(match, value)
        if moving and record.data.pack then runtime.landed(match, value, before, record) end
        return result
    end
    return extended
end
