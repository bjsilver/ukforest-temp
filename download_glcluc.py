#%%

from constants import STORAGE_DIR, TILE_STRINGS
import numpy as np
from pathlib import Path
import requests


HANSEN_URL_BASE = "https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/v2/"


# Bands to download
bands = [
    "treecover2000",
    "lossyear",
    "gain",
]


download_urls = []

for lat_str, lon_str in TILE_STRINGS:
    

            url = (
                f"{HANSEN_URL_BASE}"
                f"2000-2020change/{lat_str}_{lon_str}.tif"
            )

            download_urls.append(url)

out_dir = Path(STORAGE_DIR) / "glcluc"
out_dir.mkdir(parents=True, exist_ok=True)

#%%
for url in download_urls:

    filename = url.split("/")[-1][:-4]+"_"+url.split("/")[-2]+".tif"
    outfile = out_dir / filename

    if outfile.exists():
        print(f"Skipping {filename}")
        continue

    print(f"Downloading {filename}...")

    r = requests.get(url, stream=True)
    r.raise_for_status()

    with open(outfile, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)

print("Done!")