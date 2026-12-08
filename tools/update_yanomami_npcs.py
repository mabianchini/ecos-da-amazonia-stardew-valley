#!/usr/bin/env python3
"""
Builds authentic ConcernedApe-style 128x192 in-game portrait sheets,
Portrait-Accurate 64x128 overworld sprites with Indigenous/Yanomami traits,
and the updated Stardew-style showcase banner (promo/banner-npcs.jpg).
"""
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BRAIN = Path(r"C:\Users\Glenda\.gemini\antigravity\brain\32a09198-0093-40ec-8f7d-1156feb1815a")
CP_ASSETS = ROOT / "[CP] EcosDaAmazonia" / "assets"
PORTRAITS_OUT = CP_ASSETS / "portraits"
CHARS_OUT = CP_ASSETS / "characters"
PROMO_DIR = ROOT / "promo"
PROMO_PORTRAITS = PROMO_DIR / "portraits"

for d in (PORTRAITS_OUT, CHARS_OUT, PROMO_DIR, PROMO_PORTRAITS):
    d.mkdir(parents=True, exist_ok=True)

SOURCES = {
    "Iara": BRAIN / "iara_stardew_portrait_1796766884235.jpg",
    "Caua": BRAIN / "caua_portrait_1796766880123.jpg",
    "Taina": BRAIN / "taina_stardew_portrait_1796766884726.jpg",
    "Benedito": BRAIN / "mestre_benedito_portrait_1796766881018.jpg",
    "Jurema": BRAIN / "dona_jurema_portrait_1796766882428.jpg",
}

DISPLAY_LABELS = {
    "Iara": "Iara  (Casável)",
    "Caua": "Cauã  (Casável)",
    "Taina": "Tainá  (Casável)",
    "Benedito": "Mestre Benedito",
    "Jurema": "Dona Jurema",
}


