-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Which cell of assets/fighter.bmp each common frame shows (see SPRITES_GUIDE.md): {first frame, cells...}.
-- The special moves and the hover name their cells with `pic:` in data/fighter.txt.
local runs = {
    {0, 0, 1, 2, 3, 0},                  -- idle
    {5, 4, 5, 6, 7},                     -- walk
    {9, 10, 11, 12},                     -- run
    {12, 18, 19, 18, 19},                -- walk with a heavy thing
    {16, 18, 19, 18, 13},                -- run with it, brake
    {20, 30, 39, 39, 30, 30, 32, 39, 39, 32, 32}, -- swing a weapon
    {30, 25, 39, 26, 25, 25},            -- in the air
    {35, 37, 38, 38, 37, 37},            -- running
    {40, 25, 26, 26, 25, 25},            -- dashing
    {45, 30, 39, 39, 30, 30},            -- throw a light thing
    {50, 18, 39},                        -- throw a heavy thing
    {52, 25, 39, 26},                    -- throw in the air
    {55, 29, 29, 29, 29, 29},            -- drink
    {60, 30, 31, 31, 30, 30, 32, 33, 33, 32, 32}, -- left and right punch
    {70, 34, 35, 35, 35, 36, 36, 36, 36, 36, 36}, -- finishing kick
    {80, 25, 26, 26, 25, 25},            -- jump kick
    {85, 37, 38, 38, 37, 37},            -- running strike
    {90, 25, 26, 26, 26, 25},            -- dash kick
    {95, 27, 27, 27, 27, 27},            -- guard in the air
    {100, 17, 17, 15, 16, 17, 15, 16, 17, 17, 17}, -- flip and roll
    {110, 8, 8, 9, 9, 9},                -- guard, guard broken
    {115, 28, 28, 28, 28, 28},           -- pick up
    {120, 53, 54, 53, 54, 54, 53, 53, 53, 53, 53}, -- hold someone
    {130, 55, 55, 55, 55, 55, 57, 57, 57, 57, 57, 55, 55, 55, 55, 55}, -- being held
    {180, 60, 60, 61, 62, 63, 63},       -- fall on the back
    {186, 64, 64, 65, 65, 65, 65},       -- fall on the face
    {200, 68, 68, 68},                   -- frozen
    {203, 69, 69, 69, 69},               -- burning
    {207, 59},                           -- tired
    {210, 20, 20, 21},                   -- jump
    {213, 23, 24, 14, 23, 24},           -- dash, land
    {218, 13, 14},                       -- brake, land
    {220, 56, 56, 57, 57, 58, 58, 59, 59, 59, 59}, -- hurt, dizzy
    {230, 66, 67, 67, 66, 66},           -- lying
}

local cells = {}
for _, run in ipairs(runs) do
    for offset = 2, #run do cells[run[1] + offset - 2] = run[offset] end
end
return cells
