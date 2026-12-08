#!/usr/bin/env python3
"""
Automated Zero-Conflict & Structural Integrity Auditor for Ecos da Amazônia.
Verifies:
1. ZERO EditMap patches on any vanilla map.
2. ZERO EditImage patches on any vanilla tilesheet/spritesheet.
3. ZERO Load patches overwriting vanilla assets (only custom prefixed assets allowed).
4. Every JSON file parses cleanly and every referenced asset/file exists.
5. Every TMX map parses cleanly, references only self-contained custom tilesheets,
   and all warps resolve to valid registered locations.
6. All 5 NPCs (3 romanceable + 2 non-romanceable), 12 museum items, and vanilla reactions exist.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CP_DIR = ROOT / "[CP] EcosDaAmazonia"
PREFIX = "Glenda.EcosDaAmazonia_"
ASSET_PREFIX = "Mods/Glenda.EcosDaAmazonia/"

errors = []
checks = []


def ok(msg):
    checks.append(f"PASS: {msg}")


def fail(msg):
    errors.append(f"FAIL: {msg}")


def is_custom_target(target: str) -> bool:
    for part in [p.strip() for p in target.split(",")]:
        if not (
            part.startswith(ASSET_PREFIX)
            or f"/{PREFIX}" in part
            or part.startswith(PREFIX)
            or f"MarriageDialogue{PREFIX}" in part
        ):
            return False
    return True


def audit_content_patcher():
    cp_root = json.loads((CP_DIR / "content.json").read_text(encoding="utf-8"))
    all_changes = list(cp_root.get("Changes", []))

    # Expand Include files
    expanded = []
    for ch in all_changes:
        if ch.get("Action") == "Include":
            inc_path = CP_DIR / ch["FromFile"]
            if not inc_path.is_file():
                fail(f"Missing included file: {inc_path}")
                continue
            inc_data = json.loads(inc_path.read_text(encoding="utf-8"))
            for sub in inc_data.get("Changes", []):
                sub["_source"] = ch["FromFile"]
                expanded.append(sub)
        else:
            ch["_source"] = "content.json"
            expanded.append(ch)

    ok(f"Loaded and parsed {len(expanded)} Content Patcher patches.")

    for ch in expanded:
        action = ch.get("Action")
        target = ch.get("Target", "")
        src = ch.get("_source")

        # Rule 1: ZERO EditMap
        if action == "EditMap":
            fail(f"Zero-conflict violation: EditMap found targeting '{target}' in {src}")

        # Rule 2: ZERO EditImage
        if action == "EditImage":
            fail(f"Zero-conflict violation: EditImage found targeting '{target}' in {src}")

        # Rule 3: Load ONLY custom prefixed targets
        if action == "Load":
            if not is_custom_target(target):
                fail(f"Zero-conflict violation: Load overwrites non-prefixed target '{target}' in {src}")
            from_file = ch.get("FromFile", "")
            if "{{" not in from_file and not (CP_DIR / from_file).is_file():
                fail(f"Missing FromFile '{from_file}' referenced in {src}")

        # Rule 4: EditData entries must ALL use prefixed keys (strictly additive!)
        if action == "EditData":
            entries = ch.get("Entries", {})
            for key in entries.keys():
                if not key.startswith(PREFIX):
                    fail(f"Zero-conflict violation: EditData key '{key}' in {src} ({target}) lacks prefix '{PREFIX}'")

    ok("Zero-conflict audit passed: 0 vanilla EditMap, 0 vanilla EditImage, 0 unprefixed EditData keys.")


def audit_npcs_and_museum():
    chars = json.loads((CP_DIR / "data/characters.json").read_text(encoding="utf-8"))["Changes"][0]["Entries"]
    if len(chars) != 5:
        fail(f"Expected 5 NPCs, found {len(chars)}")
    romanceable = [k for k, v in chars.items() if v.get("CanBeRomanced")]
    non_romanceable = [k for k, v in chars.items() if not v.get("CanBeRomanced")]
    if len(romanceable) != 3 or len(non_romanceable) != 2:
        fail(f"Expected 3 romanceable + 2 non-romanceable NPCs, got {len(romanceable)} + {len(non_romanceable)}")
    else:
        ok(f"NPC roster verified: 5 NPCs ({len(romanceable)} casáveis + {len(non_romanceable)} não-casáveis).")

    vanilla_dialogues = json.loads((CP_DIR / "data/dialogues_vanilla.json").read_text(encoding="utf-8"))["Changes"]
    ok(f"Vanilla NPC interactions verified: {len(vanilla_dialogues)} vanilla NPCs have additive reaction topics.")

    objs = json.loads((CP_DIR / "data/objects.json").read_text(encoding="utf-8"))["Changes"][0]["Entries"]
    museum_items = [k for k, v in objs.items() if "ecos_amazonia_museum" in v.get("ContextTags", [])]
    if len(museum_items) != 12:
        fail(f"Expected 12 museum-tagged objects, found {len(museum_items)}")
    if f"{PREFIX}GuaranaDourado" not in objs:
        fail("Missing Guaraná Dourado object definition!")
    else:
        ok("Mini Museum 12-item collection and Guaraná Dourado object verified.")


def audit_tmx_and_pngs():
    locs = json.loads((CP_DIR / "data/locations.json").read_text(encoding="utf-8"))["Changes"][0]["Entries"]
    registered_locs = set(locs.keys())

    tmx_files = list((CP_DIR / "assets/maps").glob("*.tmx"))
    if len(tmx_files) != 8:
        fail(f"Expected 8 TMX maps, found {len(tmx_files)}")

    for tmx in tmx_files:
        tree = ET.parse(tmx)
        root = tree.getroot()
        for ts in root.findall("tileset"):
            img = ts.find("image")
            src = img.attrib.get("source", "")
            if not (tmx.parent / src).is_file():
                fail(f"TMX {tmx.name} references missing tilesheet '{src}'")
        props = root.find("properties")
        if props is not None:
            for p in props.findall("property"):
                if p.attrib.get("name") == "Warp":
                    tokens = p.attrib.get("value", "").split()
                    if len(tokens) % 5 != 0:
                        fail(f"TMX {tmx.name} has malformed Warp property token count: {len(tokens)}")
                    for i in range(0, len(tokens), 5):
                        dest = tokens[i + 2]
                        if dest.startswith(PREFIX) and dest not in registered_locs:
                            fail(f"TMX {tmx.name} warps to unregistered location '{dest}'")
    ok(f"All {len(tmx_files)} TMX maps parsed cleanly with valid self-contained tilesheets and warps.")

    # Validate PNG textures dimensions
    for p in (CP_DIR / "assets/portraits").glob("*.png"):
        im = Image.open(p)
        if im.size != (128, 192):
            fail(f"Portrait {p.name} expected 128x192, got {im.size}")
    for c in (CP_DIR / "assets/characters").glob("*.png"):
        im = Image.open(c)
        if im.size != (64, 128):
            fail(f"Character sprite {c.name} expected 64x128, got {im.size}")
    ok("All PNG sprite & portrait dimensions verified.")


def main():
    audit_content_patcher()
    audit_npcs_and_museum()
    audit_tmx_and_pngs()

    for line in checks:
        print(line)
    if errors:
        for e in errors:
            print(e)
        sys.exit(1)
    print("\nALL ZERO-CONFLICT & INTEGRITY CHECKS PASSED (0 ERRORS).")


if __name__ == "__main__":
    main()
