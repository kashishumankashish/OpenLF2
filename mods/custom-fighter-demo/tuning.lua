-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Everything this mod changes. Every number multiplies the value in the player's own game files, so
-- no original data is repeated here.
return {
    fighter_id = 11, -- Davis; other ids are listed as `fighter_ids` in scripts/base/game/constants.lua

    -- Names as in the fighter's file: walking_speed(z), running_speed(z), jump_height, jump_distance(z),
    -- dash_height, dash_distance(z), rowing_height, rowing_distance ...
    movement = {
        walking_speed = 1.25,
        running_speed = 1.2,
        jump_height = 1.1,
    },

    -- MP cost of the special moves, by the keys that start them: F = forward, U = up, D = down;
    -- a = attack, j = jump. "Fa" is Defend, forward, Attack; "ja" is Defend, Jump, Attack.
    special_cost = {
        Fa = 0.5,
        Da = 0.5,
        Ua = 0.7,
        Uj = 0.5,
    },
}