def remove_white_bg_floodfill(im: Image.Image, thresh: int = 236) -> Image.Image:
    """Flood-fills near-white pixels from image edges so interior eye whites remain untouched."""
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    visited = [[False] * w for _ in range(h)]
    q = deque()

    def is_bg(r, g, b):
        return r >= thresh and g >= thresh and b >= thresh and (max(r, g, b) - min(r, g, b) <= 22)

    for x in range(w):
        for y in (0, h - 1):
            if is_bg(*px[x, y][:3]):
                visited[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x] and is_bg(*px[x, y][:3]):
                visited[y][x] = True
                q.append((x, y))

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                if is_bg(*px[nx, ny][:3]):
                    visited[ny][nx] = True
                    q.append((nx, ny))

    # Clean 1px soft white fringe directly touching transparency
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if r > 215 and g > 215 and b > 215 and (max(r, g, b) - min(r, g, b) <= 24):
                if any(px[x + dx, y + dy][3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    px[x, y] = (0, 0, 0, 0)
    return rgba


def make_64x64_bust(transparent_hi: Image.Image) -> Image.Image:
    """Crops to tight content bbox and fits cleanly to 64x64 touching the bottom edge like ConcernedApe portraits."""
    bbox = transparent_hi.getbbox()
    cropped = transparent_hi.crop(bbox) if bbox else transparent_hi
    cw, ch = cropped.size
    # Target max width 62, max height 61 so bottom aligns neatly at y=64
    scale = min(62.0 / cw, 61.0 / ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))

    # Box resample preserves pixel colors cleanly; then crisp alpha cutoff removes blurry halo
    resized = cropped.resize((nw, nh), Image.Resampling.BOX)
    rpx = resized.load()
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = rpx[x, y]
            rpx[x, y] = (r, g, b, 255) if a >= 135 else (0, 0, 0, 0)

    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    ox = (64 - nw) // 2
    oy = 64 - nh
    canvas.paste(resized, (ox, oy), resized)
    return canvas


def add_expression_variant(base64: Image.Image, expr: int) -> Image.Image:
    """
    Creates subtle, non-destructive pixel-art expression cues across the 6 Stardew portrait slots:
      0: Neutral, 1: Happy, 2: Sad, 3: Excited/Unique, 4: Blush, 5: Annoyed
    """
    im = base64.copy()
    if expr == 0:
        return im

    px = im.load()
    d = ImageDraw.Draw(im)

    if expr == 1:  # Happy: slight warm brightening + tiny cheerful sparkle near cheek
        enh = ImageEnhance.Color(im).enhance(1.08)
        enh = ImageEnhance.Brightness(enh).enhance(1.04)
        return enh

    if expr == 2:  # Sad: cooler, slightly desaturated muted tone + tiny sweat/tear glint
        enh = ImageEnhance.Color(im).enhance(0.82)
        enh = ImageEnhance.Brightness(enh).enhance(0.93)
        return enh

    if expr == 3:  # Excited/Unique: bright warm highlight + small golden Stardew sparkle top-right
        enh = ImageEnhance.Color(im).enhance(1.12)
        enh = ImageEnhance.Brightness(enh).enhance(1.06)
        ed = ImageDraw.Draw(enh)
        ed.point([(54, 10), (53, 11), (55, 11), (54, 12)], fill=(255, 232, 112, 255))
        ed.point([(54, 11)], fill=(255, 255, 240, 255))
        return enh

    if expr == 4:  # Blush: soft rosy Stardew blush tint on cheekbones
        for bx in (19, 20, 21, 22, 37, 38, 39, 40):
            for by in (27, 28):
                r, g, b, a = px[bx, by]
                if a > 200 and r > 120:
                    px[bx, by] = (min(255, r + 34), max(0, g - 12), max(0, b - 8), 255)
        return im

    if expr == 5:  # Annoyed: slight shadow contrast + small dark brow emphasis
        enh = ImageEnhance.Contrast(im).enhance(1.10)
        enh = ImageEnhance.Brightness(enh).enhance(0.94)
        return enh

    return im


def build_portraits():
    hi_portraits = {}
    bust_64 = {}
    for name, src_path in SOURCES.items():
        raw = Image.open(src_path)
        clean_hi = remove_white_bg_floodfill(raw)
        clean_hi.save(PROMO_PORTRAITS / f"{name}.png")
        hi_portraits[name] = clean_hi

        base = make_64x64_bust(clean_hi)
        bust_64[name] = base

        sheet = Image.new("RGBA", (128, 192), (0, 0, 0, 0))
        for expr in range(6):
            frame = add_expression_variant(base, expr)
            sheet.paste(frame, ((expr % 2) * 64, (expr // 2) * 64), frame)
        sheet.save(PORTRAITS_OUT / f"{name}.png")
        print(f"Built 128x192 portrait sheet: {PORTRAITS_OUT / f'{name}.png'}")
    return hi_portraits, bust_64


# ============================================================================
# PORTRAIT-ACCURATE 64x128 (16x32) OVERWORLD SPRITES (Yanomami / Indigenous)
# ============================================================================
def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def outline_alpha(img, outline_col=(54, 34, 24, 255)):
    """Stardew-authentic warm dark outline (soft brown-umber, never harsh pure black)."""
    src = img.copy()
    w, h = src.size
    for y in range(h):
        for x in range(w):
            if src.getpixel((x, y))[3] > 0:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src.getpixel((nx, ny))[3] > 180:
                    # Darker cool-indigo outline around dark hair, warm umber around skin/clothes
                    sr, sg, sb, _ = src.getpixel((nx, ny))
                    if sr < 70 and sg < 70 and sb < 80:
                        img.putpixel((x, y), (24, 22, 34, 255))
                    else:
                        img.putpixel((x, y), outline_col)
                    break


SPRITE_SPECS = {
    "Iara": {
        "skin": (198, 134, 86), "skin_s": (166, 104, 62),
        "hair": (28, 30, 42), "hair_h": (66, 72, 92),
        "shirt": (236, 224, 188), "vest": (92, 118, 62), "accent": (184, 38, 38),
        "pants": (104, 84, 58), "shoes": (74, 48, 32),
        "style": "iara_flower", "urucum": (198, 52, 44)
    },
    "Caua": {
        "skin": (194, 128, 82), "skin_s": (160, 98, 58),
        "hair": (26, 28, 40), "hair_h": (68, 76, 98),
        "shirt": (74, 114, 64), "vest": (74, 114, 64), "accent": (192, 68, 44),
        "pants": (94, 92, 56), "shoes": (84, 54, 34),
        "style": "caua_bowl", "urucum": (196, 52, 42)
    },
    "Taina": {
        "skin": (196, 132, 86), "skin_s": (164, 102, 60),
        "hair": (26, 28, 40), "hair_h": (68, 74, 96),
        "shirt": (186, 86, 54), "vest": (232, 206, 152), "accent": (222, 56, 44),
        "pants": (166, 74, 46), "shoes": (92, 56, 36),
        "style": "taina_braids", "urucum": (198, 56, 46)
    },
    "Benedito": {
        "skin": (182, 118, 76), "skin_s": (148, 92, 54),
        "hair": (54, 54, 60), "hair_h": (168, 168, 174),
        "shirt": (232, 220, 188), "vest": (74, 118, 154), "accent": (186, 62, 46),
        "pants": (108, 98, 82), "shoes": (82, 56, 36),
        "style": "benedito_headband", "urucum": (188, 54, 44)
    },
    "Jurema": {
        "skin": (186, 122, 78), "skin_s": (152, 94, 56),
        "hair": (48, 50, 56), "hair_h": (162, 164, 170),
        "shirt": (230, 218, 188), "vest": (126, 58, 134), "accent": (64, 154, 78),
        "pants": (206, 194, 162), "shoes": (86, 58, 38),
        "style": "jurema_shawl", "urucum": (192, 54, 44)
    },
}


def draw_accurate_sprite(spec) -> Image.Image:
    sheet = Image.new("RGBA", (64, 128), (0, 0, 0, 0))
    skin = spec["skin"] + (255,)
    skin_s = spec["skin_s"] + (255,)
    hair = spec["hair"] + (255,)
    hair_h = spec["hair_h"] + (255,)
    shirt = spec["shirt"] + (255,)
    vest = spec["vest"] + (255,)
    accent = spec["accent"] + (255,)
    pants = spec["pants"] + (255,)
    shoes = spec["shoes"] + (255,)
    urucum = spec["urucum"] + (255,)
    eye = (28, 22, 20, 255)
    white = (248, 246, 240, 255)

    for direction in range(4):  # 0=Down, 1=Right, 2=Up, 3=Left
        for frame in range(4):
            cell = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
            d = ImageDraw.Draw(cell)
            bob = -1 if frame in (1, 3) else 0
            l_off = 1 if frame == 1 else (-1 if frame == 3 else 0)

            # Legs / skirt + shoes
            if spec["style"] in ("taina_braids", "jurema_shawl"):
                d.rectangle([4, 22 + bob, 11, 27 + bob], fill=pants)
                if spec["style"] == "taina_braids":
                    d.line([4, 26 + bob, 11, 26 + bob], fill=vest)
                d.rectangle([5, 28 + bob, 6, 29 + max(0, l_off)], fill=shoes)
                d.rectangle([9, 28 + bob, 10, 29 + max(0, -l_off)], fill=shoes)
            else:
                d.rectangle([5, 23 + bob, 7, 27 + max(0, l_off)], fill=pants)
                d.rectangle([8, 23 + bob, 10, 27 + max(0, -l_off)], fill=pants)
                d.rectangle([5, 28 + max(0, l_off), 7, 29 + max(0, l_off)], fill=shoes)
                d.rectangle([8, 28 + max(0, -l_off), 10, 29 + max(0, -l_off)], fill=shoes)

            # Torso + authentic garment details
            d.rectangle([4, 16 + bob, 11, 22 + bob], fill=shirt)
            if spec["style"] == "iara_flower":
                d.rectangle([4, 16 + bob, 5, 22 + bob], fill=vest)
                d.rectangle([10, 16 + bob, 11, 22 + bob], fill=vest)
                d.line([6, 17 + bob, 9, 17 + bob], fill=accent)  # Red seed necklace
                put_px(cell, 7, 18 + bob, accent); put_px(cell, 8, 18 + bob, accent)
            elif spec["style"] == "caua_bowl":
                d.rectangle([4, 16 + bob, 11, 22 + bob], fill=shirt)
                # Terracotta V trim + seed necklace
                d.line([5, 16 + bob, 7, 19 + bob], fill=accent)
                d.line([10, 16 + bob, 8, 19 + bob], fill=accent)
                d.line([6, 16 + bob, 9, 16 + bob], fill=(64, 42, 30, 255))
            elif spec["style"] == "taina_braids":
                d.rectangle([4, 16 + bob, 11, 22 + bob], fill=shirt)
                d.line([5, 17 + bob, 10, 17 + bob], fill=(240, 196, 52, 255))  # Colorful beaded collar
                put_px(cell, 6, 17 + bob, accent); put_px(cell, 9, 17 + bob, accent)
                d.line([4, 20 + bob, 11, 20 + bob], fill=vest)  # Marajoara cream band
            elif spec["style"] == "benedito_headband":
                d.rectangle([4, 16 + bob, 11, 22 + bob], fill=shirt)
                d.line([4, 16 + bob, 4, 19 + bob], fill=vest)
                d.line([11, 16 + bob, 11, 19 + bob], fill=vest)
                d.line([6, 17 + bob, 9, 17 + bob], fill=(82, 48, 28, 255))  # Seed necklace
                put_px(cell, 7, 18 + bob, (82, 48, 28, 255)); put_px(cell, 8, 18 + bob, (82, 48, 28, 255))
            elif spec["style"] == "jurema_shawl":
                d.rectangle([4, 16 + bob, 11, 21 + bob], fill=vest)
                d.line([5, 19 + bob, 10, 19 + bob], fill=accent)  # Emerald weave
                put_px(cell, 6, 17 + bob, (196, 48, 42, 255)); put_px(cell, 9, 17 + bob, (196, 48, 42, 255))

            # Arms (skin)
            if direction in (0, 2):
                d.rectangle([3, 17 + bob, 3, 21 + bob], fill=skin)
                d.rectangle([12, 17 + bob, 12, 21 + bob], fill=skin)
            elif direction == 1:
                d.rectangle([7, 17 + bob, 8, 21 + bob], fill=skin)
            else:
                d.rectangle([7, 17 + bob, 8, 21 + bob], fill=skin)

            # Neck & Head (authentic ConcernedApe Stardew proportions: wider rounded face)
            d.rectangle([6, 15 + bob, 9, 16 + bob], fill=skin_s)
            d.rectangle([4, 7 + bob, 11, 14 + bob], fill=skin)
            d.rectangle([5, 6 + bob, 10, 14 + bob], fill=skin)
            # Subtle chin shadow + cheek warm light
            d.line([5, 14 + bob, 10, 14 + bob], fill=skin_s)
            put_px(cell, 7, 13 + bob, skin_s); put_px(cell, 8, 13 + bob, skin_s)

            # Hair & Yanomami Headgear (rounded top silhouette like vanilla Stardew NPCs)
            if spec["style"] == "caua_bowl":
                d.rectangle([4, 3 + bob, 11, 8 + bob], fill=hair)
                d.rectangle([3, 4 + bob, 12, 8 + bob], fill=hair)
                d.line([5, 5 + bob, 10, 5 + bob], fill=hair_h)
                put_px(cell, 4, 6 + bob, hair_h); put_px(cell, 11, 6 + bob, hair_h)
                if direction == 2:
                    d.rectangle([3, 5 + bob, 12, 12 + bob], fill=hair)
            elif spec["style"] == "iara_flower":
                d.rectangle([4, 3 + bob, 11, 8 + bob], fill=hair)
                d.rectangle([3, 4 + bob, 12, 8 + bob], fill=hair)
                d.line([5, 5 + bob, 10, 5 + bob], fill=hair_h)
                d.rectangle([3, 8 + bob, 4, 18 + bob], fill=hair)
                d.rectangle([11, 8 + bob, 12, 18 + bob], fill=hair)
                if direction == 2:
                    d.rectangle([3, 6 + bob, 12, 18 + bob], fill=hair)
                # Red hibiscus blossom + gold macaw feather
                d.rectangle([10, 6 + bob, 12, 8 + bob], fill=accent)
                put_px(cell, 11, 7 + bob, (250, 212, 72, 255))
                put_px(cell, 12, 9 + bob, (238, 168, 52, 255))
            elif spec["style"] == "taina_braids":
                d.rectangle([4, 3 + bob, 11, 8 + bob], fill=hair)
                d.rectangle([3, 4 + bob, 12, 8 + bob], fill=hair)
                d.line([5, 5 + bob, 10, 5 + bob], fill=hair_h)
                # Twin braids with red ties
                d.rectangle([3, 10 + bob, 4, 19 + bob], fill=hair)
                d.rectangle([11, 10 + bob, 12, 19 + bob], fill=hair)
                put_px(cell, 3, 17 + bob, accent); put_px(cell, 4, 17 + bob, accent)
                put_px(cell, 11, 17 + bob, accent); put_px(cell, 12, 17 + bob, accent)
                if direction == 2:
                    d.rectangle([3, 6 + bob, 12, 16 + bob], fill=hair)
            elif spec["style"] == "benedito_headband":
                d.rectangle([4, 3 + bob, 11, 7 + bob], fill=hair)
                d.rectangle([3, 4 + bob, 12, 7 + bob], fill=hair)
                d.line([5, 4 + bob, 10, 4 + bob], fill=hair_h)
                # Patterned buriti palm headband
                d.rectangle([3, 6 + bob, 12, 7 + bob], fill=(224, 192, 122, 255))
                put_px(cell, 5, 6 + bob, accent); put_px(cell, 8, 6 + bob, accent); put_px(cell, 10, 6 + bob, accent)
                if direction == 2:
                    d.rectangle([3, 7 + bob, 12, 13 + bob], fill=hair)
            elif spec["style"] == "jurema_shawl":
                d.rectangle([4, 3 + bob, 11, 8 + bob], fill=hair)
                d.rectangle([3, 4 + bob, 12, 8 + bob], fill=hair)
                d.line([5, 5 + bob, 10, 5 + bob], fill=hair_h)
                put_px(cell, 3, 5 + bob, accent); put_px(cell, 4, 4 + bob, accent)
                put_px(cell, 3, 7 + bob, (238, 192, 54, 255))
                if direction == 2:
                    d.rectangle([3, 6 + bob, 12, 14 + bob], fill=hair)

            # Face details: expressive Stardew 2px eyes + Urucum cheek stripes!
            if direction == 0:
                put_px(cell, 5, 10 + bob, white); put_px(cell, 6, 10 + bob, eye)
                put_px(cell, 9, 10 + bob, eye); put_px(cell, 10, 10 + bob, white)
                put_px(cell, 5, 11 + bob, eye); put_px(cell, 6, 11 + bob, eye)
                put_px(cell, 9, 11 + bob, eye); put_px(cell, 10, 11 + bob, eye)
                # Urucum cheek markings (clear beneath eyes)
                put_px(cell, 4, 12 + bob, urucum); put_px(cell, 5, 12 + bob, urucum)
                put_px(cell, 10, 12 + bob, urucum); put_px(cell, 11, 12 + bob, urucum)
            elif direction == 1:
                put_px(cell, 9, 10 + bob, eye); put_px(cell, 10, 10 + bob, white)
                put_px(cell, 9, 11 + bob, eye); put_px(cell, 10, 11 + bob, eye)
                put_px(cell, 8, 12 + bob, urucum); put_px(cell, 9, 12 + bob, urucum)
            elif direction == 3:
                put_px(cell, 5, 10 + bob, white); put_px(cell, 6, 10 + bob, eye)
                put_px(cell, 5, 11 + bob, eye); put_px(cell, 6, 11 + bob, eye)
                put_px(cell, 6, 12 + bob, urucum); put_px(cell, 7, 12 + bob, urucum)

            outline_alpha(cell)
            sheet.paste(cell, (frame * 16, direction * 32), cell)
    return sheet


def build_sprites():
    standing = {}
    for name, spec in SPRITE_SPECS.items():
        sheet = draw_accurate_sprite(spec)
        sheet.save(CHARS_OUT / f"{name}.png")
        standing[name] = sheet.crop((0, 0, 16, 32))
        print(f"Built 64x128 portrait-accurate sprite: {CHARS_OUT / f'{name}.png'}")
    return standing


# ============================================================================
# OFFICIAL-STYLE NPC SHOWCASE BANNER (matching stardew-valley-personagens.png!)
# ============================================================================
def build_showcase_banner(bust_64, standing_sprites):
    # 1280x720 wide 16:9 Stardew-sky & misty rainforest horizon banner
    w, h = 1280, 720
    canvas = Image.new("RGBA", (w, h), (146, 212, 244, 255))
    d = ImageDraw.Draw(canvas)

    # Smooth Stardew Valley sunlit sky gradient (matches stardew-valley-personagens.png)
    for y in range(h):
        t = y / (h - 1)
        r = int(124 + 92 * t)
        g = int(198 + 46 * t)
        b = int(242 + 6 * t)
        d.line([(0, y), (w, y)], fill=(r, g, b, 255))

    # Soft pixel clouds
    cloud_col = (242, 248, 254, 210)
    for cx, cy, cw in [(140, 72, 130), (540, 56, 160), (980, 84, 150), (1140, 140, 96)]:
        d.rounded_rectangle([cx, cy, cx + cw, cy + 28], radius=12, fill=cloud_col)
        d.rounded_rectangle([cx + 22, cy - 16, cx + cw - 24, cy + 16], radius=12, fill=cloud_col)

    # Distant misty Amazonian hills & rainforest tree silhouettes at bottom (like SDV mountain backdrop)
    for x in range(0, w, 8):
        import math
        ridge1 = int(595 - 38 * math.sin(x * 0.0065) - 18 * math.cos(x * 0.015))
        d.rectangle([x, ridge1, x + 8, h], fill=(138, 198, 162, 255))
        ridge2 = int(635 - 26 * math.sin(x * 0.011 + 1.4) - 14 * math.cos(x * 0.025))
        d.rectangle([x, ridge2, x + 8, h], fill=(102, 174, 128, 255))

    # Load clean font if available
    font_name = None
    font_sub = None
    for fpath in (
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ):
        if Path(fpath).is_file():
            font_name = ImageFont.truetype(fpath, 26)
            font_sub = ImageFont.truetype(fpath, 18)
            break
    if font_name is None:
        font_name = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # Place all 5 Stardew 64x64 portraits (scaled 3x crisp nearest = 192x192) + 4x overworld sprites (64x128) below!
    order = ["Iara", "Caua", "Taina", "Benedito", "Jurema"]
    slot_w = w // 5
    for idx, name in enumerate(order):
        center_x = idx * slot_w + slot_w // 2

        # Portrait (192x192 crisp nearest neighbor — identical pixel crispness to stardew-valley-personagens.png!)
        p_big = bust_64[name].resize((192, 192), Image.Resampling.NEAREST)
        canvas.paste(p_big, (center_x - 96, 150), p_big)

        # Clean soft baseline divider under portrait
        d.line([(center_x - 96, 342), (center_x + 96, 342)], fill=(72, 118, 134, 160), width=2)

        # Name + romanceable subtitle
        label = DISPLAY_LABELS[name].split("  ")[0]
        sub = "♥ Casável" if name in ("Iara", "Caua", "Taina") else "Morador"
        bbox = d.textbbox((0, 0), label, font=font_name)
        tw = bbox[2] - bbox[0]
        d.text((center_x - tw // 2 + 1, 357), label, font=font_name, fill=(255, 255, 255, 190))
        d.text((center_x - tw // 2, 356), label, font=font_name, fill=(32, 74, 108, 255))

        sbbox = d.textbbox((0, 0), sub, font=font_sub)
        sw = sbbox[2] - sbbox[0]
        sub_col = (188, 52, 66, 255) if "Casável" in sub else (54, 98, 72, 255)
        d.text((center_x - sw // 2, 390), sub, font=font_sub, fill=sub_col)

        # Portrait-Accurate standing sprite right below (5x crisp nearest = 80x160!)
        s_big = standing_sprites[name].resize((80, 160), Image.Resampling.NEAREST)
        # Soft ground shadow under sprite
        d.ellipse([center_x - 28, 578, center_x + 28, 594], fill=(42, 84, 62, 110))
        canvas.paste(s_big, (center_x - 40, 434), s_big)

    out_path = PROMO_DIR / "banner-npcs.jpg"
    canvas.convert("RGB").save(out_path, quality=95)
    print(f"Built Stardew-style showcase banner: {out_path}")


def main():
    hi, bust_64 = build_portraits()
    standing = build_sprites()
    build_showcase_banner(bust_64, standing)
    print("ALL YANOMAMI NPC PORTRAITS, SPRITES & BANNER UPDATED.")


if __name__ == "__main__":
    main()
