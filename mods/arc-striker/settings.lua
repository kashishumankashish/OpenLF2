-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

return {
    -- Record ids: the fighter, the object with the bolt and all light effects, and the missile. `oid:` in
    -- data/fighter.txt names the last two.
    fighter_id = 62,
    effects_id = 262,
    missile_id = 263,
    fighter_path = "mods/arc-striker/fighter.txt",
    effects_path = "mods/arc-striker/effects.txt",
    missile_path = "mods/arc-striker/missile.txt",
    -- The common moves (walking, punches, falling, holding ...) come from this fighter in the player's own
    -- game files: 11 is Davis. Frames from `first_own_frame` on are only this mod's.
    base_fighter_id = 11,
    first_own_frame = 235,
    -- The frames a special move can start from, and the move each key sequence starts
    -- (F forward, U up, D down; a attack, j jump; ja is Jump, then Attack; always after Defend).
    special_frames = {0, 1, 2, 3, 5, 6, 7, 8, 110, 111},
    specials = {Fa = 240, Fj = 250, Da = 260, Ua = 270, Uj = 280, ja = 290},
    -- How much blocking he takes before his guard breaks. Other fighters: 31. It recovers by 1 each frame.
    guard_limit = 75,
    -- Holding Jump while coming down from a jump: he sinks this fast (pixels a frame) for `mp` a frame.
    hover = {frame = 235, last_frame = 236, sink = 2.0, mp = 1},
}
