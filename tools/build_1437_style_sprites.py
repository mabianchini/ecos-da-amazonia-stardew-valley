#!/usr/bin/env python3
"""
Hand-crafted Stardew Valley 16x32 (64x128 sheet) NPC sprite builder
modeled pixel-by-pixel after the authentic Stardew Valley sprite proportions,
3-tone shading, color-matched outlines, 2px expressive eyes, and side profiles
of `npcs/1437.webp`, featuring Indigenous Amazonian / Yanomami traits.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
CHARS_OUT = ROOT / "[CP] EcosDaAmazonia" / "assets" / "characters"
SCRATCH_PREVIEW = Path(
    r"C:\Users\Glenda\.gemini\antigravity\brain\32a09198-0093-40ec-8f7d-1156feb1815a\scratch\npc_refs\ecos_1437_preview.png"
)
CHARS_OUT.mkdir(parents=True, exist_ok=True)
SCRATCH_PREVIEW.parent.mkdir(parents=True, exist_ok=True)


def rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def px(im: Image.Image, x: int, y: int, col):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, col)


def add_colored_outline(cell: Image.Image, color_map_fn):
    """
    Adds Stardew-authentic color-shifted 1px outlines around opaque pixels
    (like 1437.webp: warm brown around skin, deep indigo around black hair,
    dark fabric tones around clothes — never harsh pure black blocks).
    """
    src = cell.copy()
    w, h = src.size
    for y in range(h):
        for x in range(w):
            if src.getpixel((x, y))[3] > 0:
                continue
            neighbor = None
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src.getpixel((nx, ny))[3] > 200:
                    neighbor = src.getpixel((nx, ny))
                    break
            if neighbor is not None:
                cell.putpixel((x, y), color_map_fn(neighbor))


def make_outline_fn(skin_ol, hair_ol, cloth_ol, hair_thresh=75):
    def fn(c):
        r, g, b, _ = c
        # Dark hair pixels -> cool deep hair outline
        if r < hair_thresh and g < hair_thresh and b < hair_thresh + 25:
            return hair_ol
        # Warm skin tones -> warm mahogany brown outline (exact 1437.webp feel!)
        if r > 145 and g > 85 and b < 125 and (r - b) > 45:
            return skin_ol
        return cloth_ol
    return fn


# ============================================================================
# SHARED STARDEW 1437.webp ANATOMY TEMPLATES (Front / Right / Up; Left = Flip Right)
# ============================================================================
PALETTES = {
    "Iara": {
        "height_shift": 0,      # Adult woman (like Leah/Abigail)
        "skirt": False,
        "skin_l": rgba("#D89B6B"), "skin": rgba("#C48152"), "skin_s": rgba("#9C5D38"), "skin_ol": rgba("#5E301E"),
        "hair_h": rgba("#4D5670"), "hair": rgba("#262A3A"), "hair_s": rgba("#1A1C28"), "hair_ol": rgba("#12131C"),
        "shirt_l": rgba("#F4E8C6"), "shirt": rgba("#E2D0A4"), "shirt_s": rgba("#BCAA7C"),
        "vest_l": rgba("#7FA352"), "vest": rgba("#5E7F3B"), "vest_s": rgba("#435C29"),
        "pants_l": rgba("#8B6D4E"), "pants": rgba("#6E543B"), "pants_s": rgba("#4D3927"),
        "shoe": rgba("#4E3020"), "cloth_ol": rgba("#333B22"),
        "urucum": rgba("#CC3A30"), "accent": rgba("#D9383A"), "accent2": rgba("#F2BC41"),
        "eye": rgba("#2A1B16"),
    },
    "Caua": {
        "height_shift": -1,     # Slightly taller adult man (like Alex/Sam)
        "skirt": False,
        "skin_l": rgba("#D49364"), "skin": rgba("#BC784B"), "skin_s": rgba("#965732"), "skin_ol": rgba("#5A2D1B"),
        "hair_h": rgba("#4C5672"), "hair": rgba("#242838"), "hair_s": rgba("#181B26"), "hair_ol": rgba("#11131C"),
        "shirt_l": rgba("#689E54"), "shirt": rgba("#4E7E3F"), "shirt_s": rgba("#385D2E"),
        "vest_l": rgba("#CE543A"), "vest": rgba("#A83E2B"), "vest_s": rgba("#7C2B1E"),
        "pants_l": rgba("#7B7648"), "pants": rgba("#5F5B36"), "pants_s": rgba("#444125"),
        "shoe": rgba("#563522"), "cloth_ol": rgba("#273D22"),
        "urucum": rgba("#CC3A30"), "accent": rgba("#CE543A"), "accent2": rgba("#4B2E1E"),
        "eye": rgba("#261814"),
    },
    "Taina": {
        "height_shift": 0,      # Adult woman with patterned dress/skirt (like Penny/Emily)
        "skirt": True,
        "skin_l": rgba("#D89868"), "skin": rgba("#C27E4F"), "skin_s": rgba("#9A5B36"), "skin_ol": rgba("#5D2E1C"),
        "hair_h": rgba("#4E5670"), "hair": rgba("#262A3A"), "hair_s": rgba("#191C28"), "hair_ol": rgba("#12131C"),
        "shirt_l": rgba("#D6724A"), "shirt": rgba("#B85535"), "shirt_s": rgba("#8E3C24"),
        "vest_l": rgba("#F2DCAA"), "vest": rgba("#DEC184"), "vest_s": rgba("#B6975E"),
        "pants_l": rgba("#C45B38"), "pants": rgba("#9E4227"), "pants_s": rgba("#762E1A"),
        "shoe": rgba("#5A3422"), "cloth_ol": rgba("#522316"),
        "urucum": rgba("#D03D32"), "accent": rgba("#E64438"), "accent2": rgba("#F2BD3A"),
        "eye": rgba("#281A15"),
    },
    "Benedito": {
        "height_shift": -1,     # Dignified elder boatman (like Clint/Willy/Lewis)
        "skirt": False,
        "skin_l": rgba("#C9885B"), "skin": rgba("#B27045"), "skin_s": rgba("#8A502E"), "skin_ol": rgba("#542B18"),
        "hair_h": rgba("#BFC4CC"), "hair": rgba("#545660"), "hair_s": rgba("#383A42"), "hair_ol": rgba("#22242A"),
        "shirt_l": rgba("#F4EAD0"), "shirt": rgba("#E2D4B2"), "shirt_s": rgba("#BEB08C"),
        "vest_l": rgba("#5E96C2"), "vest": rgba("#44749C"), "vest_s": rgba("#305474"),
        "pants_l": rgba("#887E6B"), "pants": rgba("#6B6252"), "pants_s": rgba("#4D463A"),
        "shoe": rgba("#523624"), "cloth_ol": rgba("#3B3429"),
        "urucum": rgba("#C63C30"), "accent": rgba("#C94632"), "accent2": rgba("#E4C37A"),
        "eye": rgba("#281B16"),
    },
    "Jurema": {
        "height_shift": 1,      # Cozy elder woman stature (like Evelyn in 1437.webp!)
        "skirt": True,
        "skin_l": rgba("#CC8B5E"), "skin": rgba("#B67449"), "skin_s": rgba("#8E5331"), "skin_ol": rgba("#562C19"),
        "hair_h": rgba("#C4C8D0"), "hair": rgba("#4E525C"), "hair_s": rgba("#34363E"), "hair_ol": rgba("#20222A"),
        "shirt_l": rgba("#EFE3C4"), "shirt": rgba("#DCCCA8"), "shirt_s": rgba("#B4A480"),
        "vest_l": rgba("#A04CA8"), "vest": rgba("#7E3686"), "vest_s": rgba("#5A2362"),
        "pants_l": rgba("#E2D3B0"), "pants": rgba("#C7B58E"), "pants_s": rgba("#9E8D6A"),
        "shoe": rgba("#543624"), "cloth_ol": rgba("#3F1C44"),
        "urucum": rgba("#CA3B30"), "accent": rgba("#48A858"), "accent2": rgba("#E8B838"),
        "eye": rgba("#281B16"),
    },
}

WHITE = rgba("#FAF8F2")


def draw_front(name: str, p: dict, frame: int) -> Image.Image:
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    hs = p["height_shift"]
    bob = -1 if frame in (1, 3) else 0
    y0 = hs + bob

    # ---- LEGS & SHOES (exact 1437.webp silhouette) ----
    l_step = 1 if frame == 1 else 0
    r_step = 1 if frame == 3 else 0
    if p["skirt"]:
        # Gently flared A-line skirt with 3-tone vertical pleats
        rect(im, 4, 23 + y0, 11, 27 + y0, p["pants"])
        rect(im, 5, 23 + y0, 6, 27 + y0, p["pants_l"])
        rect(im, 9, 23 + y0, 10, 27 + y0, p["pants_l"])
        rect(im, 7, 24 + y0, 8, 27 + y0, p["pants_s"])
        if name == "Taina":
            # Marajoara geometric hem band
            for x in range(4, 12):
                px(im, x, 26 + y0, p["vest_l"] if x % 2 == 0 else p["shirt_s"])
        # Feet peeking neatly underneath
        rect(im, 5, 28 + y0 - l_step, 6, 29 + y0 - l_step, p["shoe"])
        rect(im, 9, 28 + y0 - r_step, 10, 29 + y0 - r_step, p["shoe"])
    else:
        # Two clearly separated legs with highlight & inner seam shadow
        rect(im, 5, 23 + y0, 7, 27 + y0 - l_step, p["pants"])
        rect(im, 6, 23 + y0, 6, 27 + y0 - l_step, p["pants_l"])
        rect(im, 8, 23 + y0, 10, 27 + y0 - r_step, p["pants"])
        rect(im, 9, 23 + y0, 9, 27 + y0 - r_step, p["pants_l"])
        rect(im, 7, 24 + y0, 8, 27 + y0, p["pants_s"])
        # Distinct Stardew shoes (slightly wider at bottom)
        rect(im, 4, 28 + y0 - l_step, 6, 29 + y0 - l_step, p["shoe"])
        rect(im, 9, 28 + y0 - r_step, 11, 29 + y0 - r_step, p["shoe"])

    # ---- TORSO & ARMS (exact 1437.webp width x=3..12 with side arms) ----
    rect(im, 4, 16 + y0, 11, 22 + y0, p["shirt"])
    rect(im, 6, 17 + y0, 9, 21 + y0, p["shirt_l"])
    rect(im, 4, 22 + y0, 11, 22 + y0, p["shirt_s"])

    # Side arms & skin hands (swing subtly on walk frames)
    la_y = 1 if frame == 3 else (-1 if frame == 1 else 0)
    ra_y = 1 if frame == 1 else (-1 if frame == 3 else 0)
    # Left arm (x=3) & Right arm (x=12)
    arm_sleeve = p["vest"] if name in ("Iara", "Jurema") else (p["skin"] if name == "Caua" else p["shirt"])
    arm_sleeve_l = p["vest_l"] if name in ("Iara", "Jurema") else (p["skin_l"] if name == "Caua" else p["shirt_l"])
    rect(im, 3, 17 + y0 + la_y, 3, 20 + y0 + la_y, arm_sleeve)
    px(im, 3, 18 + y0 + la_y, arm_sleeve_l)
    rect(im, 3, 21 + y0 + la_y, 3, 22 + y0 + la_y, p["skin"])
    px(im, 3, 22 + y0 + la_y, p["skin_s"])

    rect(im, 12, 17 + y0 + ra_y, 12, 20 + y0 + ra_y, arm_sleeve)
    px(im, 12, 18 + y0 + ra_y, arm_sleeve_l)
    rect(im, 12, 21 + y0 + ra_y, 12, 22 + y0 + ra_y, p["skin"])
    px(im, 12, 22 + y0 + ra_y, p["skin_s"])

    # Outfit-specific indigenous / Yanomami details
    if name == "Iara":
        # Olive-emerald botanist vest open over cream tunic + layered red seed necklace
        rect(im, 4, 16 + y0, 5, 22 + y0, p["vest"])
        px(im, 4, 17 + y0, p["vest_l"]); px(im, 5, 22 + y0, p["vest_s"])
        rect(im, 10, 16 + y0, 11, 22 + y0, p["vest"])
        px(im, 11, 17 + y0, p["vest_l"]); px(im, 10, 22 + y0, p["vest_s"])
        # Red seed necklace V-curve
        px(im, 6, 17 + y0, p["accent"]); px(im, 9, 17 + y0, p["accent"])
        px(im, 7, 18 + y0, p["accent"]); px(im, 8, 18 + y0, p["accent"])
    elif name == "Caua":
        # Forest-green Yanomami sleeveless tunic with terracotta geometric V-trim + seed necklace
        px(im, 5, 17 + y0, p["vest_l"]); px(im, 10, 17 + y0, p["vest_l"])
        px(im, 6, 18 + y0, p["vest_l"]); px(im, 9, 18 + y0, p["vest_l"])
        px(im, 7, 19 + y0, p["vest"]); px(im, 8, 19 + y0, p["vest"])
        # Dark forest-seed necklace
        rect(im, 6, 16 + y0, 9, 16 + y0, p["accent2"])
        px(im, 7, 17 + y0, p["accent2"]); px(im, 8, 17 + y0, p["accent2"])
    elif name == "Taina":
        # Terracotta Marajoara tunic + colorful beaded collar + cream geometric band
        px(im, 5, 17 + y0, p["accent"]); px(im, 6, 17 + y0, p["accent2"])
        px(im, 7, 18 + y0, p["accent"]); px(im, 8, 18 + y0, p["accent2"])
        px(im, 9, 17 + y0, p["accent2"]); px(im, 10, 17 + y0, p["accent"])
        for x in range(4, 12):
            px(im, x, 20 + y0, p["vest_l"] if x % 2 == 0 else p["shirt"])
    elif name == "Benedito":
        # Natural cotton tunic + blue river shoulder stripes + dark seed necklace
        rect(im, 4, 16 + y0, 4, 19 + y0, p["vest"])
        rect(im, 11, 16 + y0, 11, 19 + y0, p["vest"])
        px(im, 6, 16 + y0, rgba("#5A341E")); px(im, 9, 16 + y0, rgba("#5A341E"))
        px(im, 6, 17 + y0, rgba("#5A341E")); px(im, 9, 17 + y0, rgba("#5A341E"))
        px(im, 7, 18 + y0, rgba("#5A341E")); px(im, 8, 18 + y0, rgba("#5A341E"))
    elif name == "Jurema":
        # Plum & emerald hand-woven shawl + red/green seed necklaces
        rect(im, 4, 16 + y0, 11, 21 + y0, p["vest"])
        rect(im, 5, 17 + y0, 10, 19 + y0, p["vest_l"])
        for x in range(4, 12, 2):
            px(im, x, 20 + y0, p["accent"])
        px(im, 6, 17 + y0, p["urucum"]); px(im, 7, 18 + y0, p["accent"])
        px(im, 8, 18 + y0, p["urucum"]); px(im, 9, 17 + y0, p["accent"])

    # ---- NECK & ROUNDED STARDEW FACE (y=9..15) ----
    rect(im, 6, 15 + y0, 9, 16 + y0, p["skin_s"])
    rect(im, 4, 9 + y0, 11, 14 + y0, p["skin"])
    rect(im, 5, 10 + y0, 10, 13 + y0, p["skin_l"])
    rect(im, 5, 15 + y0, 10, 15 + y0, p["skin"])
    px(im, 5, 15 + y0, p["skin_s"]); px(im, 10, 15 + y0, p["skin_s"])
    # Subtle warm mouth/chin shade
    px(im, 7, 14 + y0, p["skin_s"]); px(im, 8, 14 + y0, p["skin_s"])

    # ---- ICONIC 1437.webp EXPRESSIVE 2PX EYES (white sclera + dark iris!) ----
    # Left eye: x=4(white), x=5(iris) at y=11..12; Right eye: x=10(iris), x=11(white) -> centered cleanly!
    px(im, 5, 11 + y0, WHITE); px(im, 6, 11 + y0, p["eye"])
    px(im, 5, 12 + y0, WHITE); px(im, 6, 12 + y0, p["eye"])
    px(im, 9, 11 + y0, p["eye"]); px(im, 10, 11 + y0, WHITE)
    px(im, 9, 12 + y0, p["eye"]); px(im, 10, 12 + y0, WHITE)

    # ---- AUTHENTIC YANOMAMI URUCUM CHEEK PAINT (right below eyes at y=13) ----
    px(im, 4, 13 + y0, p["urucum"]); px(im, 5, 13 + y0, p["urucum"])
    px(im, 10, 13 + y0, p["urucum"]); px(im, 11, 13 + y0, p["urucum"])
    if name in ("Iara", "Caua"):
        px(im, 7, 12 + y0, p["urucum"]); px(im, 8, 12 + y0, p["urucum"])  # Delicate nose-bridge urucum line

    # ---- SCULPTED HAIR & YANOMAMI HEADGEAR (exact 1437.webp rounded crown + highlights) ----
    # Base rounded crown (y=4..9)
    rect(im, 4, 4 + y0, 11, 9 + y0, p["hair"])
    rect(im, 3, 5 + y0, 12, 9 + y0, p["hair"])
    rect(im, 5, 3 + y0, 10, 4 + y0, p["hair"])
    # Glossy Stardew hair highlights across crown
    rect(im, 5, 5 + y0, 10, 5 + y0, p["hair_h"])
    px(im, 4, 6 + y0, p["hair_h"]); px(im, 11, 6 + y0, p["hair_h"])
    # Traditional straight Yanomami bangs (notched softly along y=9)
    rect(im, 4, 9 + y0, 11, 9 + y0, p["hair_s"])
    px(im, 6, 9 + y0, p["hair"]); px(im, 9, 9 + y0, p["hair"])

    if name == "Iara":
        # Long straight black hair framing shoulders + hibiscus flower & macaw feather
        rect(im, 3, 9 + y0, 3, 18 + y0, p["hair"])
        px(im, 3, 12 + y0, p["hair_h"])
        rect(im, 12, 9 + y0, 12, 18 + y0, p["hair"])
        px(im, 12, 12 + y0, p["hair_h"])
        # Vibrant hibiscus blossom & gold/red feather on right temple
        rect(im, 11, 7 + y0, 13, 9 + y0, p["accent"])
        px(im, 12, 8 + y0, p["accent2"])
        px(im, 13, 10 + y0, p["accent2"]); px(im, 13, 11 + y0, p["accent"])
    elif name == "Caua":
        # Iconic Yanomami rounded bowl-cut (cuia) — full rounded sides ending cleanly at ear level (y=11)
        rect(im, 3, 6 + y0, 3, 11 + y0, p["hair_s"])
        rect(im, 12, 6 + y0, 12, 11 + y0, p["hair_s"])
        px(im, 5, 6 + y0, p["hair_h"]); px(im, 8, 5 + y0, p["hair_h"]); px(im, 10, 6 + y0, p["hair_h"])
    elif name == "Taina":
        # Twin long black braids with red cotton cords + woven golden ear ornaments
        px(im, 3, 13 + y0, p["accent2"]); px(im, 12, 13 + y0, p["accent2"])
        rect(im, 3, 10 + y0, 4, 19 + y0, p["hair"])
        px(im, 3, 12 + y0, p["hair_h"]); px(im, 4, 15 + y0, p["hair_s"])
        px(im, 3, 18 + y0, p["accent"]); px(im, 4, 18 + y0, p["accent"])
        rect(im, 11, 10 + y0, 12, 19 + y0, p["hair"])
        px(im, 12, 12 + y0, p["hair_h"]); px(im, 11, 15 + y0, p["hair_s"])
        px(im, 11, 18 + y0, p["accent"]); px(im, 12, 18 + y0, p["accent"])
    elif name == "Benedito":
        # Silver-streaked dark hair + woven buriti palm geometric headband
        px(im, 4, 5 + y0, p["hair_h"]); px(im, 7, 4 + y0, p["hair_h"]); px(im, 10, 5 + y0, p["hair_h"])
        rect(im, 3, 7 + y0, 12, 8 + y0, p["accent2"])
        px(im, 5, 7 + y0, p["accent"]); px(im, 8, 8 + y0, p["accent"]); px(im, 10, 7 + y0, p["accent"])
        rect(im, 3, 9 + y0, 3, 12 + y0, p["hair"]); rect(im, 12, 9 + y0, 12, 12 + y0, p["hair"])
    elif name == "Jurema":
        # Silver-streaked Yanomami bangs + green forest leaf & colorful feather hairpins
        px(im, 6, 4 + y0, p["hair_h"]); px(im, 9, 5 + y0, p["hair_h"]); px(im, 5, 7 + y0, p["hair_h"])
        px(im, 2, 6 + y0, p["accent"]); px(im, 3, 5 + y0, p["accent"]); px(im, 3, 7 + y0, p["accent"])
        px(im, 2, 10 + y0, p["urucum"]); px(im, 3, 11 + y0, p["accent2"])
        rect(im, 3, 9 + y0, 3, 13 + y0, p["hair"]); rect(im, 12, 9 + y0, 12, 13 + y0, p["hair"])

    add_colored_outline(im, make_outline_fn(p["skin_ol"], p["hair_ol"], p["cloth_ol"]))
    return im


def draw_right(name: str, p: dict, frame: int) -> Image.Image:
    """Crisp Stardew 1437.webp side profile (Row 2) facing right, with stride & swinging arm."""
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    hs = p["height_shift"]
    bob = -1 if frame in (1, 3) else 0
    y0 = hs + bob

    stride = 2 if frame == 1 else (-2 if frame == 3 else 0)

    # ---- LEGS / SKIRT IN PROFILE ----
    if p["skirt"]:
        rect(im, 5, 23 + y0, 10, 27 + y0, p["pants"])
        rect(im, 7, 23 + y0, 9, 27 + y0, p["pants_l"])
        if name == "Taina":
            for x in range(5, 11):
                px(im, x, 26 + y0, p["vest_l"] if x % 2 == 0 else p["shirt_s"])
        rect(im, 6 + (stride // 2), 28 + y0, 9 + (stride // 2), 29 + y0, p["shoe"])
    else:
        if stride == 0:
            rect(im, 6, 23 + y0, 9, 27 + y0, p["pants"])
            rect(im, 7, 23 + y0, 8, 27 + y0, p["pants_l"])
            rect(im, 6, 28 + y0, 10, 29 + y0, p["shoe"])
        else:
            # Back leg + Front striding leg
            rect(im, 5, 23 + y0, 7, 27 + y0, p["pants_s"])
            rect(im, 4, 28 + y0, 6, 29 + y0, p["shoe"])
            rect(im, 8, 23 + y0, 10, 27 + y0, p["pants_l"])
            rect(im, 9, 28 + y0, 11, 29 + y0, p["shoe"])

    # ---- TORSO IN PROFILE ----
    rect(im, 5, 16 + y0, 10, 22 + y0, p["shirt"])
    rect(im, 7, 17 + y0, 9, 21 + y0, p["shirt_l"])
    if name in ("Iara", "Jurema"):
        rect(im, 5, 16 + y0, 9, 21 + y0, p["vest"])
        rect(im, 6, 17 + y0, 8, 20 + y0, p["vest_l"])
        if name == "Jurema":
            px(im, 6, 20 + y0, p["accent"]); px(im, 8, 20 + y0, p["accent"])
    elif name == "Caua":
        px(im, 8, 17 + y0, p["vest_l"]); px(im, 9, 18 + y0, p["vest_l"])
    elif name == "Taina":
        px(im, 8, 17 + y0, p["accent2"]); px(im, 9, 17 + y0, p["accent"])
        rect(im, 5, 20 + y0, 10, 20 + y0, p["vest_l"])
    elif name == "Benedito":
        rect(im, 6, 16 + y0, 8, 19 + y0, p["vest"])

    # Swinging side arm
    arm_x = 7 + (1 if frame == 1 else (-1 if frame == 3 else 0))
    sleeve_col = p["vest"] if name in ("Iara", "Jurema") else (p["skin"] if name == "Caua" else p["shirt_s"])
    rect(im, arm_x, 17 + y0, arm_x + 1, 20 + y0, sleeve_col)
    rect(im, arm_x, 21 + y0, arm_x + 1, 22 + y0, p["skin"])

    # ---- PROFILE HEAD WITH CLEAN 1437.webp SIDE CONTOUR (no protruding pixel!) ----
    rect(im, 6, 15 + y0, 9, 16 + y0, p["skin_s"])
    rect(im, 6, 9 + y0, 10, 14 + y0, p["skin"])
    rect(im, 7, 10 + y0, 10, 13 + y0, p["skin_l"])
    rect(im, 7, 15 + y0, 10, 15 + y0, p["skin"])
    px(im, 11, 12 + y0, p["skin_l"])  # Subtle 1px cheek/nose contour flush at x=11 (exact 1437.webp!)
    px(im, 11, 13 + y0, p["skin"])

    # Expressive side-profile 2px eye (white back pixel, dark iris front pixel)
    px(im, 9, 11 + y0, WHITE); px(im, 10, 11 + y0, p["eye"])
    px(im, 9, 12 + y0, WHITE); px(im, 10, 12 + y0, p["eye"])
    # Urucum cheek stripe
    px(im, 8, 13 + y0, p["urucum"]); px(im, 9, 13 + y0, p["urucum"])

    # ---- PROFILE HAIR & YANOMAMI ACCENTS (curved naturally around ear!) ----
    rect(im, 4, 4 + y0, 11, 8 + y0, p["hair"])
    rect(im, 5, 3 + y0, 10, 4 + y0, p["hair"])
    rect(im, 6, 5 + y0, 10, 5 + y0, p["hair_h"])
    rect(im, 4, 8 + y0, 6, 12 + y0, p["hair_s"])
    px(im, 7, 11 + y0, p["skin"]); px(im, 7, 12 + y0, p["skin_s"])  # Subtle Stardew ear detail!
    px(im, 11, 8 + y0, p["hair"])  # Straight front bangs

    if name == "Iara":
        rect(im, 3, 9 + y0, 5, 18 + y0, p["hair"])
        px(im, 5, 11 + y0, p["hair_h"])
        rect(im, 6, 7 + y0, 8, 9 + y0, p["accent"])
        px(im, 7, 8 + y0, p["accent2"]); px(im, 5, 10 + y0, p["accent2"])
    elif name == "Caua":
        rect(im, 3, 6 + y0, 5, 11 + y0, p["hair"])
        px(im, 5, 7 + y0, p["hair_h"])
    elif name == "Taina":
        rect(im, 3, 9 + y0, 5, 19 + y0, p["hair"])
        px(im, 4, 17 + y0, p["accent"]); px(im, 5, 17 + y0, p["accent"])
        px(im, 7, 13 + y0, p["accent2"])
    elif name == "Benedito":
        rect(im, 4, 7 + y0, 11, 8 + y0, p["accent2"])
        px(im, 6, 7 + y0, p["accent"]); px(im, 9, 8 + y0, p["accent"])
        px(im, 5, 10 + y0, p["hair_h"])
    elif name == "Jurema":
        # Cozy elder bun + leaves & feather in back of head (just like Evelyn in 1437.webp!)
        rect(im, 2, 8 + y0, 4, 12 + y0, p["hair"])
        px(im, 3, 9 + y0, p["hair_h"])
        px(im, 3, 6 + y0, p["accent"]); px(im, 4, 5 + y0, p["accent"])
        px(im, 3, 12 + y0, p["accent2"]); px(im, 2, 11 + y0, p["urucum"])

    add_colored_outline(im, make_outline_fn(p["skin_ol"], p["hair_ol"], p["cloth_ol"]))
    return im


def draw_up(name: str, p: dict, frame: int) -> Image.Image:
    """Back view facing north."""
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    hs = p["height_shift"]
    bob = -1 if frame in (1, 3) else 0
    y0 = hs + bob
    l_step = 1 if frame == 1 else 0
    r_step = 1 if frame == 3 else 0

    if p["skirt"]:
        rect(im, 4, 23 + y0, 11, 27 + y0, p["pants"])
        rect(im, 6, 23 + y0, 9, 27 + y0, p["pants_s"])
        rect(im, 5, 28 + y0 - l_step, 6, 29 + y0 - l_step, p["shoe"])
        rect(im, 9, 28 + y0 - r_step, 10, 29 + y0 - r_step, p["shoe"])
    else:
        rect(im, 5, 23 + y0, 7, 27 + y0 - l_step, p["pants"])
        rect(im, 8, 23 + y0, 10, 27 + y0 - r_step, p["pants"])
        rect(im, 7, 24 + y0, 8, 27 + y0, p["pants_s"])
        rect(im, 4, 28 + y0 - l_step, 6, 29 + y0 - l_step, p["shoe"])
        rect(im, 9, 28 + y0 - r_step, 11, 29 + y0 - r_step, p["shoe"])

    # Back torso & arms
    back_col = p["vest"] if name in ("Iara", "Jurema") else p["shirt"]
    back_s = p["vest_s"] if name in ("Iara", "Jurema") else p["shirt_s"]
    rect(im, 4, 16 + y0, 11, 22 + y0, back_col)
    rect(im, 5, 21 + y0, 10, 22 + y0, back_s)
    rect(im, 3, 17 + y0, 3, 21 + y0, p["skin"] if name == "Caua" else back_col)
    px(im, 3, 22 + y0, p["skin"])
    rect(im, 12, 17 + y0, 12, 21 + y0, p["skin"] if name == "Caua" else back_col)
    px(im, 12, 22 + y0, p["skin"])

    # Back of head & full hair
    rect(im, 4, 4 + y0, 11, 14 + y0, p["hair"])
    rect(im, 3, 5 + y0, 12, 13 + y0, p["hair"])
    rect(im, 5, 3 + y0, 10, 4 + y0, p["hair"])
    rect(im, 5, 5 + y0, 10, 5 + y0, p["hair_h"])

    if name == "Iara":
        rect(im, 4, 12 + y0, 11, 19 + y0, p["hair"])
        rect(im, 11, 7 + y0, 13, 9 + y0, p["accent"])
        px(im, 12, 8 + y0, p["accent2"])
    elif name == "Caua":
        rect(im, 4, 12 + y0, 11, 13 + y0, p["hair_s"])
        rect(im, 6, 14 + y0, 9, 15 + y0, p["skin_s"])
    elif name == "Taina":
        rect(im, 4, 13 + y0, 5, 20 + y0, p["hair"])
        rect(im, 10, 13 + y0, 11, 20 + y0, p["hair"])
        px(im, 4, 18 + y0, p["accent"]); px(im, 5, 18 + y0, p["accent"])
        px(im, 10, 18 + y0, p["accent"]); px(im, 11, 18 + y0, p["accent"])
    elif name == "Benedito":
        rect(im, 3, 7 + y0, 12, 8 + y0, p["accent2"])
        px(im, 6, 7 + y0, p["accent"]); px(im, 9, 8 + y0, p["accent"])
    elif name == "Jurema":
        rect(im, 5, 9 + y0, 10, 14 + y0, p["hair_h"])
        px(im, 3, 6 + y0, p["accent"]); px(im, 4, 5 + y0, p["accent"])
        px(im, 12, 11 + y0, p["accent2"]); px(im, 12, 12 + y0, p["urucum"])

    add_colored_outline(im, make_outline_fn(p["skin_ol"], p["hair_ol"], p["cloth_ol"]))
    return im


def build_all_1437_sprites():
    # Also assemble a 1437.webp-style cyan comparison sheet (Front + Right profile at 6x) for visual inspection!
    order = ["Iara", "Caua", "Taina", "Benedito", "Jurema"]
    preview = Image.new("RGBA", (len(order) * 16 * 6 + 40, 2 * 32 * 6 + 30), rgba("#19F4DF"))

    for idx, name in enumerate(order):
        p = PALETTES[name]
        sheet = Image.new("RGBA", (64, 128), (0, 0, 0, 0))
        for frame in range(4):
            f_down = draw_front(name, p, frame)
            f_right = draw_right(name, p, frame)
            f_up = draw_up(name, p, frame)
            f_left = f_right.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

            sheet.paste(f_down, (frame * 16, 0), f_down)
            sheet.paste(f_right, (frame * 16, 32), f_right)
            sheet.paste(f_up, (frame * 16, 64), f_up)
            sheet.paste(f_left, (frame * 16, 96), f_left)

            if frame == 0:
                big_f = f_down.resize((16 * 6, 32 * 6), Image.Resampling.NEAREST)
                big_r = f_right.resize((16 * 6, 32 * 6), Image.Resampling.NEAREST)
                preview.paste(big_f, (20 + idx * 96, 10), big_f)
                preview.paste(big_r, (20 + idx * 96, 20 + 192), big_r)

        out_path = CHARS_OUT / f"{name}.png"
        sheet.save(out_path)
        print(f"Saved 1437-style 64x128 sprite sheet: {out_path}")

    preview.save(SCRATCH_PREVIEW)
    print(f"Saved 1437-style inspection preview: {SCRATCH_PREVIEW}")


if __name__ == "__main__":
    build_all_1437_sprites()
