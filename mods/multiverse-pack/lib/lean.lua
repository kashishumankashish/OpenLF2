-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The 16-cell sheet: four strips of four sprites. tools/pack_sprites.py packs it, SPRITES_GUIDE.md shows it.
local lean = {columns = 4, rows = 4}

lean.cells = {
    idle = 0, step = 1, step2 = 2, run = 3,           -- move.png
    jump = 4, guard = 5, punch = 6, kick = 7,         -- action.png
    hurt = 8, falling = 9, lying = 10, crouch = 11,   -- hurt.png
    cast = 12, dash = 13, rise = 14, power = 15,      -- special.png
}

-- How large each size is: 55, 75, 88 and 100 pixels standing, the original fighters are about 75. `cell`: the visible part
-- of a cell; `scale`: hit areas and reach of the common moves.
lean.sizes = {
    small = {cell = 119, scale = 0.75},
    standard = {cell = 119, scale = 1},
    large = {cell = 119, scale = 1.15},
    giant = {cell = 159, scale = 1.25},
}
-- Heights in the configs, such as `height = 34` for a hand, are for a fighter of 52 pixels; times this, they fit a
-- standard one. It is less than 75 / 52, so that shots do not pass over small fighters.
lean.lift = 1.25

-- Which cell every common frame shows: {first frame, last frame, cell or cells to go through}.
local runs = {
    {0, 3, "idle"}, {5, 8, "step", "idle", "step2", "idle"}, {9, 11, "run", "step", "run"},
    {12, 15, "step", "step2"}, {16, 18, "step", "step2"}, {19, 19, "crouch"},
    {20, 24, "guard", "punch", "punch", "punch", "idle"}, {25, 29, "guard", "punch", "punch", "punch", "idle"},
    {30, 34, "jump", "punch", "punch", "jump", "jump"}, {35, 39, "dash"}, {40, 44, "dash"},
    {45, 49, "guard", "punch", "punch", "punch", "idle"}, {50, 51, "rise", "punch"},
    {52, 54, "jump", "punch", "jump"}, {55, 59, "guard"},
    {60, 64, "guard", "punch", "punch", "punch", "idle"}, {65, 69, "idle", "punch", "punch", "punch", "guard"},
    {70, 79, "guard", "kick", "kick", "kick", "idle"}, {80, 84, "jump", "kick", "kick", "kick", "jump"},
    {85, 89, "dash"}, {90, 94, "jump", "kick", "kick", "kick", "jump"}, {95, 99, "guard"},
    {100, 109, "crouch"}, {110, 111, "guard"}, {112, 114, "hurt"}, {115, 119, "crouch"},
    {120, 129, "cast", "punch", "cast", "punch"}, {130, 149, "hurt"},
    {180, 191, "falling"}, {200, 206, "hurt"}, {207, 209, "crouch"}, {210, 211, "crouch"}, {212, 212, "jump"},
    {213, 214, "dash"}, {215, 215, "crouch"}, {216, 217, "dash"}, {218, 219, "crouch"},
    {220, 229, "hurt"}, {230, 234, "lying"},
}
lean.common = {}
for _, run in ipairs(runs) do
    for frame = run[1], run[2] do
        lean.common[frame] = lean.cells[run[3 + math.min(frame - run[1], #run - 3)]]
    end
end

-- A cell by name ("cast") or by number.
function lean.cell(name)
    if type(name) == "number" then return name end
    return assert(lean.cells[name], "multiverse-pack: there is no cell called " .. tostring(name))
end

return lean
