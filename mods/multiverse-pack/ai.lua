-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The computer plays the pack's fighters as it does any other, and lib/tactics.lua adds their special moves.
local tactics = require("multiverse-pack/lib/tactics")

return function(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end
    function extended.control(match, index, mode, scan)
        base.control(match, index, mode, scan)
        local value = match.items[index]
        if value and value.record.data.pack then tactics.step(match, value) end
    end
    return extended
end
