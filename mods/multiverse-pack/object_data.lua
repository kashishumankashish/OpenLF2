-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The pack's fighters are made by Lua, not read from a file.
local registry = require("multiverse-pack/registry")

return function(base)
    local extended = {}
    for key, value in pairs(base) do extended[key] = value end
    function extended.load(path)
        if path:sub(1, 21) ~= "mods/multiverse-pack/" then return base.load(path) end
        if path:sub(-4) == ".txt" then return base.load(path) end -- the data files of crafted/
        require("base/game/catalog").objects() -- builds them
        return assert(registry.data(path), "multiverse-pack: nothing is called " .. path)
    end
    return extended
end
