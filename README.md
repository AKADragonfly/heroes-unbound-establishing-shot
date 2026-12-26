# Heroes Unbound - Establishing Shot

Zone maps for the city of Del Rey, packaged as Foundry scenes.

## Grid - VERIFIED, do not change without re-verifying

These values were taken from a working scene exported from the live game, not
derived from theory. An earlier build guessed at them twice and was wrong twice.

    width x height   native, unscaled (Zone 3 = 7300 x 6600)
    grid.type        5      HEXEVENQ - flat-top, EVEN columns offset
    grid.size        100    the ROW SPACING, NOT the point-to-point width
    padding          0.25

Check: 6600 / 100 = 66.0000 hex rows exactly, and Calle Montclair measures
3 hexes across.

Three things that each break alignment on their own:

- `size` is the centre-to-centre distance between hexes in a column. Setting it
  to the point-to-point width (size * 2/sqrt(3)) makes every hex about 15% too
  tall; a 3-hex street then measures 2.6 hexes.
- `type` 4 (HEXODDQ) offsets the opposite columns from type 5, sliding the grid
  half a row against the artwork.
- `padding` changes where the grid ORIGIN sits, because Foundry lays the grid
  from the corner of the padded canvas rather than the image. It must match.

The maps are shipped at native resolution to match the reference exactly.
Zone 2 and Zone 4 are 8000 px, which is close to the 8192 px texture limit some
GPUs enforce; integrated graphics capped at 4096 px may fail to render them. If
that ever becomes a problem, scale the images and `grid.size` by the SAME factor
(0.75 gives 6000 px and size 75) - the ratio is what matters.

## Ruler

`distance: 1`, `units: "hex"`, so the ruler counts hexes, matching the movement
figures on the character sheets. This is the one deliberate departure from the
reference scene, which uses `distance: 2` / `units: "m"`. Each hex is 2 metres.

## Structure

    Del Rey
      Old Town District
        Devil's Den
        Tomorrow District
      Colonial District
        La Cruz
      New Town District
        UC Del Rey

Internal keys remain ZONE_1..ZONE_4 and are what ids are hashed from; the
display names above are free to change.

Districts are defined in `build_scenes.py` (`DISTRICTS`, `DISTRICT_OF`). Folder
ids are hashed from internal keys (`OLD_TOWN`...), so a district can be renamed
without rebuilding its contents' relationships.

## Renaming

Scene ids are hashed from internal keys (ZONE_1 ...), not display names. Rename
freely; ids never move, so tokens, notes and journal links stay attached.
Renames made inside Foundry are display-only and are overwritten on rebuild -
send new names to be put in the source instead.

## Rebuilding

    python3 build_maps.py      # encode WebP from maps_raw/
    python3 build_scenes.py    # emit scene documents to src/scenes/
    node compile.mjs           # pack into packs/scenes (LevelDB)

## Version History

**1.3.0** - Foundry v14
- Compatible with Foundry v13 and v14; installs and updates from GitHub.
- No changes to maps, scenes, grid or folders.

## Source

The build source lives in `heroes-unbound-establishing-shot-source/`: the build
scripts, the original map art (`maps_raw/`) and the scene documents
(`src/scenes/`). Run the Rebuilding commands from inside that folder. Foundry
installs from the release zip, so this folder doesn't affect installs or updates.
