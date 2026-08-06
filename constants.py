#%%
import numpy as np

# dirs
STORAGE_DIR = "/uolstore/Research/b/b0122/Users/shared/ukforest-temp/"
CEH_LC_DIR = STORAGE_DIR + "ceh-lc/"


######## tile bounds for glcluc data
westlimit = -10
southlimit = 50
eastlimit = 2
northlimit = 60

UK_LATLON_BOUNDS = {
    "west": westlimit,
    "south": southlimit,
    "east": eastlimit,
    "north": northlimit,
}

def get_tile_strings(UK_LATLON_BOUNDS):

    westlimit = UK_LATLON_BOUNDS["west"]
    southlimit = UK_LATLON_BOUNDS["south"]
    eastlimit = UK_LATLON_BOUNDS["east"]
    northlimit = UK_LATLON_BOUNDS["north"]

    lat_tiles = np.arange(
        southlimit+10,
        northlimit+10,
        10,
        dtype=int)

    lon_tiles = np.arange(
        westlimit,
        eastlimit,
        10,
        dtype=int
    )

    tile_strings = []
    for lat in lat_tiles:
            for lon in lon_tiles:

                lat_str = f"{abs(lat):02d}{'N' if lat >= 0 else 'S'}"
                lon_str = f"{abs(lon):03d}{'E' if lon >= 0 else 'W'}"
                tile_strings.append((lat_str, lon_str))
    return tile_strings

TILE_STRINGS = get_tile_strings(UK_LATLON_BOUNDS)