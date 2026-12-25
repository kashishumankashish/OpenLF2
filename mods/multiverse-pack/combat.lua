-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The rules of hitting are the game's own; only some sounds differ (lib/voice.lua).
local voice = require("multiverse-pack/lib/voice")

return function(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end
    function extended.apply(match, index) return voice.apply(base.apply, match, index) end
    return extended
end
