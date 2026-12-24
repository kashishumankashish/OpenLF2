-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

return {
    -- Record ids: the fighter, and the object that holds the shot and the thread effects. `oid:` in
    -- data/fighter.txt names the second one.
    fighter_id = 61,
    thread_id = 261,
    fighter_path = "mods/web-slinger/fighter.txt",
    thread_path = "mods/web-slinger/thread.txt",
    -- The common moves (walking, punches, falling, holding ...) come from this fighter in the player's own
    -- game files: 11 is Davis. Frames from `first_own_frame` on are only this mod's.
    base_fighter_id = 11,
    first_own_frame = 235,
    -- The frames a special move can start from, and the move each key sequence starts
    -- (F forward, U up, D down; a attack, j jump; always after Defend).
    special_frames = {0, 1, 2, 3, 5, 6, 7, 8, 110, 111},
    specials = {Fa = 240, Fj = 250, Da = 260, Uj = 270, Ua = 280},
}
