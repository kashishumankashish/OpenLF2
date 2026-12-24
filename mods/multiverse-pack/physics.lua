-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Once a frame, before an object moves, its own rules run (lib/runtime.lua).
local runtime = require("multiverse-pack/lib/runtime")

return function(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end
    function extended.step(match, value)
        runtime.step(match, value)
        return base.step(match, value)
    end
    return extended
end
