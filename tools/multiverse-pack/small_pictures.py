#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Makes the small pictures of the pack's fighters again, from the first cell of their packed sheets.

    small_pictures.py [name ...]        without names, all of them

They are what the menus and the status bar show. tools/pack_sprites.py makes one for each fighter it packs, too."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pack_sprites  # noqa: E402

PACK = ROOT / "mods/multiverse-pack"


def main():
    wanted = set(sys.argv[1:])
    found = {}
    for small in sorted((PACK / "assets").glob("*-small.bmp")):
        name = small.stem.removesuffix("-small")
        size = pack_sprites.config_size(PACK / "fighters" / f"{name}.lua", None) or "standard"
        found[name] = PACK / "assets" / f"{name}.bmp", small, pack_sprites.SIZES[size][1]
    for folder in sorted((PACK / "crafted").iterdir()):
        layout = json.loads((folder / "sprites_layout.json").read_text(encoding="utf-8"))
        found[folder.name] = folder / "assets/fighter.bmp", folder / "assets/small.bmp", layout.get("cell", [80, 80])
    if unknown := wanted - set(found):
        sys.exit("there is no " + ", ".join(sorted(unknown)))
    for name, (sheet, small, grid) in found.items():
        if not wanted or name in wanted:
            standing = pack_sprites.standing_cell(np.asarray(Image.open(sheet).convert("RGB")), grid)
            pack_sprites.small_picture(standing).save(small)


if __name__ == "__main__":
    main()
