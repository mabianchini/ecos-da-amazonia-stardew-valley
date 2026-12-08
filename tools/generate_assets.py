#!/usr/bin/env python3
"""
Deterministic pixel-art asset & TMX map generator for Ecos da Amazônia.
Produces 100% self-contained textures and maps with zero vanilla asset overrides.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import math
import random

ROOT = Path(__file__).resolve().parent.parent
CP_DIR = ROOT / "[CP] EcosDaAmazonia"
ASSETS = CP_DIR / "assets"
MAPS_DIR = ASSETS / "maps"
OBJECTS_DIR = ASSETS / "objects"
CROPS_DIR = ASSETS / "crops"
MONSTERS_DIR = ASSETS / "monsters"
PORTRAITS_DIR = ASSETS / "portraits"
CHARS_DIR = ASSETS / "characters"

for d in (MAPS_DIR, OBJECTS_DIR, CROPS_DIR, MONSTERS_DIR, PORTRAITS_DIR, CHARS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def shade(rgb, factor):
    return (clamp(rgb[0] * factor), clamp(rgb[1] * factor), clamp(rgb[2] * factor), 255)


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, w, h, col):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            put_px(img, x, y, col)


def outline_alpha(img, outline_col=(28, 22, 18, 255)):
    """Adds a clean 1px Stardew-style dark outline around opaque pixels."""
    src = img.copy()
    w, h = src.size
    for y in range(h):
        for x in range(w):
            if src.getpixel((x, y))[3] > 0:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src.getpixel((nx, ny))[3] > 180:
                    img.putpixel((x, y), outline_col)
                    break


# ============================================================================
# 1. CUSTOM AMAZONIAN TILESHEET (256x256, 16x16 tiles of 16x16px)
# ============================================================================
# Tile IDs (0-based in tileset; TMX GID = tile_id + 1):
# Row 0 (Ground / Back):
#   0: lush grass A          1: lush grass B (flowers)   2: dense forest grass
#   3: mossy dirt path       4: river bank sand          5: river water A (Water=T)
#   6: river water B (Water=T) 7: water w/ victoria regia (Water=T)
#   8: wooden boardwalk H    9: wooden boardwalk V      10: boardwalk post
#  11: stone plaza tile     12: dark wood interior floor 13: warm wood floor
#  14: museum parquet floor 15: marajoara carpet tile
# Row 1 (Walls, roofs, palafitas):
#  16: palafita wall wood   17: palafita window         18: palafita door closed
#  19: thatch roof top-L    20: thatch roof top-M       21: thatch roof top-R
#  22: thatch roof bot-L    23: thatch roof bot-M       24: thatch roof bot-R
#  25: museum stone wall    26: museum banner wall      27: museum door
#  28: interior wall wood   29: interior wall trim      30: interior window
#  31: interior exit mat
# Row 2 (Nature, trees, props):
#  32: samauma trunk L      33: samauma trunk R         34: samauma canopy TL
#  35: samauma canopy TM    36: samauma canopy TR       37: samauma canopy BL
#  38: samauma canopy BM    39: samauma canopy BR       40: tropical bush
#  41: glowing forest flower 42: fern cluster           43: mossy rock
#  44: wooden fence H       45: wooden fence post       46: forest archway L
#  47: forest archway R
# Row 3 (Boats, shop, museum pedestals, furniture):
#  48: canoe left           49: canoe mid               50: canoe right
#  51: pier sign            52: shop stall L            53: shop stall M (action)
#  54: shop stall R         55: museum pedestal         56: museum counter L
#  57: museum counter M     58: museum counter R        59: golden guarana altar
#  60: bed top              61: bed bottom              62: wood table
#  63: bookshelf / herbs

WATER_TILE_IDS = {5, 6, 7}


def generate_tilesheet():
    rng = random.Random(42)
    sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))

    def tile_box(tid):
        return (tid % 16) * 16, (tid // 16) * 16

    def draw_noise_tile(tid, base, accents, count=34):
        ox, oy = tile_box(tid)
        fill_rect(sheet, ox, oy, 16, 16, base)
        for _ in range(count):
            x = ox + rng.randrange(16)
            y = oy + rng.randrange(16)
            put_px(sheet, x, y, rng.choice(accents))

    # Row 0: Ground
    draw_noise_tile(0, (66, 134, 62, 255), [(55, 118, 53, 255), (82, 154, 72, 255), (72, 144, 66, 255)], 44)
    draw_noise_tile(1, (68, 138, 63, 255), [(56, 120, 54, 255), (86, 160, 74, 255)], 36)
    for fx, fy, fc in [(4, 5, (245, 210, 70, 255)), (11, 10, (235, 95, 110, 255)), (7, 13, (250, 240, 220, 255))]:
        ox, oy = tile_box(1)
        put_px(sheet, ox + fx, oy + fy, fc)
        put_px(sheet, ox + fx + 1, oy + fy, fc)
    draw_noise_tile(2, (46, 104, 48, 255), [(36, 86, 40, 255), (58, 122, 56, 255)], 46)
    draw_noise_tile(3, (152, 118, 76, 255), [(134, 100, 62, 255), (168, 134, 88, 255), (96, 130, 64, 255)], 42)
    draw_noise_tile(4, (206, 178, 122, 255), [(188, 160, 108, 255), (220, 194, 140, 255)], 36)

    # Water tiles (5, 6, 7)
    for wid, base, wave in [
        (5, (36, 112, 138, 255), (68, 154, 176, 255)),
        (6, (32, 104, 130, 255), (76, 162, 184, 255)),
        (7, (34, 108, 134, 255), (66, 150, 172, 255)),
    ]:
        ox, oy = tile_box(wid)
        fill_rect(sheet, ox, oy, 16, 16, base)
        for wy in (3, 9, 13):
            for wx in range(2, 14, 4):
                put_px(sheet, ox + wx, oy + wy, wave)
                put_px(sheet, ox + wx + 1, oy + wy, wave)
    # Victoria regia lily pad on tile 7
    ox, oy = tile_box(7)
    d = ImageDraw.Draw(sheet)
    d.ellipse([ox + 3, oy + 3, ox + 12, oy + 12], fill=(56, 148, 68, 255), outline=(34, 96, 44, 255))
    d.rectangle([ox + 7, oy + 6, ox + 9, oy + 8], fill=(248, 224, 232, 255))
    put_px(sheet, ox + 8, oy + 7, (250, 212, 80, 255))

    # Wooden boardwalks (8, 9, 10)
    for tid, horiz in [(8, True), (9, False)]:
        ox, oy = tile_box(tid)
        fill_rect(sheet, ox, oy, 16, 16, (148, 100, 56, 255))
        for i in range(0, 16, 4):
            if horiz:
                fill_rect(sheet, ox, oy + i, 16, 1, (98, 62, 34, 255))
                fill_rect(sheet, ox, oy + i + 1, 16, 1, (166, 116, 68, 255))
            else:
                fill_rect(sheet, ox + i, oy, 1, 16, (98, 62, 34, 255))
                fill_rect(sheet, ox + i + 1, oy, 1, 16, (166, 116, 68, 255))
    ox, oy = tile_box(10)
    fill_rect(sheet, ox, oy, 16, 16, (148, 100, 56, 255))
    fill_rect(sheet, ox + 5, oy + 3, 6, 10, (112, 72, 38, 255))
    fill_rect(sheet, ox + 6, oy + 4, 4, 3, (176, 128, 76, 255))

    # Plaza & interior floors (11..15)
    ox, oy = tile_box(11)
    fill_rect(sheet, ox, oy, 16, 16, (172, 160, 140, 255))
    d.rectangle([ox + 1, oy + 1, ox + 7, oy + 7], outline=(128, 116, 98, 255))
    d.rectangle([ox + 8, oy + 8, ox + 14, oy + 14], outline=(128, 116, 98, 255))

    for tid, c1, c2 in [
        (12, (110, 74, 44, 255), (92, 60, 34, 255)),
        (13, (156, 112, 68, 255), (132, 92, 54, 255)),
        (14, (132, 86, 52, 255), (108, 68, 40, 255)),
    ]:
        ox, oy = tile_box(tid)
        fill_rect(sheet, ox, oy, 16, 16, c1)
        for y in range(0, 16, 4):
            fill_rect(sheet, ox, oy + y, 16, 1, c2)
        put_px(sheet, ox + 7, oy + 2, c2)
        put_px(sheet, ox + 12, oy + 10, c2)

    # Marajoara carpet tile (15)
    ox, oy = tile_box(15)
    fill_rect(sheet, ox, oy, 16, 16, (164, 66, 48, 255))
    d.rectangle([ox + 1, oy + 1, ox + 14, oy + 14], outline=(232, 194, 122, 255))
    d.rectangle([ox + 4, oy + 4, ox + 11, oy + 11], outline=(58, 36, 28, 255))
    d.rectangle([ox + 6, oy + 6, ox + 9, oy + 9], fill=(232, 194, 122, 255))

    # Row 1: Walls & Roofs (16..31)
    # 16: palafita wall
    ox, oy = tile_box(16)
    fill_rect(sheet, ox, oy, 16, 16, (164, 114, 68, 255))
    for x in range(0, 16, 4):
        fill_rect(sheet, ox + x, oy, 1, 16, (108, 70, 38, 255))
    fill_rect(sheet, ox, oy + 14, 16, 2, (86, 54, 28, 255))

    # 17: palafita window
    ox, oy = tile_box(17)
    fill_rect(sheet, ox, oy, 16, 16, (164, 114, 68, 255))
    fill_rect(sheet, ox + 3, oy + 3, 10, 9, (74, 48, 28, 255))
    fill_rect(sheet, ox + 4, oy + 4, 8, 7, (124, 196, 224, 255))
    fill_rect(sheet, ox + 7, oy + 4, 2, 7, (74, 48, 28, 255))
    fill_rect(sheet, ox + 4, oy + 7, 8, 1, (74, 48, 28, 255))

    # 18: palafita door
    ox, oy = tile_box(18)
    fill_rect(sheet, ox, oy, 16, 16, (164, 114, 68, 255))
    fill_rect(sheet, ox + 3, oy + 1, 10, 15, (84, 52, 28, 255))
    fill_rect(sheet, ox + 4, oy + 2, 8, 14, (118, 76, 42, 255))
    put_px(sheet, ox + 10, oy + 9, (238, 200, 72, 255))

    # 19..24: thatch roof (palm leaves & terracotta edge)
    for idx, tid in enumerate(range(19, 25)):
        ox, oy = tile_box(tid)
        base = (182, 138, 66, 255) if idx < 3 else (154, 112, 50, 255)
        fill_rect(sheet, ox, oy, 16, 16, base)
        for y in range(0, 16, 3):
            fill_rect(sheet, ox, oy + y, 16, 1, (126, 88, 38, 255))
        if idx >= 3:
            fill_rect(sheet, ox, oy + 13, 16, 3, (96, 64, 28, 255))

    # 25: museum stone/terracotta wall
    ox, oy = tile_box(25)
    fill_rect(sheet, ox, oy, 16, 16, (186, 120, 82, 255))
    fill_rect(sheet, ox, oy + 12, 16, 4, (126, 72, 46, 255))
    d.line([ox, oy + 6, ox + 15, oy + 6], fill=(142, 86, 56, 255))

    # 26: museum banner wall
    ox, oy = tile_box(26)
    fill_rect(sheet, ox, oy, 16, 16, (186, 120, 82, 255))
    fill_rect(sheet, ox + 4, oy + 2, 8, 11, (38, 124, 76, 255))
    d.rectangle([ox + 4, oy + 2, ox + 11, oy + 12], outline=(238, 198, 72, 255))
    fill_rect(sheet, ox + 6, oy + 5, 4, 4, (242, 198, 68, 255))

    # 27: museum grand door
    ox, oy = tile_box(27)
    fill_rect(sheet, ox, oy, 16, 16, (186, 120, 82, 255))
    fill_rect(sheet, ox + 2, oy + 1, 12, 15, (74, 44, 26, 255))
    fill_rect(sheet, ox + 3, oy + 2, 10, 14, (128, 76, 42, 255))
    fill_rect(sheet, ox + 7, oy + 2, 2, 14, (74, 44, 26, 255))
    put_px(sheet, ox + 6, oy + 9, (246, 212, 78, 255))
    put_px(sheet, ox + 9, oy + 9, (246, 212, 78, 255))

    # 28..31: interior walls & exit mat
    ox, oy = tile_box(28)
    fill_rect(sheet, ox, oy, 16, 16, (216, 198, 164, 255))
    fill_rect(sheet, ox, oy + 12, 16, 4, (132, 92, 56, 255))
    ox, oy = tile_box(29)
    fill_rect(sheet, ox, oy, 16, 16, (186, 164, 128, 255))
    fill_rect(sheet, ox, oy, 16, 3, (112, 74, 44, 255))
    ox, oy = tile_box(30)
    fill_rect(sheet, ox, oy, 16, 16, (216, 198, 164, 255))
    fill_rect(sheet, ox + 3, oy + 2, 10, 9, (98, 64, 36, 255))
    fill_rect(sheet, ox + 4, oy + 3, 8, 7, (148, 214, 236, 255))
    ox, oy = tile_box(31)
    fill_rect(sheet, ox, oy, 16, 16, (132, 86, 52, 255))
    fill_rect(sheet, ox + 2, oy + 5, 12, 8, (182, 82, 52, 255))
    d.rectangle([ox + 3, oy + 6, ox + 12, oy + 11], outline=(238, 204, 124, 255))

    # Row 2: Nature, Samaúma trees, props (32..47)
    # 32, 33: samauma trunks
    for tid, left in [(32, True), (33, False)]:
        ox, oy = tile_box(tid)
        if left:
            fill_rect(sheet, ox + 6, oy, 10, 16, (112, 76, 46, 255))
            fill_rect(sheet, ox + 4, oy + 10, 12, 6, (92, 60, 36, 255))
        else:
            fill_rect(sheet, ox, oy, 10, 16, (98, 66, 38, 255))
            fill_rect(sheet, ox, oy + 10, 12, 6, (82, 54, 30, 255))

    # 34..39: lush samauma canopy tiles
    for tid in range(34, 40):
        ox, oy = tile_box(tid)
        d.ellipse([ox - 1, oy - 1, ox + 16, oy + 16], fill=(38, 114, 52, 255))
        d.ellipse([ox + 2, oy + 2, ox + 13, oy + 13], fill=(54, 142, 66, 255))
        d.ellipse([ox + 4, oy + 3, ox + 11, oy + 9], fill=(76, 168, 78, 255))

    # 40: tropical bush
    ox, oy = tile_box(40)
    d.ellipse([ox + 1, oy + 3, ox + 14, oy + 14], fill=(34, 102, 46, 255), outline=(22, 66, 30, 255))
    d.ellipse([ox + 3, oy + 4, ox + 12, oy + 11], fill=(54, 138, 64, 255))
    put_px(sheet, ox + 6, oy + 7, (236, 92, 92, 255))
    put_px(sheet, ox + 10, oy + 9, (242, 198, 64, 255))

    # 41: glowing forest flower
    ox, oy = tile_box(41)
    fill_rect(sheet, ox + 7, oy + 8, 2, 6, (44, 126, 54, 255))
    d.ellipse([ox + 4, oy + 3, ox + 11, oy + 10], fill=(246, 214, 72, 255), outline=(196, 136, 32, 255))
    fill_rect(sheet, ox + 7, oy + 6, 2, 2, (255, 250, 210, 255))

    # 42: fern cluster
    ox, oy = tile_box(42)
    for dx, dy in [(-4, 0), (4, 0), (0, -3), (-3, -2), (3, -2)]:
        d.line([ox + 8, oy + 13, ox + 8 + dx, oy + 8 + dy], fill=(58, 152, 68, 255), width=2)

    # 43: mossy rock
    ox, oy = tile_box(43)
    d.ellipse([ox + 2, oy + 5, ox + 13, oy + 14], fill=(118, 124, 120, 255), outline=(66, 72, 68, 255))
    d.arc([ox + 3, oy + 5, ox + 12, oy + 11], 180, 360, fill=(74, 150, 68, 255), width=2)

    # 44, 45: wooden fence
    ox, oy = tile_box(44)
    fill_rect(sheet, ox, oy + 5, 16, 3, (148, 98, 52, 255))
    fill_rect(sheet, ox, oy + 10, 16, 3, (124, 80, 42, 255))
    ox, oy = tile_box(45)
    fill_rect(sheet, ox + 5, oy + 2, 6, 13, (132, 86, 46, 255))
    fill_rect(sheet, ox + 6, oy + 2, 4, 2, (176, 126, 74, 255))

    # 46, 47: forest archway totems
    for tid in (46, 47):
        ox, oy = tile_box(tid)
        fill_rect(sheet, ox + 4, oy + 1, 8, 15, (124, 78, 44, 255))
        fill_rect(sheet, ox + 5, oy + 4, 6, 3, (230, 184, 74, 255))
        fill_rect(sheet, ox + 6, oy + 9, 4, 3, (56, 156, 82, 255))

    # Row 3: Canoe, Shop, Museum Pedestals, Furniture (48..63)
    # 48, 49, 50: Canoe on water
    for idx, tid in enumerate((48, 49, 50)):
        ox, oy = tile_box(tid)
        fill_rect(sheet, ox, oy, 16, 16, (36, 112, 138, 255))
        if idx == 0:
            d.polygon([(ox + 2, oy + 8), (ox + 15, oy + 4), (ox + 15, oy + 12)], fill=(142, 86, 42, 255), outline=(74, 44, 22, 255))
        elif idx == 1:
            fill_rect(sheet, ox, oy + 4, 16, 9, (142, 86, 42, 255))
            fill_rect(sheet, ox + 2, oy + 6, 12, 5, (174, 116, 62, 255))
            fill_rect(sheet, ox + 6, oy + 5, 4, 7, (112, 66, 32, 255))
        else:
            d.polygon([(ox + 13, oy + 8), (ox, oy + 4), (ox, oy + 12)], fill=(142, 86, 42, 255), outline=(74, 44, 22, 255))

    # 51: pier sign
    ox, oy = tile_box(51)
    fill_rect(sheet, ox + 7, oy + 8, 2, 7, (104, 66, 36, 255))
    fill_rect(sheet, ox + 2, oy + 2, 12, 7, (176, 126, 72, 255))
    d.rectangle([ox + 2, oy + 2, ox + 13, oy + 8], outline=(94, 58, 30, 255))
    fill_rect(sheet, ox + 4, oy + 4, 8, 1, (72, 42, 22, 255))
    fill_rect(sheet, ox + 4, oy + 6, 6, 1, (72, 42, 22, 255))

    # 52, 53, 54: Tainá's Amazonian shop stall
    for idx, tid in enumerate((52, 53, 54)):
        ox, oy = tile_box(tid)
        # Canopy awning top
        c_stripe = (206, 86, 52, 255) if idx % 2 == 0 else (240, 198, 86, 255)
        fill_rect(sheet, ox, oy, 16, 6, c_stripe)
        fill_rect(sheet, ox, oy + 6, 16, 2, (112, 64, 34, 255))
        # Wooden counter
        fill_rect(sheet, ox, oy + 8, 16, 8, (152, 100, 56, 255))
        fill_rect(sheet, ox, oy + 8, 16, 2, (188, 138, 82, 255))
        if idx == 1:
            # Colorful fruits / ceramics on display
            fill_rect(sheet, ox + 2, oy + 9, 4, 3, (116, 42, 138, 255))  # Acai
            fill_rect(sheet, ox + 7, oy + 9, 4, 3, (226, 178, 62, 255))  # Cupuacu
            fill_rect(sheet, ox + 12, oy + 9, 3, 3, (214, 64, 52, 255))  # Guarana

    # 55: Museum display pedestal
    ox, oy = tile_box(55)
    fill_rect(sheet, ox + 2, oy + 3, 12, 12, (108, 72, 44, 255))
    fill_rect(sheet, ox + 3, oy + 4, 10, 10, (148, 104, 66, 255))
    fill_rect(sheet, ox + 2, oy + 2, 12, 3, (218, 184, 118, 255))
    d.rectangle([ox + 2, oy + 2, ox + 13, oy + 14], outline=(62, 38, 22, 255))

    # 56, 57, 58: Museum curator counter
    for idx, tid in enumerate((56, 57, 58)):
        ox, oy = tile_box(tid)
        fill_rect(sheet, ox, oy + 3, 16, 12, (116, 74, 42, 255))
        fill_rect(sheet, ox, oy + 2, 16, 4, (176, 126, 76, 255))
        if idx == 1:
            fill_rect(sheet, ox + 4, oy + 3, 8, 4, (242, 228, 192, 255))  # Open ledger book

    # 59: Golden Guaraná Altar (centerpiece of Casa da Memória)
    ox, oy = tile_box(59)
    fill_rect(sheet, ox + 1, oy + 3, 14, 12, (156, 116, 42, 255))
    fill_rect(sheet, ox + 2, oy + 2, 12, 4, (244, 206, 78, 255))
    fill_rect(sheet, ox + 4, oy + 7, 8, 6, (44, 136, 76, 255))
    d.rectangle([ox + 1, oy + 2, ox + 14, oy + 14], outline=(92, 62, 18, 255))

    # 60, 61: Bed
    ox, oy = tile_box(60)
    fill_rect(sheet, ox + 1, oy + 2, 14, 14, (132, 84, 46, 255))
    fill_rect(sheet, ox + 3, oy + 4, 10, 6, (242, 236, 222, 255))
    fill_rect(sheet, ox + 2, oy + 11, 12, 5, (56, 142, 92, 255))
    ox, oy = tile_box(61)
    fill_rect(sheet, ox + 1, oy, 14, 14, (132, 84, 46, 255))
    fill_rect(sheet, ox + 2, oy, 12, 11, (56, 142, 92, 255))

    # 62: Table
    ox, oy = tile_box(62)
    fill_rect(sheet, ox + 1, oy + 3, 14, 8, (158, 108, 62, 255))
    fill_rect(sheet, ox + 2, oy + 11, 2, 4, (108, 70, 38, 255))
    fill_rect(sheet, ox + 12, oy + 11, 2, 4, (108, 70, 38, 255))

    # 63: Bookshelf / herb shelf
    ox, oy = tile_box(63)
    fill_rect(sheet, ox + 1, oy + 1, 14, 14, (112, 72, 40, 255))
    for sy in (3, 8):
        fill_rect(sheet, ox + 2, oy + sy, 12, 4, (64, 42, 24, 255))
        for bx, bc in [(3, (204, 68, 56, 255)), (6, (64, 152, 78, 255)), (9, (226, 186, 62, 255)), (11, (76, 132, 194, 255))]:
            fill_rect(sheet, ox + bx, oy + sy + 1, 2, 3, bc)

    sheet.save(MAPS_DIR / "amazonia_tiles.png")
    print("Generated tilesheet:", MAPS_DIR / "amazonia_tiles.png")


# ============================================================================
# 2. CUSTOM OBJECTS SPRITESHEET (128x64, 8x4 of 16x16 icons)
# ============================================================================
def draw_icon_canvas():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def generate_objects_sheet():
    sheet = Image.new("RGBA", (128, 64), (0, 0, 0, 0))

    def place(idx, icon):
        outline_alpha(icon)
        sheet.paste(icon, ((idx % 8) * 16, (idx // 8) * 16), icon)

    # 0: Quitina Esmeralda (emerald beetle shell)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([3, 3, 12, 13], fill=(42, 178, 102, 255))
    d.ellipse([5, 4, 10, 9], fill=(112, 232, 152, 255))
    d.line([8, 4, 8, 12], fill=(24, 108, 62, 255))
    place(0, ic)

    # 1: Seda da Floresta (luminous silver-cyan spider silk spool)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([3, 4, 12, 12], fill=(214, 238, 246, 255))
    d.arc([4, 5, 11, 11], 0, 270, fill=(142, 198, 218, 255))
    put_px(ic, 6, 6, (255, 255, 255, 255))
    place(1, ic)

    # 2: Brasa-Fátua (blue-orange spirit flame)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.polygon([(8, 2), (12, 8), (10, 13), (6, 13), (4, 8)], fill=(246, 118, 38, 255))
    d.polygon([(8, 5), (10, 9), (8, 12), (6, 9)], fill=(254, 224, 96, 255))
    put_px(ic, 8, 9, (124, 232, 255, 255))
    place(2, ic)

    # 3: Escama Iridescente (shimmering blue-violet scale)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.polygon([(8, 2), (13, 7), (11, 13), (5, 13), (3, 7)], fill=(72, 154, 232, 255))
    d.polygon([(8, 4), (11, 8), (8, 11), (5, 8)], fill=(154, 224, 250, 255))
    put_px(ic, 9, 6, (216, 156, 255, 255))
    place(3, ic)

    # 4: Orvalho Dourado (golden glowing droplet)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.polygon([(8, 2), (12, 9), (11, 13), (5, 13), (4, 9)], fill=(244, 198, 48, 255))
    d.ellipse([6, 8, 9, 11], fill=(255, 244, 168, 255))
    place(4, ic)

    # 5: Vaso Marajoara (terracotta ceremonial urn with cream/black geometric band)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.rectangle([5, 2, 10, 4], fill=(192, 94, 54, 255))
    d.ellipse([3, 4, 12, 14], fill=(196, 98, 56, 255))
    d.rectangle([4, 7, 11, 10], fill=(238, 220, 182, 255))
    for x in (5, 7, 9):
        put_px(ic, x, 8, (54, 34, 24, 255))
        put_px(ic, x + 1, 9, (54, 34, 24, 255))
    place(5, ic)

    # 6: Muiraquitã de Jade (carved jade frog amulet)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([4, 4, 11, 12], fill=(46, 184, 126, 255))
    d.ellipse([3, 3, 6, 6], fill=(78, 214, 154, 255))
    d.ellipse([9, 3, 12, 6], fill=(78, 214, 154, 255))
    put_px(ic, 5, 4, (28, 72, 52, 255)); put_px(ic, 10, 4, (28, 72, 52, 255))
    d.rectangle([3, 9, 5, 12], fill=(38, 152, 104, 255))
    d.rectangle([10, 9, 12, 12], fill=(38, 152, 104, 255))
    place(6, ic)

    # 7: Máscara Tapajônica (ceremonial clay/gold mask)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([3, 2, 12, 14], fill=(208, 132, 74, 255))
    d.rectangle([5, 5, 6, 7], fill=(46, 30, 22, 255))
    d.rectangle([9, 5, 10, 7], fill=(46, 30, 22, 255))
    d.line([6, 10, 9, 10], fill=(242, 206, 86, 255))
    d.line([4, 3, 11, 3], fill=(46, 156, 82, 255))
    place(7, ic)

    # 8..11: Fish (Tambaqui, Tucunaré, Pirarucu, Peixe-Boi Místico)
    fish_palettes = [
        ((108, 118, 96, 255), (168, 162, 124, 255), (212, 190, 94, 255)),   # Tambaqui
        ((216, 178, 52, 255), (84, 148, 66, 255), (42, 42, 42, 255)),       # Tucunaré
        ((122, 134, 128, 255), (218, 76, 62, 255), (242, 164, 126, 255)),   # Pirarucu (red tail!)
        ((118, 178, 212, 255), (192, 236, 255, 255), (248, 220, 96, 255)),  # Peixe-Boi Místico
    ]
    for i, (body, belly, accent) in enumerate(fish_palettes):
        ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
        d.ellipse([2, 5, 11, 11], fill=body)
        d.rectangle([4, 8, 10, 10], fill=belly)
        d.polygon([(10, 8), (14, 4), (14, 12)], fill=accent)
        put_px(ic, 4, 7, (24, 24, 24, 255))
        if i == 1:  # Tucunaré stripes
            for x in (6, 8):
                d.line([x, 6, x, 9], fill=accent)
        if i == 3:  # Mystic aura sparkle
            put_px(ic, 7, 3, accent); put_px(ic, 9, 12, accent)
        place(8 + i, ic)

    # 12: Açaí (cluster of deep purple berries)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.line([8, 2, 8, 5], fill=(64, 142, 58, 255))
    for bx, by in [(6, 6), (9, 6), (5, 9), (8, 9), (10, 9), (7, 11), (9, 11)]:
        d.ellipse([bx - 1, by - 1, bx + 1, by + 1], fill=(78, 28, 108, 255))
        put_px(ic, bx, by - 1, (146, 78, 178, 255))
    place(12, ic)

    # 13: Cupuaçu (velvety brown pod with creamy pulp highlight)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([3, 3, 12, 13], fill=(138, 86, 44, 255))
    d.ellipse([5, 5, 10, 10], fill=(172, 114, 64, 255))
    d.line([8, 2, 8, 4], fill=(64, 126, 52, 255))
    place(13, ic)

    # 14: Guaraná Silvestre (iconic red berry with white flesh & black seed "eye")
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([3, 3, 12, 13], fill=(214, 46, 42, 255))
    d.ellipse([5, 5, 10, 11], fill=(248, 244, 232, 255))
    d.ellipse([6, 6, 9, 9], fill=(34, 24, 22, 255))
    put_px(ic, 7, 7, (255, 255, 255, 255))
    place(14, ic)

    # 15: Mandioca (cassava root)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.polygon([(3, 11), (6, 6), (12, 4), (13, 7), (8, 12)], fill=(154, 108, 66, 255))
    d.line([5, 10, 11, 6], fill=(224, 206, 168, 255))
    place(15, ic)

    # 16..19: Seed packets
    seed_colors = [(108, 48, 142, 255), (156, 102, 54, 255), (212, 56, 48, 255), (176, 146, 92, 255)]
    for i, sc in enumerate(seed_colors):
        ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
        d.rectangle([3, 2, 12, 13], fill=(226, 206, 164, 255))
        d.rectangle([3, 2, 12, 4], fill=sc)
        d.ellipse([5, 6, 10, 11], fill=sc)
        place(16 + i, ic)

    # 20: Tigela de Açaí
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.chord([2, 5, 13, 14], 0, 180, fill=(168, 102, 56, 255))
    d.ellipse([3, 5, 12, 9], fill=(92, 32, 124, 255))
    put_px(ic, 6, 6, (246, 226, 112, 255)); put_px(ic, 9, 7, (226, 64, 72, 255))
    place(20, ic)

    # 21: Tacacá (cuia bowl with golden tucupi broth & shrimp)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.chord([2, 5, 13, 14], 0, 180, fill=(76, 48, 32, 255))
    d.ellipse([3, 5, 12, 9], fill=(238, 194, 58, 255))
    d.rectangle([5, 6, 7, 7], fill=(236, 102, 74, 255))
    d.rectangle([8, 6, 10, 7], fill=(56, 148, 64, 255))
    put_px(ic, 7, 3, (230, 236, 240, 255))
    place(21, ic)

    # 22: Suco de Cupuaçu (tall creamy tropical glass)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.rectangle([5, 4, 10, 13], fill=(244, 226, 174, 255))
    d.rectangle([5, 4, 10, 5], fill=(255, 250, 234, 255))
    d.line([9, 2, 8, 5], fill=(66, 168, 74, 255))
    place(22, ic)

    # 23: Peixe no Tucupi (plate with golden broth & roasted fish)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([2, 5, 13, 13], fill=(236, 226, 208, 255))
    d.ellipse([3, 6, 12, 12], fill=(236, 192, 62, 255))
    d.ellipse([4, 7, 10, 10], fill=(182, 114, 62, 255))
    put_px(ic, 10, 8, (54, 144, 64, 255))
    place(23, ic)

    # 24: Apito do Barqueiro (carved river wood & emerald whistle)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.rectangle([3, 6, 12, 10], fill=(164, 108, 56, 255))
    d.rectangle([9, 4, 13, 10], fill=(232, 188, 72, 255))
    d.rectangle([5, 7, 8, 9], fill=(54, 184, 132, 255))
    put_px(ic, 11, 6, (44, 30, 20, 255))
    place(24, ic)

    # 25: Guaraná Dourado (radiant golden star-fruit-tier relic berry!)
    ic = draw_icon_canvas(); d = ImageDraw.Draw(ic)
    d.ellipse([2, 2, 13, 14], fill=(248, 198, 42, 255))
    d.ellipse([4, 4, 11, 12], fill=(255, 240, 142, 255))
    d.ellipse([6, 6, 9, 9], fill=(208, 54, 44, 255))
    put_px(ic, 7, 7, (255, 255, 255, 255))
    for sx, sy in [(2, 2), (13, 3), (3, 13), (12, 12)]:
        put_px(ic, sx, sy, (255, 250, 200, 255))
    place(25, ic)

    sheet.save(OBJECTS_DIR / "amazonia_objects.png")
    print("Generated objects sheet:", OBJECTS_DIR / "amazonia_objects.png")


# ============================================================================
# 3. CROPS SPRITESHEET (128x128: 4 crop rows x 6 stages of 16x32px)
# ============================================================================
def generate_crops_sheet():
    sheet = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    crop_specs = [
        ("Acai", (84, 32, 118, 255)),
        ("Cupuacu", (152, 98, 52, 255)),
        ("Guarana", (216, 48, 44, 255)),
        ("Mandioca", (214, 186, 132, 255)),
    ]
    for row, (_, fruit_col) in enumerate(crop_specs):
        for stage in range(6):
            cell = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
            d = ImageDraw.Draw(cell)
            if stage == 0:
                d.ellipse([6, 25, 9, 28], fill=(142, 102, 58, 255))
            elif stage == 1:
                d.line([8, 28, 8, 22], fill=(64, 152, 68, 255), width=2)
                d.ellipse([5, 20, 8, 23], fill=(82, 174, 78, 255))
                d.ellipse([8, 20, 11, 23], fill=(82, 174, 78, 255))
            elif stage == 2:
                d.line([8, 28, 8, 16], fill=(56, 138, 58, 255), width=2)
                d.ellipse([3, 14, 12, 22], fill=(68, 160, 72, 255))
            elif stage == 3:
                d.line([8, 29, 8, 11], fill=(52, 128, 54, 255), width=2)
                d.ellipse([2, 9, 13, 20], fill=(58, 150, 64, 255))
            else:
                d.line([8, 29, 8, 8], fill=(46, 116, 48, 255), width=2)
                d.ellipse([1, 5, 14, 19], fill=(54, 146, 62, 255))
                d.ellipse([3, 7, 12, 15], fill=(72, 168, 76, 255))
                # Fruit ready on stages 4 & 5
                for fx, fy in [(4, 11), (10, 10), (7, 14)]:
                    d.ellipse([fx, fy, fx + 2, fy + 2], fill=fruit_col)
            outline_alpha(cell)
            sheet.paste(cell, (stage * 16, row * 32), cell)
    sheet.save(CROPS_DIR / "amazonia_crops.png")
    print("Generated crops sheet:", CROPS_DIR / "amazonia_crops.png")


# ============================================================================
# 4. NPC PORTRAITS (128x192) & CHARACTER SPRITES (64x128)
# ============================================================================
NPCS = {
    "Iara": {
        "skin": (196, 142, 104), "hair": (38, 26, 24), "outfit": (42, 132, 86),
        "accent": (224, 68, 72), "pants": (76, 62, 48), "hair_style": "long_flower", "elder": False
    },
    "Caua": {
        "skin": (182, 126, 88), "hair": (30, 24, 24), "outfit": (62, 112, 68),
        "accent": (218, 156, 54), "pants": (68, 54, 42), "hair_style": "spiky", "elder": False
    },
    "Taina": {
        "skin": (188, 132, 94), "hair": (34, 24, 22), "outfit": (192, 88, 54),
        "accent": (242, 208, 126), "pants": (92, 54, 40), "hair_style": "braid", "elder": False
    },
    "Benedito": {
        "skin": (166, 114, 80), "hair": (212, 212, 218), "outfit": (222, 214, 192),
        "accent": (58, 122, 178), "pants": (62, 74, 92), "hair_style": "hat_beard", "elder": True
    },
    "Jurema": {
        "skin": (176, 122, 86), "hair": (218, 214, 222), "outfit": (124, 68, 138),
        "accent": (72, 168, 86), "pants": (82, 56, 94), "hair_style": "bun", "elder": True
    },
}


def draw_portrait_frame(spec, expr):
    # Draw on 32x32 pixel-art grid then upscale 2x nearest to 64x64 for crisp authentic Stardew pixel art
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    skin = spec["skin"] + (255,)
    skin_s = shade(spec["skin"], 0.85)
    hair = spec["hair"] + (255,)
    hair_h = shade(spec["hair"], 1.25)
    outfit = spec["outfit"] + (255,)
    accent = spec["accent"] + (255,)

    # Shoulders / torso
    d.rounded_rectangle([6, 22, 25, 31], radius=4, fill=outfit, outline=(30, 22, 18, 255))
    d.rectangle([13, 20, 18, 24], fill=skin_s)
    # Scarf / accent collar
    d.rectangle([10, 23, 21, 26], fill=accent)

    # Back hair for long/braid
    if spec["hair_style"] in ("long_flower", "braid"):
        d.rounded_rectangle([7, 8, 24, 25], radius=4, fill=hair, outline=(24, 18, 16, 255))

    # Head
    d.rounded_rectangle([9, 7, 22, 21], radius=5, fill=skin, outline=(36, 24, 18, 255))

    # Hair top / hat
    if spec["hair_style"] == "hat_beard":
        d.ellipse([5, 5, 26, 11], fill=(214, 178, 96, 255), outline=(92, 68, 32, 255))
        d.rounded_rectangle([9, 2, 22, 9], radius=3, fill=(224, 190, 108, 255), outline=(92, 68, 32, 255))
        d.rectangle([9, 7, 22, 9], fill=accent)
        # Silver beard
        d.rounded_rectangle([10, 16, 21, 22], radius=3, fill=hair, outline=(96, 96, 104, 255))
    elif spec["hair_style"] == "bun":
        d.ellipse([12, 2, 19, 8], fill=hair, outline=(72, 72, 78, 255))
        d.rounded_rectangle([8, 6, 23, 12], radius=3, fill=hair, outline=(72, 72, 78, 255))
        put_px(img, 18, 4, accent); put_px(img, 19, 5, accent)
    else:
        d.rounded_rectangle([8, 5, 23, 12], radius=3, fill=hair, outline=(20, 14, 14, 255))
        d.line([11, 7, 19, 7], fill=hair_h)
        if spec["hair_style"] == "long_flower":
            d.ellipse([19, 6, 23, 10], fill=accent, outline=(96, 24, 28, 255))
            put_px(img, 21, 8, (250, 226, 92, 255))
        elif spec["hair_style"] == "braid":
            d.rectangle([20, 16, 23, 27], fill=hair)
            put_px(img, 21, 24, accent); put_px(img, 22, 24, accent)

    # Eyes & expression
    eye_col = (34, 26, 22, 255)
    if expr == 1:  # Happy
        d.line([11, 14, 13, 13], fill=eye_col); d.line([18, 13, 20, 14], fill=eye_col)
        d.arc([13, 16, 18, 19], 0, 180, fill=(138, 54, 48, 255))
    elif expr == 2:  # Sad
        d.rectangle([11, 13, 13, 15], fill=eye_col); d.rectangle([18, 13, 20, 15], fill=eye_col)
        d.arc([13, 18, 18, 20], 180, 360, fill=(112, 54, 48, 255))
    elif expr == 3:  # Excited / Unique
        d.rectangle([11, 12, 13, 15], fill=eye_col); d.rectangle([18, 12, 20, 15], fill=eye_col)
        put_px(img, 12, 13, (255, 255, 255, 255)); put_px(img, 19, 13, (255, 255, 255, 255))
        d.ellipse([14, 16, 17, 19], fill=(168, 66, 62, 255))
    elif expr == 4:  # Blush
        d.rectangle([11, 13, 13, 15], fill=eye_col); d.rectangle([18, 13, 20, 15], fill=eye_col)
        d.rectangle([10, 16, 12, 17], fill=(238, 132, 138, 255))
        d.rectangle([19, 16, 21, 17], fill=(238, 132, 138, 255))
        d.line([14, 18, 17, 18], fill=(148, 62, 58, 255))
    elif expr == 5:  # Annoyed
        d.line([11, 12, 13, 13], fill=eye_col); d.line([18, 13, 20, 12], fill=eye_col)
        d.rectangle([11, 14, 13, 15], fill=eye_col); d.rectangle([18, 14, 20, 15], fill=eye_col)
        d.line([14, 18, 17, 18], fill=(112, 48, 44, 255))
    else:  # Neutral
        d.rectangle([11, 13, 13, 15], fill=eye_col); d.rectangle([18, 13, 20, 15], fill=eye_col)
        put_px(img, 12, 13, (255, 255, 255, 255)); put_px(img, 19, 13, (255, 255, 255, 255))
        d.line([14, 18, 17, 18], fill=(138, 62, 54, 255))

    return img.resize((64, 64), Image.Resampling.NEAREST)


def draw_character_sprite(spec):
    # 64x128: 4 cols (walk frames) x 4 rows (0=Down, 1=Right, 2=Up, 3=Left) of 16x32
    sheet = Image.new("RGBA", (64, 128), (0, 0, 0, 0))
    skin = spec["skin"] + (255,)
    hair = spec["hair"] + (255,)
    outfit = spec["outfit"] + (255,)
    accent = spec["accent"] + (255,)
    pants = spec["pants"] + (255,)

    for direction in range(4):
        for frame in range(4):
            cell = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
            d = ImageDraw.Draw(cell)
            bob = -1 if frame in (1, 3) else 0
            leg_off = 1 if frame == 1 else (-1 if frame == 3 else 0)

            # Legs
            d.rectangle([5, 24 + bob, 7, 29 + max(0, leg_off)], fill=pants)
            d.rectangle([8, 24 + bob, 10, 29 + max(0, -leg_off)], fill=pants)
            # Torso
            d.rectangle([4, 16 + bob, 11, 24 + bob], fill=outfit)
            d.rectangle([5, 17 + bob, 10, 19 + bob], fill=accent)
            # Arms
            d.rectangle([3, 17 + bob, 4, 22 + bob], fill=skin)
            d.rectangle([11, 17 + bob, 12, 22 + bob], fill=skin)
            # Head
            d.rectangle([4, 7 + bob, 11, 15 + bob], fill=skin)
            # Hair
            if spec["hair_style"] == "hat_beard":
                d.rectangle([2, 6 + bob, 13, 8 + bob], fill=(214, 178, 96, 255))
                d.rectangle([4, 4 + bob, 11, 7 + bob], fill=(224, 190, 108, 255))
                if direction != 2:
                    d.rectangle([5, 13 + bob, 10, 16 + bob], fill=hair)
            else:
                d.rectangle([4, 5 + bob, 11, 9 + bob], fill=hair)
                if direction == 2 or spec["hair_style"] in ("long_flower", "braid"):
                    d.rectangle([4, 8 + bob, 11, 16 + bob], fill=hair)
                if spec["hair_style"] == "long_flower":
                    put_px(cell, 10, 7 + bob, accent)
            # Eyes (not when facing up)
            if direction == 0:
                put_px(cell, 6, 11 + bob, (28, 22, 18, 255))
                put_px(cell, 9, 11 + bob, (28, 22, 18, 255))
            elif direction == 1:
                put_px(cell, 9, 11 + bob, (28, 22, 18, 255))
            elif direction == 3:
                put_px(cell, 6, 11 + bob, (28, 22, 18, 255))

            outline_alpha(cell)
            sheet.paste(cell, (frame * 16, direction * 32), cell)
    return sheet


def generate_npcs_art():
    for name, spec in NPCS.items():
        p_sheet = Image.new("RGBA", (128, 192), (0, 0, 0, 0))
        for expr in range(6):
            fr = draw_portrait_frame(spec, expr)
            p_sheet.paste(fr, ((expr % 2) * 64, (expr // 2) * 64), fr)
        p_sheet.save(PORTRAITS_DIR / f"{name}.png")

        s_sheet = draw_character_sprite(spec)
        s_sheet.save(CHARS_DIR / f"{name}.png")
    print("Generated 5 NPC portraits & sprites.")


# ============================================================================
# 5. MONSTER SPRITES (64x96: 4 cols x 4 rows of 16x24px)
# ============================================================================
def generate_monster_sprites():
    monster_specs = {
        "BesouroHercules": ((42, 168, 92, 255), (112, 232, 148, 255), (242, 206, 62, 255)),
        "AranhaNevoa": ((126, 184, 212, 255), (210, 238, 248, 255), (236, 72, 92, 255)),
        "EspiritoBoitata": ((242, 112, 36, 255), (254, 224, 92, 255), (116, 234, 255, 255)),
        "PiranhaIgapo": ((64, 134, 212, 255), (146, 212, 248, 255), (246, 86, 86, 255)),
        "SapoFlecha": ((236, 198, 44, 255), (56, 178, 94, 255), (38, 38, 44, 255)),
    }
    for name, (c1, c2, eye) in monster_specs.items():
        sheet = Image.new("RGBA", (64, 96), (0, 0, 0, 0))
        for row in range(4):
            for col in range(4):
                cell = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
                d = ImageDraw.Draw(cell)
                hop = -2 if col in (1, 3) else 0
                d.ellipse([2, 8 + hop, 13, 19 + hop], fill=c1)
                d.ellipse([4, 10 + hop, 11, 15 + hop], fill=c2)
                put_px(cell, 5, 13 + hop, eye)
                put_px(cell, 10, 13 + hop, eye)
                outline_alpha(cell)
                sheet.paste(cell, (col * 16, row * 24), cell)
        sheet.save(MONSTERS_DIR / f"{name}.png")
    print("Generated 5 monster sprites.")


# ============================================================================
# 6. TMX MAP BUILDER (Stardew Valley 1.6 xTile-compatible CSV TMX)
# ============================================================================
def write_tmx(path, width, height, layers, map_props=None, tile_actions=None):
    """
    layers: dict of layer_name -> 2D list [height][width] of 0-based tile IDs (or -1 for empty).
    tile_actions: dict of layer_name -> list of (tx, ty, {prop_name: prop_val})
    """
    map_props = map_props or {}
    tile_actions = tile_actions or {}

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<map version="1.5" tiledversion="1.5.0" orientation="orthogonal" renderorder="right-down" '
        f'width="{width}" height="{height}" tilewidth="16" tileheight="16" infinite="0" nextlayerid="12" nextobjectid="100">',
    ]
    if map_props:
        lines.append(' <properties>')
        for k, v in map_props.items():
            lines.append(f'  <property name="{k}" value="{v}"/>')
        lines.append(' </properties>')

    lines.append(' <tileset firstgid="1" name="amazonia_tiles" tilewidth="16" tileheight="16" tilecount="256" columns="16">')
    lines.append('  <image source="amazonia_tiles.png" width="256" height="256"/>')
    for wid in sorted(WATER_TILE_IDS):
        lines.append(f'  <tile id="{wid}">')
        lines.append('   <properties>')
        lines.append('    <property name="Water" value="T"/>')
        lines.append('   </properties>')
        lines.append('  </tile>')
    lines.append(' </tileset>')

    layer_order = ["Back", "Buildings", "Paths", "Front", "AlwaysFront"]
    lid = 1
    oid = 1
    for lname in layer_order:
        grid = layers.get(lname) or [[-1] * width for _ in range(height)]
        lines.append(f' <layer id="{lid}" name="{lname}" width="{width}" height="{height}">')
        lines.append('  <data encoding="csv">')
        for y in range(height):
            row_vals = [str(grid[y][x] + 1 if grid[y][x] >= 0 else 0) for x in range(width)]
            suffix = "," if y < height - 1 else ""
            lines.append(",".join(row_vals) + suffix)
        lines.append('  </data>')
        lines.append(' </layer>')
        lid += 1

        objs = tile_actions.get(lname, [])
        if objs:
            lines.append(f' <objectgroup id="{lid}" name="{lname}">')
            for tx, ty, props in objs:
                lines.append(f'  <object id="{oid}" name="TileData" x="{tx * 16}" y="{ty * 16}" width="16" height="16">')
                lines.append('   <properties>')
                for pk, pv in props.items():
                    lines.append(f'    <property name="{pk}" value="{pv}"/>')
                lines.append('   </properties>')
                lines.append('  </object>')
                oid += 1
            lines.append(' </objectgroup>')
        else:
            lines.append(f' <objectgroup id="{lid}" name="{lname}"/>')
        lid += 1

    lines.append('</map>')
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def empty_grid(w, h, fill=-1):
    return [[fill for _ in range(w)] for _ in range(h)]


def draw_house(bld, frt, x0, y0, door_dx=2, museum=False):
    # 5 wide x 4 tall building: rows y0..y0+1 roof (Front/Buildings), y0+2..y0+3 walls (Buildings)
    for dx in range(5):
        r_top = 19 if dx == 0 else (21 if dx == 4 else 20)
        r_bot = 22 if dx == 0 else (24 if dx == 4 else 23)
        frt[y0][x0 + dx] = r_top
        bld[y0 + 1][x0 + dx] = r_bot
        wall_t = 25 if museum else 16
        win_t = 26 if museum else 17
        door_t = 27 if museum else 18
        bld[y0 + 2][x0 + dx] = win_t if dx in (1, 3) else wall_t
        bld[y0 + 3][x0 + dx] = door_t if dx == door_dx else wall_t


def draw_samauma(bld, frt, tx, ty):
    # 2-wide trunk at (tx,ty)..(tx+1,ty), 3x2 canopy above on Front
    bld[ty][tx] = 32
    bld[ty][tx + 1] = 33
    if ty - 2 >= 0 and tx - 1 >= 0 and tx + 1 < len(frt[0]):
        frt[ty - 2][tx - 1] = 34
        frt[ty - 2][tx] = 35
        frt[ty - 2][tx + 1] = 36
        frt[ty - 1][tx - 1] = 37
        frt[ty - 1][tx] = 38
        frt[ty - 1][tx + 1] = 39


def build_vila_igarape():
    w, h = 36, 28
    rng = random.Random(101)
    back = [[0 if rng.random() > 0.18 else 1 for _ in range(w)] for _ in range(h)]
    bld = empty_grid(w, h)
    frt = empty_grid(w, h)

    # Southern Amazonian river (rows 22..27) + sand bank (row 21)
    for x in range(w):
        back[21][x] = 4
        for y in range(22, h):
            back[y][x] = 7 if (x + y) % 9 == 0 else (5 if (x + y) % 2 == 0 else 6)

    # Central wooden boardwalk pier into the river (x=17..18, y=20..24)
    for y in range(20, 25):
        back[y][17] = 9
        back[y][18] = 9
    # Moored Canoe beside the pier at y=24, x=19..21
    bld[24][19] = 48; bld[24][20] = 49; bld[24][21] = 50
    bld[22][16] = 51  # Pier sign

    # Main mossy pathways connecting pier -> plaza -> houses -> museum -> northern forest gate
    for y in range(1, 21):
        back[y][17] = 3; back[y][18] = 3
    for x in range(5, 31):
        back[13][x] = 3; back[14][x] = 3
        back[19][x] = 3
    # Central plaza (x=14..21, y=11..16)
    for y in range(11, 17):
        for x in range(14, 22):
            back[y][x] = 11

    # Perimeter forest border (leaving north forest exit x=16..19 open!)
    for x in range(w):
        if x not in (16, 17, 18, 19):
            bld[0][x] = 40
            bld[1][x] = 40 if x % 2 == 0 else 42
    for y in range(21):
        bld[y][0] = 40
        bld[y][w - 1] = 40

    # Forest Gate archway at north exit (x=16, 19, y=1)
    bld[1][16] = 46; bld[1][19] = 47

    # Casa da Memória (Mini Museu) — prominent north-west of plaza (x=6..10, y=5..8, door at 8,8)
    draw_house(bld, frt, 6, 5, door_dx=2, museum=True)
    for y in range(9, 14):
        back[y][8] = 3

    # 5 NPC Palafita Houses
    # Casa Iara (x=23..27, y=5..8, door at 25,8)
    draw_house(bld, frt, 23, 5, door_dx=2)
    for y in range(9, 14):
        back[y][25] = 3
    # Casa Cauã (x=29..33, y=5..8, door at 31,8)
    draw_house(bld, frt, 29, 5, door_dx=2)
    for y in range(9, 14):
        back[y][31] = 3
    # Casa Tainá (x=5..9, y=15..18, door at 7,18)
    draw_house(bld, frt, 5, 15, door_dx=2)
    # Casa Mestre Benedito (x=22..26, y=15..18, door at 24,18)
    draw_house(bld, frt, 22, 15, door_dx=2)
    # Casa Dona Jurema (x=28..32, y=15..18, door at 30,18)
    draw_house(bld, frt, 28, 15, door_dx=2)

    # Tainá's Amazonian Market Stall in plaza (x=12..14, y=10)
    bld[10][12] = 52; bld[10][13] = 53; bld[10][14] = 54

    # Decorative Samaúma trees & glowing Amazonian flowers
    for tx, ty in [(2, 6), (2, 15), (12, 4), (20, 4)]:
        draw_samauma(bld, frt, tx, ty)
    for fx, fy in [(15, 11), (20, 11), (11, 14), (21, 14), (15, 20), (20, 20)]:
        bld[fy][fx] = 41

    warps = " ".join([
        # North exit -> Floresta da Samaúma
        "17 0 Glenda.EcosDaAmazonia_Floresta 21 34",
        "18 0 Glenda.EcosDaAmazonia_Floresta 22 34",
        # Museum door -> Casa da Memória
        "8 8 Glenda.EcosDaAmazonia_MiniMuseu 9 12",
        # 5 NPC Houses
        "25 8 Glenda.EcosDaAmazonia_CasaIara 6 10",
        "31 8 Glenda.EcosDaAmazonia_CasaCaua 6 10",
        "7 18 Glenda.EcosDaAmazonia_CasaTaina 6 10",
        "24 18 Glenda.EcosDaAmazonia_CasaBenedito 6 10",
        "30 18 Glenda.EcosDaAmazonia_CasaJurema 6 10",
    ])

    actions = {
        "Buildings": [
            (19, 24, {"Action": "Glenda.EcosDaAmazonia_BoatReturn"}),
            (20, 24, {"Action": "Glenda.EcosDaAmazonia_BoatReturn"}),
            (16, 22, {"Action": "Glenda.EcosDaAmazonia_BoatReturn"}),
            (13, 10, {"Action": "OpenShop Glenda.EcosDaAmazonia_ShopTaina"}),
            (12, 10, {"Action": "OpenShop Glenda.EcosDaAmazonia_ShopTaina"}),
            (14, 10, {"Action": "OpenShop Glenda.EcosDaAmazonia_ShopTaina"}),
        ]
    }
    write_tmx(
        MAPS_DIR / "VilaIgarape.tmx",
        w, h,
        {"Back": back, "Buildings": bld, "Front": frt},
        map_props={"Outdoors": "T", "Warp": warps, "Music": "tropical_island_day"},
        tile_actions=actions,
    )


def build_casa_da_memoria():
    w, h = 19, 14
    back = [[14 for _ in range(w)] for _ in range(h)]
    bld = empty_grid(w, h)
    frt = empty_grid(w, h)

    # Interior walls (rows 0..2) and border walls
    for x in range(w):
        bld[0][x] = 29
        bld[1][x] = 26 if x in (4, 9, 14) else 25
        bld[2][x] = 25
        bld[h - 1][x] = 28 if x not in (8, 9, 10) else -1
    for y in range(h):
        bld[y][0] = 28
        bld[y][w - 1] = 28

    # Marajoara ceremonial carpet down center aisle
    for y in range(4, 13):
        back[y][8] = 15; back[y][9] = 15; back[y][10] = 15
    back[13][9] = 31  # Exit mat

    # Central Guaraná Dourado Altar at (9, 4)
    bld[4][9] = 59

    # Curator counter at (8..10, 10) for easy interaction
    bld[10][6] = 56; bld[10][7] = 57; bld[10][8] = 58
    # Bookshelves on walls
    bld[3][2] = 63; bld[3][16] = 63

    # Exact 12 pedestals matching MuseumCatalog.cs coordinates
    pedestals = [
        (3, 5), (5, 5), (7, 5), (11, 5), (13, 5), (15, 5),
        (3, 8), (5, 8), (7, 8), (11, 8), (13, 8), (15, 8),
    ]
    actions_list = [
        (6, 10, {"Action": "Glenda.EcosDaAmazonia_OpenMuseum"}),
        (7, 10, {"Action": "Glenda.EcosDaAmazonia_OpenMuseum"}),
        (8, 10, {"Action": "Glenda.EcosDaAmazonia_OpenMuseum"}),
        (9, 4, {"Action": "Glenda.EcosDaAmazonia_InspectGuaranaAltar"}),
    ]
    for px, py in pedestals:
        bld[py][px] = 55
        actions_list.append((px, py, {"Action": "Glenda.EcosDaAmazonia_OpenMuseum"}))

    warps = "8 13 Glenda.EcosDaAmazonia_VilaIgarape 8 9 9 13 Glenda.EcosDaAmazonia_VilaIgarape 8 9 10 13 Glenda.EcosDaAmazonia_VilaIgarape 8 9"
    write_tmx(
        MAPS_DIR / "CasaDaMemoria.tmx",
        w, h,
        {"Back": back, "Buildings": bld, "Front": frt},
        map_props={"Warp": warps, "Music": "libraryTheme"},
        tile_actions={"Buildings": actions_list},
    )


def build_floresta_da_samauma():
    w, h = 44, 36
    rng = random.Random(202)
    back = [[2 if rng.random() > 0.25 else 0 for _ in range(w)] for _ in range(h)]
    bld = empty_grid(w, h)
    frt = empty_grid(w, h)

    # Winding Amazonian igarapé river across middle-east for fishing (Water=T)
    for y in range(4, 30):
        cx = int(31 + 4 * math.sin(y * 0.25))
        for dx in range(-2, 3):
            x = cx + dx
            if 2 <= x < w - 2:
                back[y][x] = 7 if (x + y) % 11 == 0 else (5 if (x + y) % 2 == 0 else 6)
        # Sandy banks
        if cx - 3 >= 2:
            back[y][cx - 3] = 4
        if cx + 3 < w - 2:
            back[y][cx + 3] = 4

    # Wooden footbridge crossing the igarapé at y=17..18
    for x in range(25, 39):
        back[17][x] = 8
        back[18][x] = 8

    # Main mossy trail from south gate (x=21..22, y=35) through monster clearings
    for y in range(6, h):
        back[y][21] = 3; back[y][22] = 3
    for x in range(8, 38):
        back[17][x] = 3 if back[17][x] != 8 else 8
        back[18][x] = 3 if back[18][x] != 8 else 8
    for y in range(8, 28):
        back[y][10] = 3; back[y][11] = 3

    # Clear open combat arenas (no obstacles) for monster spawning:
    # Arena 1: x=6..16, y=20..30 | Arena 2: x=6..18, y=5..14 | Arena 3: x=18..26, y=6..14 | Arena 4: x=35..41, y=8..26
    # Perimeter impenetrable jungle border (south exit x=20..23 open)
    for x in range(w):
        bld[0][x] = 40; bld[1][x] = 40
        if x not in (20, 21, 22, 23):
            bld[h - 1][x] = 40
    for y in range(h):
        bld[y][0] = 40; bld[y][1] = 40
        bld[y][w - 1] = 40; bld[y][w - 2] = 40

    # South archway back to Vila Igarapé
    bld[h - 2][20] = 46; bld[h - 2][23] = 47

    # Iconic Samaúma trees & rainforest rocks/flowers outside walkways
    for tx, ty in [(4, 5), (16, 4), (24, 5), (4, 15), (4, 28), (15, 29), (26, 28), (39, 6), (39, 28)]:
        draw_samauma(bld, frt, tx, ty)
    for rx, ry in [(7, 16), (14, 16), (19, 25), (24, 22), (37, 14)]:
        if back[ry][rx] not in WATER_TILE_IDS:
            bld[ry][rx] = 43
    for fx, fy in [(9, 10), (15, 11), (19, 10), (9, 24), (16, 26), (38, 19)]:
        if back[fy][fx] not in WATER_TILE_IDS and bld[fy][fx] == -1:
            bld[fy][fx] = 41

    warps = " ".join([
        "20 35 Glenda.EcosDaAmazonia_VilaIgarape 17 1",
        "21 35 Glenda.EcosDaAmazonia_VilaIgarape 17 1",
        "22 35 Glenda.EcosDaAmazonia_VilaIgarape 18 1",
        "23 35 Glenda.EcosDaAmazonia_VilaIgarape 18 1",
    ])
    write_tmx(
        MAPS_DIR / "FlorestaDaSamauma.tmx",
        w, h,
        {"Back": back, "Buildings": bld, "Front": frt},
        map_props={"Outdoors": "T", "Warp": warps, "Music": "woodsTheme"},
    )


def build_npc_houses():
    houses = [
        ("CasaIara.tmx", 25, 9, 13),
        ("CasaCaua.tmx", 31, 9, 12),
        ("CasaTaina.tmx", 7, 19, 13),
        ("CasaBenedito.tmx", 24, 19, 12),
        ("CasaJurema.tmx", 30, 19, 13),
    ]
    w, h = 14, 12
    for fname, ret_x, ret_y, floor_tile in houses:
        back = [[floor_tile for _ in range(w)] for _ in range(h)]
        bld = empty_grid(w, h)
        frt = empty_grid(w, h)

        for x in range(w):
            bld[0][x] = 29
            bld[1][x] = 30 if x in (4, 9) else 28
            bld[2][x] = 28
            if x not in (6, 7):
                bld[h - 1][x] = 28
        for y in range(h):
            bld[y][0] = 28
            bld[y][w - 1] = 28

        # Cozy marajoara rug & furniture
        for y in range(6, 9):
            for x in range(5, 9):
                back[y][x] = 15
        back[h - 1][6] = 31; back[h - 1][7] = 31
        bld[3][2] = 60; bld[4][2] = 61   # Bed
        bld[3][10] = 63; bld[3][11] = 63 # Bookshelf/herbs
        bld[5][9] = 62                   # Table

        warps = f"6 11 Glenda.EcosDaAmazonia_VilaIgarape {ret_x} {ret_y} 7 11 Glenda.EcosDaAmazonia_VilaIgarape {ret_x} {ret_y}"
        write_tmx(
            MAPS_DIR / fname,
            w, h,
            {"Back": back, "Buildings": bld, "Front": frt},
            map_props={"Warp": warps, "Music": "jaunty"},
        )


def main():
    generate_tilesheet()
    generate_objects_sheet()
    generate_crops_sheet()
    generate_npcs_art()
    generate_monster_sprites()
    build_vila_igarape()
    build_casa_da_memoria()
    build_floresta_da_samauma()
    build_npc_houses()
    print("ALL ASSETS & MAPS GENERATED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
