-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Rick Sanchez's helper, a thin blue fellow with a tuft of orange hair and a wide grin. Only comes when called.
return {
    name = "Jack",
    size = "small",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/jack-box.json
    playable = false,
    hp = 300,
    power = 0.9,
    haste = 1.3,
    melee_reach = 1.3,
    speed = {walk = 7, run = 12, jump = 14},
}
