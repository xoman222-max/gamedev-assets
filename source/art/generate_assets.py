#!/usr/bin/env python3
"""
Procedural 16x16 Retro Pixel-Art Game Asset Generator
Produces a cohesive top-down fantasy RPG asset pack with exact grid alignment,
transparent backgrounds, and consistent warm JRPG color palette.

Run from repository root:
    python3 source/art/generate_assets.py
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# Cohesive Fantasy RPG Palette (inspired by classic 16-bit JRPGs)
# ---------------------------------------------------------------------------
PAL = {
    "_": (0, 0, 0, 0),          # transparent
    "K": (28, 22, 30, 255),     # dark warm outline (never pure harsh black)
    "W": (248, 245, 236, 255),  # warm white
    "L": (200, 196, 188, 255),  # light gray
    "G": (132, 130, 138, 255),  # mid gray
    "D": (76, 74, 88, 255),     # dark gray
    "S": (48, 44, 58, 255),     # slate shadow

    # Grass / Nature
    "g1": (138, 204, 88, 255),  # light grass
    "g2": (98, 168, 72, 255),   # mid grass
    "g3": (64, 126, 56, 255),   # dark grass
    "g4": (42, 86, 44, 255),    # deep forest shadow

    # Dirt / Wood / Brown
    "b1": (218, 172, 114, 255), # light sand/dirt
    "b2": (182, 130, 80, 255),  # mid dirt/wood
    "b3": (134, 88, 52, 255),   # dark wood/dirt
    "b4": (88, 54, 34, 255),    # deep bark brown

    # Water / Ice / Blue
    "w1": (152, 222, 244, 255), # foam / highlight
    "w2": (76, 168, 218, 255),  # mid water
    "w3": (44, 112, 178, 255),  # deep water
    "w4": (28, 72, 128, 255),   # abyss blue

    # Red / Fire / Roof
    "r1": (250, 146, 112, 255), # salmon highlight
    "r2": (222, 68, 62, 255),   # bright red
    "r3": (162, 36, 44, 255),   # dark red
    "r4": (106, 22, 34, 255),   # maroon

    # Gold / Yellow / Torch
    "y1": (255, 244, 164, 255), # pale yellow
    "y2": (248, 204, 68, 255),  # bright gold
    "y3": (208, 142, 38, 255),  # dark gold / amber
    "y4": (242, 128, 42, 255),  # orange fire

    # Skin
    "s1": (252, 216, 180, 255), # skin highlight
    "s2": (232, 178, 136, 255), # skin mid
    "s3": (184, 124, 88, 255),  # skin shadow

    # Magic / Purple / Slime / Gem
    "p1": (206, 164, 252, 255), # light purple
    "p2": (146, 86, 208, 255),  # mid purple
    "p3": (92, 46, 142, 255),   # dark purple
    "c1": (128, 244, 188, 255), # mint cyan (slime / emerald)
    "c2": (62, 194, 134, 255),  # mid emerald
    "c3": (34, 128, 92, 255),   # dark emerald

    # Stone Dungeon
    "d1": (124, 120, 136, 255), # stone highlight
    "d2": (92, 88, 104, 255),   # stone mid
    "d3": (62, 58, 74, 255),    # stone dark
    "d4": (38, 34, 48, 255),    # stone deep
}


def ensure_dir(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)


def draw_grid(img: Image.Image, ox: int, oy: int, rows: list[str], legend: dict[str, tuple]):
    """Stamp an ASCII pixel grid onto img at top-left (ox, oy)."""
    px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            col = legend.get(ch)
            if col and col[3] > 0:
                px[ox + x, oy + y] = col


def make_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# Default single-character legend for compact 16x16 ASCII sprites
LEG = {
    ".": PAL["_"],
    " ": PAL["_"],
    "K": PAL["K"],
    "W": PAL["W"],
    "L": PAL["L"],
    "G": PAL["G"],
    "D": PAL["D"],
    "S": PAL["S"],
    "g": PAL["g2"],
    "h": PAL["g1"],
    "f": PAL["g3"],
    "e": PAL["g4"],
    "b": PAL["b2"],
    "a": PAL["b1"],
    "n": PAL["b3"],
    "m": PAL["b4"],
    "w": PAL["w2"],
    "u": PAL["w1"],
    "v": PAL["w3"],
    "x": PAL["w4"],
    "r": PAL["r2"],
    "q": PAL["r1"],
    "t": PAL["r3"],
    "z": PAL["r4"],
    "y": PAL["y2"],
    "Y": PAL["y1"],
    "o": PAL["y4"],
    "O": PAL["y3"],
    "s": PAL["s1"],
    "S": PAL["s2"],
    "k": PAL["s3"],
    "p": PAL["p2"],
    "P": PAL["p1"],
    "Q": PAL["p3"],
    "c": PAL["c2"],
    "C": PAL["c1"],
    "j": PAL["c3"],
    "1": PAL["d1"],
    "2": PAL["d2"],
    "3": PAL["d3"],
    "4": PAL["d4"],
}


# ---------------------------------------------------------------------------
# 1. OVERWORLD TILESET (8 cols x 4 rows, 16x16 = 128x64)
# ---------------------------------------------------------------------------
def build_overworld_tileset():
    img = make_canvas(128, 64)
    px = img.load()

    def fill_tile(tx, ty, col):
        for y in range(16):
            for x in range(16):
                px[tx * 16 + x, ty * 16 + y] = col

    def speckle(tx, ty, points, col):
        for x, y in points:
            px[tx * 16 + x, ty * 16 + y] = col

    # Row 0: Grass variants, dirt path, cobblestone
    # (0,0) grass plain
    fill_tile(0, 0, PAL["g2"])
    speckle(0, 0, [(2, 3), (3, 3), (10, 5), (11, 11), (6, 13), (13, 2)], PAL["g1"])
    speckle(0, 0, [(4, 8), (12, 9), (1, 12), (8, 2), (14, 14)], PAL["g3"])

    # (1,0) grass tufts
    fill_tile(1, 0, PAL["g2"])
    speckle(1, 0, [(3, 4), (4, 3), (5, 4), (10, 10), (11, 9), (12, 10), (7, 13)], PAL["g1"])
    speckle(1, 0, [(3, 5), (4, 5), (5, 5), (10, 11), (11, 11), (12, 11), (8, 2)], PAL["g3"])

    # (2,0) grass with red/yellow wildflowers
    fill_tile(2, 0, PAL["g2"])
    speckle(2, 0, [(2, 2), (12, 7), (6, 12), (13, 13)], PAL["g1"])
    speckle(2, 0, [(4, 5), (11, 12)], PAL["r2"])
    speckle(2, 0, [(4, 4), (3, 5), (5, 5), (11, 11), (10, 12), (12, 12)], PAL["r1"])
    speckle(2, 0, [(10, 4)], PAL["y2"])
    speckle(2, 0, [(9, 4), (11, 4), (10, 3), (10, 5)], PAL["W"])

    # (3,0) grass with blue/white wildflowers
    fill_tile(3, 0, PAL["g2"])
    speckle(3, 0, [(1, 6), (8, 3), (14, 11)], PAL["g1"])
    speckle(3, 0, [(5, 10), (12, 4)], PAL["y2"])
    speckle(3, 0, [(5, 9), (4, 10), (6, 10), (5, 11)], PAL["w1"])
    speckle(3, 0, [(12, 3), (11, 4), (13, 4), (12, 5)], PAL["W"])

    # (4,0) dirt path plain
    fill_tile(4, 0, PAL["b2"])
    speckle(4, 0, [(2, 2), (3, 2), (9, 6), (12, 11), (5, 13), (13, 3)], PAL["b1"])
    speckle(4, 0, [(4, 7), (10, 10), (1, 11), (7, 3), (14, 14)], PAL["b3"])

    # (5,0) dirt path with pebbles
    fill_tile(5, 0, PAL["b2"])
    speckle(5, 0, [(3, 5), (4, 5), (3, 6), (4, 6), (11, 10), (12, 10)], PAL["L"])
    speckle(5, 0, [(4, 6), (12, 11)], PAL["G"])
    speckle(5, 0, [(8, 2), (2, 12), (13, 4)], PAL["b1"])
    speckle(5, 0, [(6, 9), (9, 13)], PAL["b3"])

    # (6,0) cobblestone village road (warm paved flagstones, subtle mortar)
    fill_tile(6, 0, PAL["b2"])
    stones = [
        (1, 1, 6, 4), (8, 1, 7, 4),
        (0, 6, 4, 4), (5, 6, 6, 4), (12, 6, 4, 4),
        (1, 11, 7, 4), (9, 11, 6, 4),
    ]
    for sx, sy, sw, sh in stones:
        for y in range(sy, sy + sh):
            for x in range(sx, sx + sw):
                if (x == sx and y == sy) or (x == sx + sw - 1 and y == sy + sh - 1):
                    continue
                if y == sy:
                    px[6 * 16 + x, y] = PAL["W"]
                elif y == sy + sh - 1:
                    px[6 * 16 + x, y] = PAL["G"]
                else:
                    px[6 * 16 + x, y] = PAL["L"]

    # (7,0) sand / beach
    fill_tile(7, 0, PAL["y1"])
    speckle(7, 0, [(2, 4), (6, 9), (12, 3), (14, 12), (4, 13)], PAL["b1"])
    speckle(7, 0, [(9, 6), (3, 10), (11, 13)], PAL["b2"])

    # Row 1: Path edges & wooden bridge
    # (0,1) dirt border top (grass above, dirt below)
    fill_tile(0, 1, PAL["b2"])
    for x in range(16):
        h = 3 if x % 4 in (0, 1) else 2
        for y in range(h):
            px[x, 16 + y] = PAL["g2"]
        px[x, 16 + h] = PAL["g3"]
        px[x, 16 + h + 1] = PAL["b3"]

    # (1,1) dirt border bottom
    fill_tile(1, 1, PAL["b2"])
    for x in range(16):
        h = 3 if x % 4 in (1, 2) else 2
        for y in range(16 - h, 16):
            px[16 + x, 16 + y] = PAL["g2"]
        px[16 + x, 16 + 15 - h] = PAL["g3"]

    # (2,1) dirt border left
    fill_tile(2, 1, PAL["b2"])
    for y in range(16):
        w = 3 if y % 4 in (0, 2) else 2
        for x in range(w):
            px[32 + x, 16 + y] = PAL["g2"]
        px[32 + w, 16 + y] = PAL["g3"]

    # (3,1) dirt border right
    fill_tile(3, 1, PAL["b2"])
    for y in range(16):
        w = 3 if y % 4 in (1, 3) else 2
        for x in range(16 - w, 16):
            px[48 + x, 16 + y] = PAL["g2"]
        px[48 + 15 - w, 16 + y] = PAL["g3"]

    # (4,1) wooden bridge horizontal
    fill_tile(4, 1, PAL["w2"])
    for y in range(2, 14):
        for x in range(16):
            c = PAL["b3"] if x % 4 == 0 else (PAL["b1"] if x % 4 == 1 else PAL["b2"])
            if y in (2, 13):
                c = PAL["b4"]
            px[64 + x, 16 + y] = c
    for x in (1, 14):
        for y in (1, 2, 13, 14):
            px[64 + x, 16 + y] = PAL["b4"]

    # (5,1) wooden bridge vertical
    fill_tile(5, 1, PAL["w2"])
    for y in range(16):
        for x in range(2, 14):
            c = PAL["b3"] if y % 4 == 0 else (PAL["b1"] if y % 4 == 1 else PAL["b2"])
            if x in (2, 13):
                c = PAL["b4"]
            px[80 + x, 16 + y] = c

    # (6,1) wooden fence horizontal
    fill_tile(6, 1, PAL["g2"])
    for x in range(16):
        for y in (6, 7, 10, 11):
            px[96 + x, 16 + y] = PAL["b2"] if y in (6, 10) else PAL["b3"]
    for x in (2, 3, 12, 13):
        for y in range(3, 14):
            px[96 + x, 16 + y] = PAL["b1"] if x in (2, 12) and y < 12 else PAL["b4"]

    # (7,1) flowerbed / farm soil
    fill_tile(7, 1, PAL["b3"])
    for y in range(1, 15):
        for x in range(1, 15):
            px[112 + x, 16 + y] = PAL["b4"] if y % 3 == 0 else PAL["b3"]
    speckle(7, 1, [(3, 4), (7, 4), (11, 4), (3, 10), (7, 10), (11, 10)], PAL["b2"])

    # Row 2: Animated Water (3 frames) + Shoreline edges
    for f in range(3):
        fill_tile(f, 2, PAL["w2"])
        shift = f * 2
        for y in (3, 9, 14):
            for x in range(4):
                px[f * 16 + (x + shift + (y // 2)) % 16, 32 + y] = PAL["w1"]
        for y in (6, 12):
            for x in range(3):
                px[f * 16 + (x + shift + y) % 16, 32 + y] = PAL["w3"]

    # (3,2) deep water
    fill_tile(3, 2, PAL["w3"])
    speckle(3, 2, [(2, 4), (3, 4), (10, 11), (11, 11)], PAL["w2"])
    speckle(3, 2, [(6, 8), (13, 2), (1, 14)], PAL["w4"])

    # (4,2) water shore top (grass on top)
    fill_tile(4, 2, PAL["w2"])
    for x in range(16):
        px[64 + x, 32] = PAL["g2"]
        px[64 + x, 33] = PAL["g3"]
        px[64 + x, 34] = PAL["b2"]
        px[64 + x, 35] = PAL["w1"] if x % 3 != 0 else PAL["w2"]

    # (5,2) water shore bottom
    fill_tile(5, 2, PAL["w2"])
    for x in range(16):
        px[80 + x, 47] = PAL["g2"]
        px[80 + x, 46] = PAL["g3"]
        px[80 + x, 45] = PAL["b2"]
        px[80 + x, 44] = PAL["w1"] if x % 3 == 0 else PAL["w2"]

    # (6,2) water shore left
    fill_tile(6, 2, PAL["w2"])
    for y in range(16):
        px[96, 32 + y] = PAL["g2"]
        px[97, 32 + y] = PAL["g3"]
        px[98, 32 + y] = PAL["b2"]
        px[99, 32 + y] = PAL["w1"] if y % 3 != 1 else PAL["w2"]

    # (7,2) water shore right
    fill_tile(7, 2, PAL["w2"])
    for y in range(16):
        px[127, 32 + y] = PAL["g2"]
        px[126, 32 + y] = PAL["g3"]
        px[125, 32 + y] = PAL["b2"]
        px[124, 32 + y] = PAL["w1"] if y % 3 == 0 else PAL["w2"]

    # Row 3: Cliff, rock wall, cave entrance, dark grass, planks
    # (0,3) forest dark grass
    fill_tile(0, 3, PAL["g3"])
    speckle(0, 3, [(3, 2), (9, 7), (13, 12), (4, 13)], PAL["g2"])
    speckle(0, 3, [(2, 8), (11, 3), (7, 14)], PAL["g4"])

    # (1,3) cliff top grass lip
    fill_tile(1, 3, PAL["g2"])
    for y in range(11, 16):
        for x in range(16):
            px[16 + x, 48 + y] = PAL["b3"] if y in (11, 12) else PAL["b4"]
    for x in range(16):
        px[16 + x, 48 + 10] = PAL["g3"]

    # (2,3) cliff face rock
    fill_tile(2, 3, PAL["b3"])
    for y in range(16):
        for x in range(16):
            if (x + y * 3) % 11 == 0 or y in (0, 8):
                px[32 + x, 48 + y] = PAL["b4"]
            elif (x + y) % 7 == 0:
                px[32 + x, 48 + y] = PAL["b2"]

    # (3,3) cave entrance
    fill_tile(3, 3, PAL["b3"])
    for y in range(16):
        for x in range(16):
            if 3 <= x <= 12 and y >= 4 and ((x - 7.5) ** 2 / 24 + (y - 9) ** 2 / 30) <= 1.0:
                px[48 + x, 48 + y] = PAL["K"]
            elif 2 <= x <= 13 and y >= 3 and ((x - 7.5) ** 2 / 32 + (y - 9) ** 2 / 38) <= 1.0:
                px[48 + x, 48 + y] = PAL["d3"]
            elif y % 5 == 0 or (x + y * 2) % 9 == 0:
                px[48 + x, 48 + y] = PAL["b4"]

    # (4,3) wooden interior floor
    fill_tile(4, 3, PAL["b2"])
    for y in range(16):
        for x in range(16):
            if y % 4 == 0:
                px[64 + x, 48 + y] = PAL["b3"]
            elif x == (8 if (y // 4) % 2 == 0 else 3):
                px[64 + x, 48 + y] = PAL["b3"]
            elif y % 4 == 1:
                px[64 + x, 48 + y] = PAL["b1"]

    # (5,3) stone wall (village)
    fill_tile(5, 3, PAL["G"])
    for y in range(16):
        for x in range(16):
            if y % 5 == 0 or (x + (y // 5) * 4) % 8 == 0:
                px[80 + x, 48 + y] = PAL["D"]
            elif y % 5 == 1:
                px[80 + x, 48 + y] = PAL["L"]

    # (6,3) red carpet
    fill_tile(6, 3, PAL["r2"])
    for x in range(16):
        px[96 + x, 48] = PAL["y2"]
        px[96 + x, 63] = PAL["y2"]
    for y in range(1, 15):
        px[96 + 1, 48 + y] = PAL["r3"]
        px[96 + 14, 48 + y] = PAL["r3"]

    # (7,3) stepping stone on grass
    fill_tile(7, 3, PAL["g2"])
    for y in range(4, 13):
        for x in range(3, 13):
            if (x - 7.5) ** 2 / 22 + (y - 8) ** 2 / 18 <= 1.0:
                px[112 + x, 48 + y] = PAL["L"] if y < 7 else (PAL["G"] if y < 11 else PAL["D"])

    out = ROOT / "2d/tilesets/ts_overworld_16x16.png"
    ensure_dir(out)
    img.save(out)


# ---------------------------------------------------------------------------
# 2. DUNGEON TILESET (8 cols x 4 rows, 16x16 = 128x64)
# ---------------------------------------------------------------------------
def build_dungeon_tileset():
    img = make_canvas(128, 64)
    px = img.load()

    def fill_tile(tx, ty, col):
        for y in range(16):
            for x in range(16):
                px[tx * 16 + x, ty * 16 + y] = col

    # Row 0: Stone floors
    for col_i in range(4):
        fill_tile(col_i, 0, PAL["d2"])
        for i in range(16):
            px[col_i * 16 + i, 0] = PAL["d3"]
            px[col_i * 16, i] = PAL["d3"]
            px[col_i * 16 + i, 1] = PAL["d1"] if col_i % 2 == 0 else PAL["d2"]
    # Cracks on (1,0)
    for x, y in [(4, 5), (5, 6), (6, 7), (7, 7), (8, 8), (11, 10), (12, 11)]:
        px[16 + x, y] = PAL["d4"]
    # Moss on (2,0)
    for x, y in [(1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (12, 13), (13, 13), (13, 14)]:
        px[32 + x, y] = PAL["g3"]
    px[32 + 2, 1] = PAL["g2"]
    # Ornate diamond tile on (3,0)
    for y in range(4, 12):
        for x in range(4, 12):
            if abs(x - 7.5) + abs(y - 7.5) <= 4:
                px[48 + x, y] = PAL["d1"]
            if abs(x - 7.5) + abs(y - 7.5) <= 2:
                px[48 + x, y] = PAL["d3"]

    # (4,0) pressure plate
    fill_tile(4, 0, PAL["d2"])
    for y in range(3, 13):
        for x in range(3, 13):
            px[64 + x, y] = PAL["d1"] if y == 3 or x == 3 else PAL["d3"]
    for y in range(5, 11):
        for x in range(5, 11):
            px[64 + x, y] = PAL["y3"]

    # (5,0) stairs down
    fill_tile(5, 0, PAL["d4"])
    for step in range(4):
        sy = step * 3 + 2
        for x in range(2, 14):
            px[80 + x, sy] = PAL["d1"] if step < 2 else PAL["d3"]
            px[80 + x, sy + 1] = PAL["d2"] if step < 2 else PAL["d4"]
            px[80 + x, sy + 2] = PAL["d4"]

    # (6,0) stairs up
    fill_tile(6, 0, PAL["d2"])
    for step in range(4):
        sy = step * 3 + 2
        for x in range(2, 14):
            px[96 + x, sy] = PAL["W"] if step == 0 else PAL["d1"]
            px[96 + x, sy + 1] = PAL["d2"]
            px[96 + x, sy + 2] = PAL["d3"]

    # (7,0) pit / abyss
    fill_tile(7, 0, PAL["K"])
    for x in range(16):
        px[112 + x, 0] = PAL["d3"]
        px[112 + x, 1] = PAL["d4"]

    # Row 1: Brick Walls
    # (0,1) wall top
    fill_tile(0, 1, PAL["d4"])
    for x in range(16):
        px[x, 16 + 15] = PAL["d2"]
        px[x, 16 + 14] = PAL["d3"]

    # (1,1) brick wall front face
    fill_tile(1, 1, PAL["d3"])
    for y in range(16):
        for x in range(16):
            if y % 4 == 0 or (x + (y // 4) * 4) % 8 == 0:
                px[16 + x, 16 + y] = PAL["d4"]
            elif y % 4 == 1:
                px[16 + x, 16 + y] = PAL["d2"]

    # (2,1) wall front with torch bracket
    fill_tile(2, 1, PAL["d3"])
    for y in range(16):
        for x in range(16):
            if y % 4 == 0 or (x + (y // 4) * 4) % 8 == 0:
                px[32 + x, 16 + y] = PAL["d4"]
            elif y % 4 == 1:
                px[32 + x, 16 + y] = PAL["d2"]
    for y in range(7, 13):
        px[32 + 7, 16 + y] = PAL["b3"]
        px[32 + 8, 16 + y] = PAL["b4"]
    px[32 + 7, 16 + 5] = PAL["y1"]
    px[32 + 8, 16 + 5] = PAL["y2"]
    px[32 + 7, 16 + 6] = PAL["y2"]
    px[32 + 8, 16 + 6] = PAL["y4"]
    px[32 + 7, 16 + 4] = PAL["y4"]

    # (3,1) locked wooden door
    fill_tile(3, 1, PAL["d3"])
    for y in range(2, 16):
        for x in range(2, 14):
            c = PAL["b4"] if x in (2, 13) or y == 2 else (PAL["b3"] if x % 3 == 0 else PAL["b2"])
            px[48 + x, 16 + y] = c
    px[48 + 7, 16 + 9] = PAL["y2"]
    px[48 + 8, 16 + 9] = PAL["y2"]
    px[48 + 7, 16 + 10] = PAL["y3"]
    px[48 + 8, 16 + 10] = PAL["K"]

    # (4,1) open archway
    fill_tile(4, 1, PAL["d3"])
    for y in range(3, 16):
        for x in range(3, 13):
            px[64 + x, 16 + y] = PAL["K"]
    for x in range(2, 14):
        px[64 + x, 16 + 2] = PAL["d1"]
    for y in range(2, 16):
        px[64 + 2, 16 + y] = PAL["d1"]
        px[64 + 13, 16 + y] = PAL["d1"]

    # (5,1) stone pillar
    fill_tile(5, 1, PAL["d2"])
    for y in range(1, 15):
        for x in range(3, 13):
            px[80 + x, 16 + y] = PAL["d1"] if x in (4, 5) else (PAL["d3"] if x >= 10 else PAL["d2"])
    for x in range(2, 14):
        px[80 + x, 16 + 1] = PAL["L"]
        px[80 + x, 16 + 14] = PAL["d4"]

    # (6,1) barred grate / gate
    fill_tile(6, 1, PAL["K"])
    for x in range(1, 16, 3):
        for y in range(16):
            px[96 + x, 16 + y] = PAL["L"]
            px[96 + x + 1, 16 + y] = PAL["D"]
    for y in (4, 11):
        for x in range(16):
            px[96 + x, 16 + y] = PAL["G"]

    # (7,1) royal carpet dungeon
    fill_tile(7, 1, PAL["r3"])
    for x in range(16):
        px[112 + x, 16 + 1] = PAL["y2"]
        px[112 + x, 16 + 14] = PAL["y2"]
    for y in range(3, 13):
        for x in range(3, 13):
            px[112 + x, 16 + y] = PAL["r2"]

    # Row 2: Lava (2 frames), spike traps (down/up), cracked wall, bookshelf, altar, dark void
    for f in range(2):
        fill_tile(f, 2, PAL["r3"])
        for y in range(16):
            for x in range(16):
                v = (x + f * 3 + y * 2) % 9
                if v == 0:
                    px[f * 16 + x, 32 + y] = PAL["y1"]
                elif v in (1, 2):
                    px[f * 16 + x, 32 + y] = PAL["y4"]
                elif v == 3:
                    px[f * 16 + x, 32 + y] = PAL["r2"]

    # (2,2) spike trap down
    fill_tile(2, 2, PAL["d2"])
    for sx, sy in [(3, 3), (10, 3), (3, 10), (10, 10)]:
        for dy in range(3):
            for dx in range(3):
                px[32 + sx + dx, 32 + sy + dy] = PAL["d4"]
        px[32 + sx + 1, 32 + sy + 1] = PAL["G"]

    # (3,2) spike trap up
    fill_tile(3, 2, PAL["d2"])
    for sx, sy in [(3, 3), (10, 3), (3, 10), (10, 10)]:
        px[48 + sx + 1, 32 + sy - 1] = PAL["W"]
        px[48 + sx + 1, 32 + sy] = PAL["L"]
        px[48 + sx, 32 + sy + 1] = PAL["L"]
        px[48 + sx + 1, 32 + sy + 1] = PAL["G"]
        px[48 + sx + 2, 32 + sy + 1] = PAL["D"]
        px[48 + sx, 32 + sy + 2] = PAL["D"]
        px[48 + sx + 1, 32 + sy + 2] = PAL["S"]
        px[48 + sx + 2, 32 + sy + 2] = PAL["K"]

    # (4,2) cracked secret wall
    fill_tile(4, 2, PAL["d3"])
    for x, y in [(7, 2), (7, 3), (8, 4), (7, 5), (6, 6), (7, 7), (8, 8), (8, 9), (7, 10), (6, 11), (7, 12)]:
        px[64 + x, 32 + y] = PAL["K"]
    for x, y in [(9, 6), (10, 6), (5, 9), (4, 10)]:
        px[64 + x, 32 + y] = PAL["d4"]

    # (5,2) bookshelf
    fill_tile(5, 2, PAL["b4"])
    book_cols = [PAL["r2"], PAL["w2"], PAL["g2"], PAL["y2"], PAL["p2"], PAL["b1"]]
    for shelf_y in (2, 7, 12):
        for bx in range(2, 14):
            px[80 + bx, 32 + shelf_y + 2] = PAL["b3"]
            c = book_cols[(bx + shelf_y) % len(book_cols)]
            if bx % 4 != 0:
                px[80 + bx, 32 + shelf_y] = c
                px[80 + bx, 32 + shelf_y + 1] = c

    # (6,2) glowing rune altar tile
    fill_tile(6, 2, PAL["d2"])
    for y in range(2, 14):
        for x in range(2, 14):
            if abs(x - 7.5) + abs(y - 7.5) in (5, 6):
                px[96 + x, 32 + y] = PAL["p1"]
            elif abs(x - 7.5) + abs(y - 7.5) <= 2:
                px[96 + x, 32 + y] = PAL["w1"]

    # (7,2) pure shadow
    fill_tile(7, 2, PAL["d4"])

    # Row 3: Wall corners & decorative floor edges
    for i in range(8):
        fill_tile(i, 3, PAL["d3"] if i < 4 else PAL["d2"])
        for t in range(16):
            if i == 0:  # top-left corner
                px[t, 48] = PAL["d4"]
                px[0, 48 + t] = PAL["d4"]
            elif i == 1:  # top-right corner
                px[16 + t, 48] = PAL["d4"]
                px[31, 48 + t] = PAL["d4"]
            elif i == 2:  # bottom-left corner
                px[32 + t, 63] = PAL["d4"]
                px[32, 48 + t] = PAL["d4"]
            elif i == 3:  # bottom-right corner
                px[48 + t, 63] = PAL["d4"]
                px[63, 48 + t] = PAL["d4"]
            else:
                if t % 4 == 0:
                    px[i * 16 + t, 48 + (i % 4) * 3] = PAL["d1"]

    out = ROOT / "2d/tilesets/ts_dungeon_16x16.png"
    ensure_dir(out)
    img.save(out)


# ---------------------------------------------------------------------------
# 3. PROPS TILESET (8 cols x 2 rows, 16x16 = 128x32 transparent)
# ---------------------------------------------------------------------------
PROPS_ART = {
    (0, 0): [  # bush
        "................",
        "......KKKK......",
        "....KKhhggKK....",
        "...KhhggggggK...",
        "..KhhggfgggggK..",
        "..KggggfgfgggK..",
        ".KgggggggggfggK.",
        ".KggfgggggggggK.",
        ".KgggfgggfggggK.",
        "..KggggggggggK..",
        "..KffgfggfgffK..",
        "...KKffffffKK...",
        ".....KKKKKK.....",
        "................",
        "................",
        "................",
    ],
    (1, 0): [  # rock
        "................",
        "................",
        "................",
        ".....KKKKKK.....",
        "...KKLLLLLLKK...",
        "..KLLWWWWGGGGK..",
        "..KLGGGGGGDDDK..",
        ".KGGGGGGGDDDDDK.",
        ".KGGGGGDDDDDDDK.",
        ".KDDDDDDDDSSSSK.",
        "..KKDDDDSSSSKK..",
        "....KKKKKKKK....",
        "................",
        "................",
        "................",
        "................",
    ],
    (2, 0): [  # wooden sign
        "................",
        "..KKKKKKKKKKKK..",
        ".KaaaaaaaaaaaaK.",
        ".KabbbbbbbbbbbK.",
        ".KbKKKbKKbKKKbK.",
        ".KbbbbbbbbbbbbK.",
        ".KbKKKKbKKKKbbK.",
        ".KnnnnnnnnnnnnK.",
        "..KKKKKKKKKKKK..",
        "......KnnK......",
        "......KnmK......",
        "......KnmK......",
        "......KmmK......",
        "......KKKK......",
        "................",
        "................",
    ],
    (3, 0): [  # barrel
        "................",
        "....KKKKKKKK....",
        "...KbbbbbbbbK...",
        "..KDDDDDDDDDDK..",
        "..KbbnbnbbnbbK..",
        "..KbbnbnbbnbbK..",
        "..KGGDDDDDDGGK..",
        "..KbbnbnbbnbbK..",
        "..KbbnbnbbnbbK..",
        "..KDDDDDDDDDDK..",
        "..KmmnbnbbnmmK..",
        "...KmmmmmmmmK...",
        "....KKKKKKKK....",
        "................",
        "................",
        "................",
    ],
    (4, 0): [  # crate
        "................",
        "..KKKKKKKKKKKK..",
        ".KaaaaaaaaaaaaK.",
        ".KaKKbbbbbbKKaK.",
        ".KabKbnnnnKbbaK.",
        ".KabbKbnnKbbbaK.",
        ".KbbbKbbbbKbbbK.",
        ".KbbbKbbnbKbbbK.",
        ".KbbbKbnnKbnnnK.",
        ".KbbKbnnnnKbnnK.",
        ".KbKnnnnnnnnKnK.",
        ".KmmmmmmmmmmmmK.",
        "..KKKKKKKKKKKK..",
        "................",
        "................",
        "................",
    ],
    (5, 0): [  # chest closed
        "................",
        "................",
        "................",
        "..KKKKKKKKKKKK..",
        ".KyyaaaaaaayyK..",
        ".KybbbbbbbbyyK..",
        ".KOOOOOOOOOOOK..",
        ".KyyyyyyyyyyyK..",
        ".KnnnKyyyKnnnK..",
        ".KnnnKyyOKnnnK..",
        ".KnnnKOOOKnnnK..",
        ".KmmmmmmmmmmmK..",
        "..KKKKKKKKKKK...",
        "................",
        "................",
        "................",
    ],
    (6, 0): [  # chest open
        "................",
        "..KKKKKKKKKKKK..",
        ".KmmmmmmmmmmmK..",
        ".KmmmYYYYYmmmK..",
        ".KmmKyyyyyKmmK..",
        ".KKKKKKKKKKKKK..",
        ".KyyyyyyyyyyyK..",
        ".KnnnKYYYKnnnK..",
        ".KnnnKyyOKnnnK..",
        ".KnnnKOOOKnnnK..",
        ".KmmmmmmmmmmmK..",
        "..KKKKKKKKKKK...",
        "................",
        "................",
        "................",
        "................",
    ],
    (7, 0): [  # clay pot/vase
        "................",
        "................",
        ".....KKKKKK.....",
        "....KaaaaaaK....",
        ".....KbbbbK.....",
        "....KbbnnbbK....",
        "...KbbnnnnbbK...",
        "...KbnnnnnnbK...",
        "...KbnnnnnnbK...",
        "...KnnnmmnnnK...",
        "....KmmmmmmK....",
        ".....KKKKKK.....",
        "................",
        "................",
        "................",
        "................",
    ],
    (0, 1): [  # campfire frame 1
        "................",
        ".......o........",
        "......oyo.......",
        ".....oyYyo......",
        "....royYyor.....",
        "....roYYyor.....",
        "....KroyyorK....",
        "...KbroooorbK...",
        "..KbKrmmrmmKbK..",
        "..KmmKDDDDKmmK..",
        "...KKmmmmmmKK...",
        ".....KKKKKK.....",
        "................",
        "................",
        "................",
        "................",
    ],
    (1, 1): [  # campfire frame 2
        "................",
        "........o.......",
        "......ooyo......",
        ".....royYyo.....",
        "....roYYYYor....",
        "....royyyyor....",
        "....KroyyorK....",
        "...KbroooorbK...",
        "..KbKrmmrmmKbK..",
        "..KmmKDDDDKmmK..",
        "...KKmmmmmmKK...",
        ".....KKKKKK.....",
        "................",
        "................",
        "................",
        "................",
    ],
    (2, 1): [  # well
        "................",
        "...KKKKKKKKKK...",
        "..KrrrrrqqrrrK..",
        ".KttttttttttttK.",
        "..KKn......nKK..",
        "...Kn..KK..nK...",
        "...Kn.KwwK.nK...",
        "...KKKKKKKKKK...",
        "..KLLGGGGGGDDK..",
        "..KGGwwwwwwDDK..",
        "..KGGDDDDDDDDK..",
        "..KDDDDDDSSSSK..",
        "...KKKKKKKKKK...",
        "................",
        "................",
        "................",
    ],
    (3, 1): [  # gravestone
        "................",
        "................",
        ".....KKKKKK.....",
        "....KLLLLLLK....",
        "...KLWWWWGGGK...",
        "...KLGGGGGGGK...",
        "...KLGKKKGGGK...",
        "...KLGGKGGGGK...",
        "...KLGGKGGGGK...",
        "...KGGGGDDDGK...",
        "...KDDDDDDDDK...",
        "..KKggggggggKK..",
        "..KKKKKKKKKKKK..",
        "................",
        "................",
        "................",
    ],
    (4, 1): [  # red mushroom
        "................",
        "................",
        ".....KKKKKK.....",
        "...KKrrrrrrKK...",
        "..KrrWWrrWWrrK..",
        "..KrrrrrrrrrrK..",
        ".KrrWWrrrrWrrrK.",
        ".KttttttttttttK.",
        "..KKKKKKKKKKKK..",
        ".....KWWLLK.....",
        ".....KWWLLK.....",
        ".....KLLGGK.....",
        "......KKKK......",
        "................",
        "................",
        "................",
    ],
    (5, 1): [  # crystal cluster
        "................",
        ".......KK.......",
        "......KPPK......",
        ".....KPWWPK.....",
        "....KPPppPPK....",
        "..KKKppPppKKK...",
        ".KPPKppppppKPK..",
        ".KPpKppQQppKpK..",
        ".KpQKQQQQQQQpK..",
        "..KKKKQQQQKKK...",
        "......KKKK......",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    (6, 1): [  # standing torch frame 1
        "................",
        ".......y........",
        "......yYy.......",
        ".....oyYyo......",
        ".....rooor......",
        "......KKK.......",
        "......KbK.......",
        "......KnK.......",
        "......KnK.......",
        "......KnK.......",
        "......KmK.......",
        "......KmK.......",
        ".....KDDDK......",
        "......KKK.......",
        "................",
        "................",
    ],
    (7, 1): [  # standing torch frame 2
        "................",
        "........y.......",
        "......oyYo......",
        ".....royYyr.....",
        ".....rooor......",
        "......KKK.......",
        "......KbK.......",
        "......KnK.......",
        "......KnK.......",
        "......KnK.......",
        "......KmK.......",
        "......KmK.......",
        ".....KDDDK......",
        "......KKK.......",
        "................",
        "................",
    ],
}


def build_props_tileset():
    img = make_canvas(128, 32)
    for (tx, ty), rows in PROPS_ART.items():
        draw_grid(img, tx * 16, ty * 16, rows, LEG)
    out = ROOT / "2d/tilesets/ts_props_16x16.png"
    ensure_dir(out)
    img.save(out)


# ---------------------------------------------------------------------------
# 4. STANDALONE 32x32 TREES & 48x48 COTTAGE
# ---------------------------------------------------------------------------
def build_environment_sprites():
    # Oak Tree 32x32
    oak = make_canvas(32, 32)
    d = ImageDraw.Draw(oak)
    # Shadow
    d.ellipse([6, 25, 25, 30], fill=(0, 0, 0, 90))
    # Trunk
    d.rectangle([13, 18, 18, 27], fill=PAL["b3"], outline=PAL["K"])
    d.rectangle([14, 19, 15, 26], fill=PAL["b2"])
    # Foliage layers
    for cx, cy, rx, ry, col in [
        (16, 12, 12, 9, PAL["K"]),
        (16, 12, 11, 8, PAL["g3"]),
        (10, 14, 7, 5, PAL["g3"]),
        (22, 14, 7, 5, PAL["g3"]),
        (16, 10, 10, 7, PAL["g2"]),
        (11, 12, 5, 4, PAL["g2"]),
        (21, 12, 5, 4, PAL["g2"]),
        (14, 8, 6, 4, PAL["g1"]),
        (19, 9, 4, 3, PAL["g1"]),
    ]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    # Cute apples/highlights
    for ax, ay in [(10, 13), (20, 11), (16, 15)]:
        oak.putpixel((ax, ay), PAL["r2"])
        oak.putpixel((ax, ay - 1), PAL["r1"])
    out = ROOT / "2d/sprites/spr_tree_oak_32x32.png"
    ensure_dir(out)
    oak.save(out)

    # Pine Tree 32x32
    pine = make_canvas(32, 32)
    d = ImageDraw.Draw(pine)
    d.ellipse([7, 25, 24, 30], fill=(0, 0, 0, 90))
    d.rectangle([14, 21, 17, 27], fill=PAL["b3"], outline=PAL["K"])
    tiers = [
        ([(16, 2), (24, 12), (8, 12)], PAL["g3"]),
        ([(16, 7), (26, 18), (6, 18)], PAL["g3"]),
        ([(16, 12), (28, 23), (4, 23)], PAL["g4"]),
    ]
    for poly, col in tiers:
        d.polygon(poly, fill=col, outline=PAL["K"])
    for poly, col in [
        ([(16, 3), (22, 11), (10, 11)], PAL["g2"]),
        ([(16, 8), (23, 17), (9, 17)], PAL["g2"]),
        ([(16, 13), (25, 21), (7, 21)], PAL["g3"]),
        ([(16, 4), (19, 9), (13, 9)], PAL["g1"]),
    ]:
        d.polygon(poly, fill=col)
    pine.save(ROOT / "2d/sprites/spr_tree_pine_32x32.png")

    # Cozy Cottage 48x48
    house = make_canvas(48, 48)
    d = ImageDraw.Draw(house)
    d.ellipse([4, 40, 44, 46], fill=(0, 0, 0, 90))
    # Walls
    d.rectangle([8, 22, 40, 42], fill=PAL["b1"], outline=PAL["K"])
    d.rectangle([8, 36, 40, 42], fill=PAL["G"], outline=PAL["K"])
    # Timber beams
    for bx in (8, 23, 39):
        d.rectangle([bx, 22, bx + 1, 41], fill=PAL["b3"])
    # Door
    d.rectangle([20, 31, 28, 42], fill=PAL["b3"], outline=PAL["K"])
    d.rectangle([22, 33, 26, 41], fill=PAL["b2"])
    house.putpixel((26, 37), PAL["y2"])
    # Windows
    for wx in (11, 31):
        d.rectangle([wx, 27, wx + 6, 33], fill=PAL["w2"], outline=PAL["b4"])
        d.line([wx + 3, 27, wx + 3, 33], fill=PAL["b4"])
        d.line([wx, 30, wx + 6, 30], fill=PAL["b4"])
        house.putpixel((wx + 1, 28), PAL["y1"])
    # Chimney
    d.rectangle([32, 6, 37, 17], fill=PAL["D"], outline=PAL["K"])
    d.rectangle([31, 5, 38, 7], fill=PAL["G"], outline=PAL["K"])
    # Roof
    d.polygon([(24, 5), (45, 23), (3, 23)], fill=PAL["r2"], outline=PAL["K"])
    d.polygon([(24, 7), (41, 22), (7, 22)], fill=PAL["r2"])
    for ry in range(10, 22, 4):
        d.line([24 - (ry - 6) * 1.4, ry, 24 + (ry - 6) * 1.4, ry], fill=PAL["r3"])
    d.line([24, 6, 4, 22], fill=PAL["r1"])
    house.save(ROOT / "2d/sprites/spr_house_48x48.png")


# ---------------------------------------------------------------------------
# 5. CHARACTER & ENEMY SPRITE SHEETS
# ---------------------------------------------------------------------------
def build_hero_sheet():
    # 4 cols (idle, walk1, idle2, walk2) x 4 rows (down, up, left, right)
    img = make_canvas(64, 64)

    def draw_hero(col_i, row_i, step):
        ox, oy = col_i * 16, row_i * 16
        bob = 1 if step in (1, 3) else 0
        # shadow
        for x in range(5, 11):
            img.putpixel((ox + x, oy + 14), (0, 0, 0, 90))
        d = ImageDraw.Draw(img)
        # tunic / body
        d.rectangle([ox + 5, oy + 8 - bob, ox + 10, oy + 12 - bob], fill=PAL["g2"], outline=PAL["K"])
        # belt
        d.line([ox + 6, oy + 11 - bob, ox + 9, oy + 11 - bob], fill=PAL["b3"])
        img.putpixel((ox + 7, oy + 11 - bob), PAL["y2"])
        # head
        d.rectangle([ox + 4, oy + 2 - bob, ox + 11, oy + 8 - bob], fill=PAL["s1"], outline=PAL["K"])
        # hair / cap
        if row_i == 1:  # facing up
            d.rectangle([ox + 4, oy + 2 - bob, ox + 11, oy + 7 - bob], fill=PAL["b3"], outline=PAL["K"])
            d.line([ox + 5, oy + 3 - bob, ox + 10, oy + 3 - bob], fill=PAL["b2"])
        else:
            d.rectangle([ox + 4, oy + 1 - bob, ox + 11, oy + 4 - bob], fill=PAL["b3"], outline=PAL["K"])
            d.line([ox + 5, oy + 2 - bob, ox + 10, oy + 2 - bob], fill=PAL["b2"])
            if row_i == 0:  # down
                img.putpixel((ox + 6, oy + 6 - bob), PAL["K"])
                img.putpixel((ox + 9, oy + 6 - bob), PAL["K"])
                img.putpixel((ox + 5, oy + 7 - bob), PAL["r1"])
                img.putpixel((ox + 10, oy + 7 - bob), PAL["r1"])
            elif row_i == 2:  # left
                img.putpixel((ox + 5, oy + 6 - bob), PAL["K"])
                d.rectangle([ox + 9, oy + 3 - bob, ox + 11, oy + 6 - bob], fill=PAL["b3"])
            elif row_i == 3:  # right
                img.putpixel((ox + 10, oy + 6 - bob), PAL["K"])
                d.rectangle([ox + 4, oy + 3 - bob, ox + 6, oy + 6 - bob], fill=PAL["b3"])
        # cape/scarf accent
        d.line([ox + 5, oy + 8 - bob, ox + 10, oy + 8 - bob], fill=PAL["r2"])
        # boots
        l_off = 1 if step == 1 else 0
        r_off = 1 if step == 3 else 0
        d.rectangle([ox + 5, oy + 13 - l_off, ox + 6, oy + 14 - l_off], fill=PAL["b4"], outline=PAL["K"])
        d.rectangle([ox + 9, oy + 13 - r_off, ox + 10, oy + 14 - r_off], fill=PAL["b4"], outline=PAL["K"])
        # shield / sword hint on sides
        if row_i == 0:
            d.rectangle([ox + 3, oy + 9 - bob, ox + 4, oy + 11 - bob], fill=PAL["w2"], outline=PAL["K"])
            d.rectangle([ox + 11, oy + 8 - bob, ox + 12, oy + 11 - bob], fill=PAL["L"], outline=PAL["K"])
        elif row_i == 2:
            d.rectangle([ox + 7, oy + 9 - bob, ox + 9, oy + 12 - bob], fill=PAL["w2"], outline=PAL["K"])
        elif row_i == 3:
            d.rectangle([ox + 6, oy + 9 - bob, ox + 8, oy + 12 - bob], fill=PAL["w2"], outline=PAL["K"])

    for r in range(4):
        for c in range(4):
            draw_hero(c, r, c)

    out = ROOT / "2d/sprites/spr_hero_sheet.png"
    ensure_dir(out)
    img.save(out)


def build_hero_attack_sheet():
    # 4 cols (down, up, left, right) x 2 frames (windup, slash)
    img = make_canvas(64, 32)
    d = ImageDraw.Draw(img)
    for col_i in range(4):
        for f in range(2):
            ox, oy = col_i * 16, f * 16
            # shadow
            for x in range(5, 11):
                img.putpixel((ox + x, oy + 14), (0, 0, 0, 90))
            d.rectangle([ox + 5, oy + 8, ox + 10, oy + 12], fill=PAL["g2"], outline=PAL["K"])
            d.rectangle([ox + 4, oy + 2, ox + 11, oy + 8], fill=PAL["s1"], outline=PAL["K"])
            d.rectangle([ox + 4, oy + 1, ox + 11, oy + 4], fill=PAL["b3"], outline=PAL["K"])
            if col_i != 1:
                if col_i == 0:
                    img.putpixel((ox + 6, oy + 6), PAL["K"])
                    img.putpixel((ox + 9, oy + 6), PAL["K"])
                elif col_i == 2:
                    img.putpixel((ox + 5, oy + 6), PAL["K"])
                else:
                    img.putpixel((ox + 10, oy + 6), PAL["K"])
            d.line([ox + 5, oy + 8, ox + 10, oy + 8], fill=PAL["r2"])
            d.rectangle([ox + 5, oy + 13, ox + 6, oy + 14], fill=PAL["b4"], outline=PAL["K"])
            d.rectangle([ox + 9, oy + 13, ox + 10, oy + 14], fill=PAL["b4"], outline=PAL["K"])
            # sword
            if col_i == 0:  # down
                if f == 0:
                    d.line([ox + 12, oy + 5, ox + 14, oy + 10], fill=PAL["W"], width=2)
                else:
                    d.rectangle([ox + 7, oy + 12, ox + 8, oy + 15], fill=PAL["W"], outline=PAL["K"])
                    d.arc([ox + 2, oy + 9, ox + 13, oy + 15], 0, 180, fill=PAL["y1"])
            elif col_i == 1:  # up
                if f == 0:
                    d.line([ox + 2, oy + 5, ox + 4, oy + 9], fill=PAL["W"], width=2)
                else:
                    d.rectangle([ox + 7, oy + 0, ox + 8, oy + 3], fill=PAL["W"], outline=PAL["K"])
                    d.arc([ox + 2, oy + 0, ox + 13, oy + 6], 180, 360, fill=PAL["y1"])
            elif col_i == 2:  # left
                if f == 0:
                    d.line([ox + 6, oy + 2, ox + 2, oy + 6], fill=PAL["W"], width=2)
                else:
                    d.rectangle([ox + 0, oy + 9, ox + 4, oy + 10], fill=PAL["W"], outline=PAL["K"])
                    d.arc([ox + 0, oy + 4, ox + 6, oy + 14], 90, 270, fill=PAL["y1"])
            else:  # right
                if f == 0:
                    d.line([ox + 10, oy + 2, ox + 14, oy + 6], fill=PAL["W"], width=2)
                else:
                    d.rectangle([ox + 11, oy + 9, ox + 15, oy + 10], fill=PAL["W"], outline=PAL["K"])
                    d.arc([ox + 9, oy + 4, ox + 15, oy + 14], 270, 90, fill=PAL["y1"])
    img.save(ROOT / "2d/sprites/spr_hero_attack_sheet.png")


def build_enemy_and_npc_sheets():
    # Slime (4 frames x 16x16)
    slime = make_canvas(64, 16)
    d = ImageDraw.Draw(slime)
    squish = [(0, 0), (1, -1), (0, 2), (-1, 1)]
    for i, (dx, dy) in enumerate(squish):
        ox = i * 16
        d.ellipse([ox + 3, 12, ox + 12, 15], fill=(0, 0, 0, 85))
        d.ellipse([ox + 2 - dx, 5 + dy, ox + 13 + dx, 13], fill=PAL["c2"], outline=PAL["K"])
        d.ellipse([ox + 4 - dx, 6 + dy, ox + 10, 9 + dy], fill=PAL["c1"])
        slime.putpixel((ox + 5, 9 + dy // 2), PAL["K"])
        slime.putpixel((ox + 10, 9 + dy // 2), PAL["K"])
        slime.putpixel((ox + 5, 8 + dy // 2), PAL["W"])
        slime.putpixel((ox + 10, 8 + dy // 2), PAL["W"])
    slime.save(ROOT / "2d/sprites/spr_slime_sheet.png")

    # Skeleton (4 frames)
    skel = make_canvas(64, 16)
    d = ImageDraw.Draw(skel)
    for i in range(4):
        ox = i * 16
        bob = 1 if i in (1, 3) else 0
        d.ellipse([ox + 5, 13, ox + 10, 15], fill=(0, 0, 0, 85))
        # ribcage
        d.rectangle([ox + 5, 8 - bob, ox + 10, 12 - bob], fill=PAL["L"], outline=PAL["K"])
        d.line([ox + 6, 9 - bob, ox + 9, 9 - bob], fill=PAL["D"])
        d.line([ox + 6, 11 - bob, ox + 9, 11 - bob], fill=PAL["D"])
        # skull
        d.rectangle([ox + 4, 2 - bob, ox + 11, 8 - bob], fill=PAL["W"], outline=PAL["K"])
        skel.putpixel((ox + 6, 5 - bob), PAL["K"])
        skel.putpixel((ox + 9, 5 - bob), PAL["K"])
        skel.putpixel((ox + 7, 7 - bob), PAL["K"])
        # legs
        l_off = 1 if i == 1 else 0
        r_off = 1 if i == 3 else 0
        d.line([ox + 6, 12 - l_off, ox + 6, 14 - l_off], fill=PAL["W"])
        d.line([ox + 9, 12 - r_off, ox + 9, 14 - r_off], fill=PAL["W"])
        # rusty sword
        d.line([ox + 12, 6 - bob, ox + 13, 11 - bob], fill=PAL["L"])
    skel.save(ROOT / "2d/sprites/spr_skeleton_sheet.png")

    # Bat (4 frames)
    bat = make_canvas(64, 16)
    d = ImageDraw.Draw(bat)
    wing_y = [3, 6, 9, 6]
    for i, wy in enumerate(wing_y):
        ox = i * 16
        d.ellipse([ox + 5, 5, ox + 10, 10], fill=PAL["p3"], outline=PAL["K"])
        d.polygon([(ox + 5, 7), (ox + 1, wy), (ox + 3, wy + 4)], fill=PAL["p2"], outline=PAL["K"])
        d.polygon([(ox + 10, 7), (ox + 14, wy), (ox + 12, wy + 4)], fill=PAL["p2"], outline=PAL["K"])
        bat.putpixel((ox + 6, 7), PAL["r2"])
        bat.putpixel((ox + 9, 7), PAL["r2"])
        bat.putpixel((ox + 6, 4), PAL["K"])
        bat.putpixel((ox + 9, 4), PAL["K"])
    bat.save(ROOT / "2d/sprites/spr_bat_sheet.png")

    # Goblin (4 frames)
    gob = make_canvas(64, 16)
    d = ImageDraw.Draw(gob)
    for i in range(4):
        ox = i * 16
        bob = 1 if i in (1, 3) else 0
        d.ellipse([ox + 5, 13, ox + 10, 15], fill=(0, 0, 0, 85))
        d.rectangle([ox + 5, 8 - bob, ox + 10, 12 - bob], fill=PAL["b3"], outline=PAL["K"])
        # ears
        d.polygon([(ox + 4, 4 - bob), (ox + 1, 3 - bob), (ox + 4, 6 - bob)], fill=PAL["g2"], outline=PAL["K"])
        d.polygon([(ox + 11, 4 - bob), (ox + 14, 3 - bob), (ox + 11, 6 - bob)], fill=PAL["g2"], outline=PAL["K"])
        # head
        d.rectangle([ox + 4, 3 - bob, ox + 11, 8 - bob], fill=PAL["g2"], outline=PAL["K"])
        gob.putpixel((ox + 6, 5 - bob), PAL["y2"])
        gob.putpixel((ox + 9, 5 - bob), PAL["y2"])
        gob.putpixel((ox + 7, 7 - bob), PAL["W"])
        # legs
        l_off = 1 if i == 1 else 0
        r_off = 1 if i == 3 else 0
        d.rectangle([ox + 5, 13 - l_off, ox + 6, 14 - l_off], fill=PAL["b4"], outline=PAL["K"])
        d.rectangle([ox + 9, 13 - r_off, ox + 10, 14 - r_off], fill=PAL["b4"], outline=PAL["K"])
    gob.save(ROOT / "2d/sprites/spr_goblin_sheet.png")

    # NPC Elder (2 frames)
    elder = make_canvas(32, 16)
    d = ImageDraw.Draw(elder)
    for i in range(2):
        ox = i * 16
        bob = i
        d.ellipse([ox + 5, 13, ox + 10, 15], fill=(0, 0, 0, 85))
        d.rectangle([ox + 4, 8 + bob, ox + 11, 14], fill=PAL["p2"], outline=PAL["K"])
        d.rectangle([ox + 4, 2 + bob, ox + 11, 8 + bob], fill=PAL["s1"], outline=PAL["K"])
        d.rectangle([ox + 5, 6 + bob, ox + 10, 11 + bob], fill=PAL["W"])
        elder.putpixel((ox + 6, 5 + bob), PAL["K"])
        elder.putpixel((ox + 9, 5 + bob), PAL["K"])
        d.line([ox + 12, 5 + bob, ox + 12, 14], fill=PAL["b3"])
        elder.putpixel((ox + 12, 4 + bob), PAL["y2"])
    elder.save(ROOT / "2d/sprites/spr_npc_elder_sheet.png")

    # NPC Merchant (2 frames)
    merch = make_canvas(32, 16)
    d = ImageDraw.Draw(merch)
    for i in range(2):
        ox = i * 16
        bob = i
        d.ellipse([ox + 5, 13, ox + 10, 15], fill=(0, 0, 0, 85))
        d.rectangle([ox + 4, 8 + bob, ox + 11, 13], fill=PAL["b2"], outline=PAL["K"])
        d.rectangle([ox + 4, 3 + bob, ox + 11, 8 + bob], fill=PAL["s1"], outline=PAL["K"])
        # hood/hat
        d.rectangle([ox + 3, 1 + bob, ox + 12, 4 + bob], fill=PAL["r3"], outline=PAL["K"])
        d.line([ox + 5, 2 + bob, ox + 10, 2 + bob], fill=PAL["y2"])
        merch.putpixel((ox + 6, 6 + bob), PAL["K"])
        merch.putpixel((ox + 9, 6 + bob), PAL["K"])
        d.rectangle([ox + 5, 13, ox + 6, 14], fill=PAL["b4"])
        d.rectangle([ox + 9, 13, ox + 10, 14], fill=PAL["b4"])
    merch.save(ROOT / "2d/sprites/spr_npc_merchant_sheet.png")


# ---------------------------------------------------------------------------
# 6. VFX STRIPS (16x16 frames)
# ---------------------------------------------------------------------------
def build_vfx():
    # Sword slash (4 frames)
    slash = make_canvas(64, 16)
    d = ImageDraw.Draw(slash)
    for i in range(4):
        ox = i * 16
        w = 3 - (i // 2)
        a = 255 if i < 2 else (180 if i == 2 else 100)
        d.arc([ox + 2, 2, ox + 14, 14], 200 + i * 25, 360 + i * 25, fill=(255, 250, 210, a), width=w)
    slash.save(ROOT / "2d/vfx/vfx_sword_slash.png")

    # Hit spark (4 frames)
    spark = make_canvas(64, 16)
    d = ImageDraw.Draw(spark)
    for i in range(4):
        ox = i * 16
        r = 2 + i * 2
        col = (255, 250, 180, 255 - i * 45)
        d.line([ox + 8 - r, 8, ox + 8 + r, 8], fill=col)
        d.line([ox + 8, 8 - r, ox + 8, 8 + r], fill=col)
        if i < 3:
            d.ellipse([ox + 6 - i, 6 - i, ox + 10 + i, 10 + i], outline=(248, 164, 68, 220 - i * 50))
    spark.save(ROOT / "2d/vfx/vfx_hit_spark.png")

    # Explosion (5 frames)
    exp = make_canvas(80, 16)
    d = ImageDraw.Draw(exp)
    radii = [3, 6, 7, 6, 4]
    cols = [PAL["y1"], PAL["y2"], PAL["y4"], PAL["r2"], PAL["D"]]
    for i in range(5):
        ox = i * 16
        r = radii[i]
        d.ellipse([ox + 8 - r, 8 - r, ox + 8 + r, 8 + r], fill=cols[i], outline=PAL["K"] if i < 4 else PAL["S"])
        if i in (1, 2):
            d.ellipse([ox + 6, 6, ox + 10, 10], fill=PAL["y1"])
    exp.save(ROOT / "2d/vfx/vfx_explosion.png")

    # Heal sparkles (4 frames)
    heal = make_canvas(64, 16)
    d = ImageDraw.Draw(heal)
    pts = [(4, 11), (11, 10), (7, 6), (12, 4), (4, 4), (9, 8)]
    for i in range(4):
        ox = i * 16
        for idx, (px_, py_) in enumerate(pts):
            yy = (py_ - i * 2) % 14 + 1
            col = PAL["c1"] if idx % 2 == 0 else PAL["y1"]
            heal.putpixel((ox + px_, yy), col)
            if (idx + i) % 2 == 0:
                d.line([ox + px_ - 1, yy, ox + px_ + 1, yy], fill=col)
                d.line([ox + px_, yy - 1, ox + px_, yy + 1], fill=col)
    heal.save(ROOT / "2d/vfx/vfx_heal_sparkles.png")

    # Coin spin (4 frames)
    coin = make_canvas(64, 16)
    d = ImageDraw.Draw(coin)
    widths = [8, 5, 2, 5]
    for i, w in enumerate(widths):
        ox = i * 16
        d.ellipse([ox + 8 - w // 2, 3, ox + 8 + w // 2, 13], fill=PAL["y2"], outline=PAL["K"])
        if w >= 5:
            d.line([ox + 8, 5, ox + 8, 11], fill=PAL["y1"])
    coin.save(ROOT / "2d/vfx/vfx_coin_spin.png")


# ---------------------------------------------------------------------------
# 7. TITLE BACKGROUND (320x180 crisp pixel art sunset valley)
# ---------------------------------------------------------------------------
def build_title_background():
    w, h = 320, 180
    img = make_canvas(w, h)
    d = ImageDraw.Draw(img)

    # Sky gradient bands (retro banded sunset)
    bands = [
        (0, 30, (34, 28, 68, 255)),
        (30, 58, (64, 42, 98, 255)),
        (58, 84, (118, 58, 108, 255)),
        (84, 106, (186, 86, 94, 255)),
        (106, 126, (238, 146, 88, 255)),
        (126, 180, (250, 208, 122, 255)),
    ]
    for y0, y1, col in bands:
        d.rectangle([0, y0, w, y1], fill=col)

    # Stars in upper sky
    stars = [(22, 14), (48, 26), (76, 12), (104, 34), (138, 18), (174, 24),
             (212, 10), (248, 28), (284, 16), (302, 40), (62, 44), (190, 42), (266, 46)]
    for sx, sy in stars:
        img.putpixel((sx, sy), PAL["y1"])
        if sx % 2 == 0:
            img.putpixel((sx + 1, sy), PAL["W"])

    # Sun
    d.ellipse([132, 74, 188, 130], fill=(255, 242, 178, 255))
    d.ellipse([140, 82, 180, 122], fill=(255, 252, 224, 255))

    # Distant mountains
    d.polygon([(0, 140), (45, 86), (92, 120), (146, 78), (206, 124), (258, 82), (320, 132), (320, 180), (0, 180)],
              fill=(72, 52, 92, 255))
    # Castle silhouette on right mountain
    d.rectangle([244, 62, 272, 92], fill=(48, 34, 66, 255))
    d.rectangle([242, 52, 250, 92], fill=(48, 34, 66, 255))
    d.rectangle([266, 52, 274, 92], fill=(48, 34, 66, 255))
    d.polygon([(241, 52), (246, 42), (251, 52)], fill=(48, 34, 66, 255))
    d.polygon([(265, 52), (270, 42), (275, 52)], fill=(48, 34, 66, 255))
    # Lit castle windows
    for wx, wy in [(245, 60), (269, 60), (254, 70), (260, 70)]:
        d.rectangle([wx, wy, wx + 2, wy + 3], fill=PAL["y2"])

    # Mid hills
    d.polygon([(0, 148), (64, 118), (132, 144), (200, 112), (282, 138), (320, 124), (320, 180), (0, 180)],
              fill=(44, 84, 66, 255))
    # Foreground meadow
    d.polygon([(0, 152), (100, 142), (210, 154), (320, 140), (320, 180), (0, 180)],
              fill=(32, 62, 46, 255))
    # Pine silhouettes along foreground
    for tx, ty, th in [(16, 152, 26), (34, 150, 20), (284, 148, 28), (304, 144, 22)]:
        d.polygon([(tx, ty - th), (tx + 9, ty), (tx - 9, ty)], fill=(22, 36, 30, 255))

    out = ROOT / "2d/backgrounds/bg_title_fantasy.png"
    ensure_dir(out)
    img.save(out)


# ---------------------------------------------------------------------------
# 8. UI ASSETS (Icons, Hearts, Mana, 9-Slice Panels/Buttons, Cursor)
# ---------------------------------------------------------------------------
def build_ui_assets():
    # Item Icons (8 cols x 2 rows = 16 icons, 16x16)
    items = make_canvas(128, 32)
    d = ImageDraw.Draw(items)

    # (0,0) Iron sword
    d.line([4, 11, 12, 3], fill=PAL["K"], width=4)
    d.line([4, 11, 12, 3], fill=PAL["W"], width=2)
    d.line([3, 9, 7, 13], fill=PAL["y2"], width=2)
    d.line([2, 14, 4, 12], fill=PAL["b3"], width=2)

    # (1,0) Wooden shield
    d.polygon([(20, 3), (28, 3), (28, 10), (24, 14), (20, 10)], fill=PAL["b2"], outline=PAL["K"])
    d.line([24, 4, 24, 12], fill=PAL["y2"])
    d.line([21, 7, 27, 7], fill=PAL["y2"])

    # (2,0) Bow
    d.arc([34, 2, 46, 14], 270, 90, fill=PAL["b3"], width=2)
    d.line([40, 3, 40, 13], fill=PAL["L"])

    # (3,0) Health potion (red)
    d.rectangle([54, 2, 57, 5], fill=PAL["L"], outline=PAL["K"])
    d.ellipse([51, 6, 60, 14], fill=PAL["r2"], outline=PAL["K"])
    items.putpixel((53, 8), PAL["W"])

    # (4,0) Mana potion (blue)
    d.rectangle([70, 2, 73, 5], fill=PAL["L"], outline=PAL["K"])
    d.ellipse([67, 6, 76, 14], fill=PAL["w2"], outline=PAL["K"])
    items.putpixel((69, 8), PAL["w1"])

    # (5,0) Gold coin
    d.ellipse([83, 3, 93, 13], fill=PAL["y2"], outline=PAL["K"])
    d.ellipse([85, 5, 91, 11], fill=PAL["y3"])
    d.line([88, 5, 88, 11], fill=PAL["y1"])

    # (6,0) Gold key
    d.ellipse([98, 4, 104, 10], fill=PAL["y2"], outline=PAL["K"])
    d.line([104, 7, 110, 7], fill=PAL["y2"], width=2)
    d.line([108, 7, 108, 10], fill=PAL["y2"])
    d.line([110, 7, 110, 10], fill=PAL["y2"])

    # (7,0) Ruby gem
    d.polygon([(120, 2), (125, 6), (120, 14), (115, 6)], fill=PAL["r2"], outline=PAL["K"])
    items.putpixel((119, 5), PAL["r1"])
    items.putpixel((120, 5), PAL["W"])

    # Row 1
    # (0,1) Emerald gem
    d.polygon([(8, 18), (13, 22), (8, 30), (3, 22)], fill=PAL["c2"], outline=PAL["K"])
    items.putpixel((7, 21), PAL["c1"])
    items.putpixel((8, 21), PAL["W"])

    # (1,1) Bread
    d.ellipse([18, 21, 30, 29], fill=PAL["b2"], outline=PAL["K"])
    d.ellipse([20, 22, 28, 26], fill=PAL["b1"])
    d.line([22, 23, 23, 25], fill=PAL["b3"])
    d.line([26, 23, 27, 25], fill=PAL["b3"])

    # (2,1) Apple
    d.ellipse([36, 20, 44, 29], fill=PAL["r2"], outline=PAL["K"])
    d.line([40, 18, 40, 20], fill=PAL["b4"])
    items.putpixel((42, 18), PAL["g2"])
    items.putpixel((38, 22), PAL["W"])

    # (3,1) Magic staff
    d.line([52, 29, 60, 21], fill=PAL["b3"], width=2)
    d.ellipse([57, 17, 62, 22], fill=PAL["p2"], outline=PAL["K"])
    items.putpixel((59, 19), PAL["W"])

    # (4,1) Ring
    d.ellipse([67, 21, 77, 30], outline=PAL["K"], width=3)
    d.ellipse([67, 21, 77, 30], outline=PAL["y2"], width=2)
    d.rectangle([71, 18, 73, 21], fill=PAL["c1"], outline=PAL["K"])

    # (5,1) Scroll
    d.rectangle([83, 19, 93, 29], fill=PAL["y1"], outline=PAL["K"])
    d.line([85, 22, 91, 22], fill=PAL["b3"])
    d.line([85, 25, 90, 25], fill=PAL["b3"])
    d.rectangle([82, 18, 94, 20], fill=PAL["b2"], outline=PAL["K"])
    d.rectangle([82, 28, 94, 30], fill=PAL["b2"], outline=PAL["K"])

    # (6,1) Bomb
    d.ellipse([99, 21, 109, 30], fill=PAL["D"], outline=PAL["K"])
    d.line([104, 18, 107, 19], fill=PAL["b2"])
    items.putpixel((108, 18), PAL["y1"])
    items.putpixel((102, 23), PAL["W"])

    # (7,1) Heart pickup
    d.polygon([(120, 29), (114, 23), (117, 19), (120, 22), (123, 19), (126, 23)], fill=PAL["r2"], outline=PAL["K"])
    items.putpixel((117, 21), PAL["W"])

    out_items = ROOT / "ui/icons/ui_items_16x16.png"
    ensure_dir(out_items)
    items.save(out_items)

    # Hearts HUD (3 frames x 16x16: full, half, empty)
    hearts = make_canvas(48, 16)
    hd = ImageDraw.Draw(hearts)
    for i in range(3):
        ox = i * 16
        pts = [(ox + 8, 13), (ox + 2, 7), (ox + 5, 3), (ox + 8, 6), (ox + 11, 3), (ox + 14, 7)]
        fill_col = PAL["r2"] if i == 0 else PAL["S"]
        hd.polygon(pts, fill=fill_col, outline=PAL["K"])
        if i == 1:
            hd.polygon([(ox + 8, 13), (ox + 2, 7), (ox + 5, 3), (ox + 8, 6)], fill=PAL["r2"], outline=PAL["K"])
        if i in (0, 1):
            hearts.putpixel((ox + 5, 5), PAL["W"])
    out_h = ROOT / "ui/hud/ui_hearts.png"
    ensure_dir(out_h)
    hearts.save(out_h)

    # Mana HUD (3 frames x 16x16: full, half, empty)
    mana = make_canvas(48, 16)
    md = ImageDraw.Draw(mana)
    for i in range(3):
        ox = i * 16
        pts = [(ox + 8, 2), (ox + 13, 8), (ox + 8, 14), (ox + 3, 8)]
        md.polygon(pts, fill=PAL["w2"] if i == 0 else PAL["S"], outline=PAL["K"])
        if i == 1:
            md.polygon([(ox + 8, 2), (ox + 8, 14), (ox + 3, 8)], fill=PAL["w2"], outline=PAL["K"])
        if i in (0, 1):
            mana.putpixel((ox + 7, 5), PAL["w1"])
    mana.save(ROOT / "ui/hud/ui_mana.png")

    # 9-slice RPG Dialog Panel (48x48, 16px corners)
    panel = make_canvas(48, 48)
    pd = ImageDraw.Draw(panel)
    pd.rectangle([0, 0, 47, 47], fill=(32, 26, 46, 240), outline=PAL["K"])
    pd.rectangle([2, 2, 45, 45], outline=PAL["y3"], width=2)
    pd.rectangle([4, 4, 43, 43], outline=PAL["y2"], width=1)
    pd.rectangle([6, 6, 41, 41], outline=PAL["b4"], width=1)
    # Corner rivets
    for cx, cy in [(3, 3), (44, 3), (3, 44), (44, 44)]:
        panel.putpixel((cx, cy), PAL["y1"])
    panel.save(ROOT / "ui/hud/ui_panel_9slice.png")

    # 9-slice Buttons (normal & pressed, 48x48)
    for name, top_c, mid_c, bot_c in [
        ("ui_button_9slice.png", PAL["b1"], PAL["b2"], PAL["b4"]),
        ("ui_button_pressed_9slice.png", PAL["b4"], PAL["b3"], PAL["b2"]),
    ]:
        btn = make_canvas(48, 48)
        bd = ImageDraw.Draw(btn)
        bd.rectangle([0, 0, 47, 47], fill=mid_c, outline=PAL["K"])
        bd.rectangle([2, 2, 45, 45], outline=top_c, width=2)
        bd.line([2, 45, 45, 45], fill=bot_c, width=2)
        bd.line([45, 2, 45, 45], fill=bot_c, width=2)
        btn.save(ROOT / "ui/hud" / name)

    # Golden pointer cursor (16x16)
    cur = make_canvas(16, 16)
    cd = ImageDraw.Draw(cur)
    cd.polygon([(2, 2), (13, 8), (2, 14), (5, 8)], fill=PAL["y2"], outline=PAL["K"])
    cd.line([4, 4, 11, 8], fill=PAL["y1"])
    cur.save(ROOT / "ui/hud/ui_cursor.png")


# ---------------------------------------------------------------------------
# 9. VISUAL CONTACT SHEET PREVIEW (scaled 4x nearest-neighbor)
# ---------------------------------------------------------------------------
def build_preview_sheet():
    cw, ch = 1280, 920
    canvas = Image.new("RGBA", (cw, ch), (24, 22, 34, 255))
    d = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    def paste_scaled(rel_path: str, x: int, y: int, scale: int, label: str):
        im = Image.open(ROOT / rel_path).convert("RGBA")
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        d.text((x, y - 14), f"{label} ({im.width}x{im.height})", fill=PAL["y1"], font=font)
        # Checkerboard subtle backdrop
        d.rectangle([x - 2, y - 2, x + big.width + 2, y + big.height + 2], fill=(44, 40, 58, 255), outline=PAL["D"])
        canvas.alpha_composite(big, (x, y))

    d.text((24, 16), "GAMEDEV-ASSETS // PIXEL RPG STARTER PACK PREVIEW", fill=PAL["W"], font=font)

    paste_scaled("2d/tilesets/ts_overworld_16x16.png", 24, 60, 4, "Overworld Tileset 16x16")
    paste_scaled("2d/tilesets/ts_dungeon_16x16.png", 600, 60, 4, "Dungeon Tileset 16x16")
    paste_scaled("2d/tilesets/ts_props_16x16.png", 24, 360, 4, "Props Tileset 16x16")
    paste_scaled("ui/icons/ui_items_16x16.png", 600, 360, 4, "UI Item Icons 16x16")

    paste_scaled("2d/sprites/spr_hero_sheet.png", 24, 530, 3, "Hero 4-Dir Walk")
    paste_scaled("2d/sprites/spr_hero_attack_sheet.png", 260, 530, 3, "Hero Attack")
    paste_scaled("2d/sprites/spr_slime_sheet.png", 24, 750, 3, "Slime")
    paste_scaled("2d/sprites/spr_skeleton_sheet.png", 250, 750, 3, "Skeleton")
    paste_scaled("2d/sprites/spr_bat_sheet.png", 24, 830, 3, "Bat")
    paste_scaled("2d/sprites/spr_goblin_sheet.png", 250, 830, 3, "Goblin")

    paste_scaled("2d/sprites/spr_tree_oak_32x32.png", 500, 530, 3, "Oak Tree")
    paste_scaled("2d/sprites/spr_tree_pine_32x32.png", 620, 530, 3, "Pine Tree")
    paste_scaled("2d/sprites/spr_house_48x48.png", 740, 530, 2, "Cottage 48x48")

    paste_scaled("2d/sprites/spr_npc_elder_sheet.png", 500, 670, 3, "NPC Elder")
    paste_scaled("2d/sprites/spr_npc_merchant_sheet.png", 640, 670, 3, "NPC Merchant")

    paste_scaled("ui/hud/ui_hearts.png", 500, 755, 3, "Hearts")
    paste_scaled("ui/hud/ui_mana.png", 680, 755, 3, "Mana")
    paste_scaled("ui/hud/ui_panel_9slice.png", 500, 825, 1, "9-Slice Panel")
    paste_scaled("ui/hud/ui_button_9slice.png", 610, 825, 1, "Button")
    paste_scaled("ui/hud/ui_cursor.png", 710, 835, 2, "Cursor")

    paste_scaled("2d/backgrounds/bg_title_fantasy.png", 900, 530, 1, "Title BG 320x180")
    paste_scaled("2d/vfx/vfx_sword_slash.png", 900, 755, 2, "VFX Slash")
    paste_scaled("2d/vfx/vfx_explosion.png", 1060, 755, 2, "VFX Explosion")
    paste_scaled("2d/vfx/vfx_heal_sparkles.png", 900, 825, 2, "VFX Heal")
    paste_scaled("2d/vfx/vfx_coin_spin.png", 1060, 825, 2, "VFX Coin")

    out = ROOT / "docs/asset_preview.png"
    ensure_dir(out)
    canvas.save(out)


def main():
    build_overworld_tileset()
    build_dungeon_tileset()
    build_props_tileset()
    build_environment_sprites()
    build_hero_sheet()
    build_hero_attack_sheet()
    build_enemy_and_npc_sheets()
    build_vfx()
    build_title_background()
    build_ui_assets()
    build_preview_sheet()
    print("Generated all pixel-art RPG assets and docs/asset_preview.png")


if __name__ == "__main__":
    main()
