-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The 70-cell sheet, for a fighter whose config says `sheet = "full"`: as many pictures for the common moves as the
-- fighters in crafted/ have, and the cells 40 to 52 for his own special moves. The config names those:
--   cells = {["lash"] = 40, ...}
-- With `idle = {four cells}` he stands in those of the cells 0 to 3, in this order, and not in one after the other.
-- layouts/<fighter>.json says the same to the two packers (tools/pack_sprites.py, dist/web/sprite-packer.js).
local full = {columns = 10, rows = 7}

-- The names moves use when their config does not say anything else, see lib/lean.lua.
local cells = {
    idle = 0, step = 4, step2 = 7, run = 10, jump = 21, guard = 8, punch = 31, kick = 35, hurt = 56, falling = 61,
    lying = 66, crouch = 14, cast = 31, dash = 23, rise = 21, power = 18,
}

-- Which cell every common frame shows: {first frame, cells...}. The game plays the walk as 5 6 7 8 7 6 and the run as
-- 9 10 11 10, so the walk is half a stride, from one leg in front to the other.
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
    {52, 25, 39, 22},                    -- throw in the air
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
full.common = {}
for _, run in ipairs(runs) do
    for offset = 2, #run do full.common[run[1] + offset - 2] = run[offset] end
end

-- The layout of one fighter. own, idle: `cells` and `idle` of his config.
function full.layout(own, name, idle)
    local names = {}
    for key, value in pairs(cells) do names[key] = value end
    for key, value in pairs(own or {}) do
        assert(not cells[key], name .. ": the cell name " .. key .. " is taken")
        assert(value >= 40 and value <= 52, name .. ": the cells of his own are 40 to 52, not " .. value)
        names[key] = value
    end
    local common = full.common
    if idle then
        common = {}
        for frame, cell in pairs(full.common) do common[frame] = cell end
        for frame = 0, 3 do
            assert(idle[frame + 1] and idle[frame + 1] <= 3, name .. ": idle names four of the cells 0 to 3")
            common[frame] = idle[frame + 1]
        end
        names.idle = idle[1]
    end
    local layout = {columns = full.columns, rows = full.rows, common = common, cells = names}
    function layout.cell(cell)
        if type(cell) == "number" then return cell end
        return assert(names[cell], name .. ": there is no cell called " .. tostring(cell))
    end
    return layout
end

return full
