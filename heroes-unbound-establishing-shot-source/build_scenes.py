"""Compile scene documents for heroes-unbound-establishing-shot."""
import hashlib, json, math, os, time

ROOT = os.path.dirname(os.path.abspath(__file__))
SCALE, HEX_ROW = 1.0, 100.0
# Foundry's grid.size for a hexagonal grid is the ROW SPACING, i.e. the
# centre-to-centre distance between hexes in the same column (the flat-to-flat
# height for flat-top hexes). It is NOT the point-to-point width.
# Verified against a known feature: Calle Montclair is 3 hexes across and
# measures 225 px in the shipped map; 225 / 75 = 3.00 exactly.
GRID_SIZE = HEX_ROW

SYSTEM_ID, SYSTEM_VERSION, CORE_VERSION = "heroes-unbound-d10", "9.31.1", "13"
CITY = "Del Rey"

# Del Rey > District > Scene. The KEY on the left is what ids are hashed from
# and must never change; the display names on the right can be edited freely.
DISTRICTS = {
    "OLD_TOWN": "Old Town District",
    "COLONIAL": "Colonial District",
    "NEW_TOWN": "New Town District",
}


def fid(*parts):
    """Stable 16-char id. Hashed from an internal KEY, never the display name,
    so scenes can be renamed later without moving any id and breaking links."""
    n = int(hashlib.sha1("|".join(parts).encode()).hexdigest(), 16)
    ab = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    s = ""
    for _ in range(16):
        n, r = divmod(n, 62); s += ab[r]
    return s


def stats():
    now = int(time.time() * 1000)
    return {"systemId": SYSTEM_ID, "systemVersion": SYSTEM_VERSION, "coreVersion": CORE_VERSION,
            "createdTime": now, "modifiedTime": now, "lastModifiedBy": None,
            "compendiumSource": None, "duplicateSource": None}


DISTRICT_OF = {
    "ZONE_1": "OLD_TOWN",   # Devil's Den
    "ZONE_2": "OLD_TOWN",   # Tomorrow District
    "ZONE_3": "COLONIAL",   # La Cruz
    "ZONE_4": "NEW_TOWN",   # UC Del Rey
}


def build():
    maps = json.load(open(os.path.join(ROOT, "src", "maps.json")))
    docs = []

    city = fid("folder", CITY)
    docs.append({"_id": city, "_key": f"!folders!{city}", "name": CITY, "type": "Scene",
                 "folder": None, "sorting": "a", "sort": 0, "color": None,
                 "description": "Zone maps for the city of Del Rey.", "flags": {}, "_stats": stats()})

    dist_ids = {}
    for i, (key, label) in enumerate(DISTRICTS.items()):
        d = fid("folder", CITY, key)
        dist_ids[key] = d
        docs.append({"_id": d, "_key": f"!folders!{d}", "name": label, "type": "Scene",
                     "folder": city, "sorting": "a", "sort": i * 100, "color": None,
                     "description": "", "flags": {}, "_stats": stats()})

    for i, (key, m) in enumerate(maps.items()):
        _id = fid("scene", key)
        docs.append({
            "_id": _id, "_key": f"!scenes!{_id}", "name": m["label"],
            "active": False, "navigation": True, "navOrder": i, "navName": "",
            "background": {"src": m["src"], "offsetX": 0, "offsetY": 0, "scaleX": 1, "scaleY": 1,
                           "rotation": 0, "tint": "#ffffff", "alphaThreshold": 0.75},
            "foreground": None, "foregroundElevation": 20, "thumb": m["thumb"],
            "width": m["width"], "height": m["height"], "padding": 0.25, "initial": None,
            "backgroundColor": "#999999",
            # VERIFIED against a working scene exported from the live game
            # (Zone 3: 7300x6600, type 5, size 100, padding 0.25 -> 6600/100 = 66
            # hex rows exactly, and Calle Montclair measures 3 hexes).
            #   type 5   = HEXEVENQ, flat-top with EVEN columns offset. Type 4
            #              offsets the other way and slides hexes half a row
            #              against the artwork.
            #   size 100 = the ROW SPACING, not the point-to-point width.
            #   padding  = 0.25. Foundry lays the grid from the corner of the
            #              PADDED canvas, so changing padding slides the whole
            #              grid relative to the map. This must match.
            # distance 1 + units "hex" is the ONE deliberate departure: the
            # source scene uses distance 2 / units "m", but the ruler should
            # count hexes to match the movement on the character sheets.
            "grid": {"type": 5, "size": GRID_SIZE, "style": "solidLines", "thickness": 1,
                     "color": "#000000", "alpha": 0.20, "distance": 1, "units": "hex"},
            "tokenVision": False, "fog": {"exploration": False, "overlay": None, "colors":
                {"explored": None, "unexplored": None}},
            "environment": {"darknessLevel": 0, "darknessLock": False, "globalLight":
                {"enabled": True, "alpha": 0.5, "bright": False, "color": None, "coloration": 1,
                 "luminosity": 0, "saturation": 0, "contrast": 0, "shadows": 0, "darkness":
                 {"min": 0, "max": 1}}, "cycle": True,
                 "base": {"hue": 0, "intensity": 0, "luminosity": 0, "saturation": 0, "shadows": 0},
                 "dark": {"hue": 0, "intensity": 0, "luminosity": 0, "saturation": 0, "shadows": 0}},
            "drawings": [], "tokens": [], "lights": [], "notes": [], "sounds": [],
            "regions": [], "templates": [], "tiles": [], "walls": [],
            "playlist": None, "playlistSound": None, "journal": None, "journalEntryPage": None,
            "weather": "", "folder": dist_ids[DISTRICT_OF[key]], "sort": i * 100,
            "ownership": {"default": 0}, "flags": {}, "_stats": stats()})
    return docs


if __name__ == "__main__":
    docs = build()
    os.makedirs(os.path.join(ROOT, "src", "scenes"), exist_ok=True)
    for d in docs:
        kind = d["_key"].split("!")[1]
        with open(os.path.join(ROOT, "src", "scenes", f"{kind}_{d['_id']}.json"), "w") as fh:
            json.dump(d, fh, indent=2)
    print(f"wrote {len(docs)} documents ({sum(1 for d in docs if 'scenes' in d['_key'])} scenes, "
          f"{sum(1 for d in docs if 'folders' in d['_key'])} folder)")
    for d in docs:
        if "scenes" in d["_key"]:
            print(f"   {d['name']:<10} {d['width']}x{d['height']}  id={d['_id']}")
