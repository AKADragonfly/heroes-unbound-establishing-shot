"""Zone maps -> Foundry scene assets for heroes-unbound-establishing-shot.

The maps are drawn on a 100 px flat-top hex row spacing (verified: ZONE_3 is
6600 px tall and 66 hex rows, exactly 100.000 px per row; measured streets land
on whole hexes). Nothing needs measuring or aligning — unlike a scanned map,
these were authored on the grid.

We scale to 75 px hex row spacing (0.75x) so the largest map lands at 6000 px,
under the 8192 px texture limit that some GPUs enforce and well clear of the
4096 px limit on integrated graphics. 75 px per hex is comfortable for tokens.

Flat-top hex geometry at 75 px row spacing:
    circumradius R = 75 / sqrt(3)    = 43.301 px
    height  (flat to flat) = R*sqrt(3) = 75.000 px
    width   (point to point) = 2R      = 86.603 px   <- Foundry's grid.size
Foundry's grid.size for a COLUMNAR (flat-top) hex grid is the hex WIDTH, with
height derived as size * sqrt(3)/2. Setting size to the height is the classic
mistake; it looks nearly right and drifts out of alignment across a large map.
"""
import json, math, os
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW  = os.path.join(ROOT, "maps_raw")
OUT  = os.path.join(ROOT, "out", "assets", "maps")
URL  = "modules/heroes-unbound-establishing-shot/assets/maps"

SCALE     = 1.0                       # native: matches the known-good scene exactly
HEX_ROW   = 100 * SCALE               # 100 px row spacing
GRID_SIZE = HEX_ROW                     # Foundry's hex size IS the row spacing

# key -> (source file, display name). The KEY is what the id is hashed from, so
# display names can change freely later without moving any document id.
MAPS = {
    "ZONE_1": ("ZONE_1.png", "Devil's Den"),
    "ZONE_2": ("ZONE_2.png", "Tomorrow District"),
    "ZONE_3": ("ZONE_3.png", "La Cruz"),
    "ZONE_4": ("ZONE_4.png", "UC Del Rey"),
}


def process():
    os.makedirs(OUT, exist_ok=True)
    out = {}
    for key, (fname, label) in MAPS.items():
        im = Image.open(os.path.join(RAW, fname)).convert("RGB")
        w, h = im.size
        nw, nh = round(w * SCALE), round(h * SCALE)
        big = im.resize((nw, nh), Image.LANCZOS)
        slug = key.lower().replace("_", "-")
        # WebP: this is flat vector art with hard edges. JPEG rings along every
        # building outline AND comes out larger; PNG is clean but bigger again.
        big.save(os.path.join(OUT, f"{slug}.webp"), "WEBP", quality=92, method=6)
        th = big.copy(); th.thumbnail((400, 400))
        th.save(os.path.join(OUT, f"{slug}-thumb.webp"), "WEBP", quality=85, method=6)
        out[key] = {
            "label": label,
            "src":   f"{URL}/{slug}.webp",
            "thumb": f"{URL}/{slug}-thumb.webp",
            "width": nw, "height": nh,
            "rows":  round(nh / HEX_ROW),
        }
        print(f"  {key}: {w}x{h} -> {nw}x{nh}  ({out[key]['rows']} hex rows)")
    return out


if __name__ == "__main__":
    maps = process()
    json.dump(maps, open(os.path.join(ROOT, "src", "maps.json"), "w"), indent=2)
    print(f"\ngrid.size = {GRID_SIZE:.4f}  (hex width; height = {HEX_ROW})")
