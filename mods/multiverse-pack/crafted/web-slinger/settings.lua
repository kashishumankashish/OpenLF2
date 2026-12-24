-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

return {
    -- Record ids: the fighter, and the object that holds the shot and the thread effects. `oid:` in
    -- data/fighter.txt names the second one.
    fighter_id = 61,
    thread_id = 261,
    fighter_path = "mods/multiverse-pack/w/fighter.txt",
    thread_path = "mods/multiverse-pack/w/thread.txt",
    -- The common moves (walking, punches, falling, holding ...) come from this fighter in the player's own
    -- game files: 11 is Davis. Frames from `first_own_frame` on are only his own.
    base_fighter_id = 11,
    first_own_frame = 235,
    -- The common moves are made for 79 x 79 cells. Here is where his feet are in the larger ones. He is as tall as the
    -- fighter those moves come from, so their hit areas and reach stay as they are and only move with the cell.
    center_x = 49,
    center_y = 99,
    body_scale = 1,
    damage_scale = 1,
    -- The frames a special move can start from, and the move each key sequence starts
    -- (F forward, U up, D down; a attack, j jump; always after Defend).
    special_frames = {0, 1, 2, 3, 5, 6, 7, 8, 110, 111},
    specials = {Fa = 240, Fj = 250, Da = 260, Uj = 270, Ua = 280},
    -- What he puts into a match.
    objects = {{id = 261, path = "mods/multiverse-pack/w/thread.txt"}},
    -- When the computer uses each special: how far away and how far up or down the stage the enemy is (pixels);
    -- grounded: only against someone on the ground; around: also behind him. See lib/tactics.lua.
    plans = {
        {keys = "Fa", mp = 30, near = 60, far = 380, depth = 12},
        {keys = "Fj", mp = 40, near = 50, far = 220, depth = 14, grounded = true},
        {keys = "Da", mp = 35, near = 50, far = 215, depth = 12, grounded = true},
        {keys = "Uj", mp = 30, near = 110, far = 260, depth = 30, grounded = true},
        {keys = "Ua", mp = 45, near = 0, far = 45, depth = 12, weight = 2},
    },
}
