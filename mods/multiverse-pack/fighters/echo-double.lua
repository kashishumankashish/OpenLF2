-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- One of Tolliver's echoes: looks like him, punches and kicks, and goes up in smoke at the first hit. It has no moves of its own
-- on purpose, so it can never call another. Only comes when called.
return {
    name = "Echo",
    size = "standard",
    sheet = "full",
    art = "echo-ringer", -- his sheet and portraits
    playable = false,
    hp = 20,
    power = 0.8,
    speed = {walk = 6, run = 12, jump = 16.3, dash = 10, dash_far = 17},
}
