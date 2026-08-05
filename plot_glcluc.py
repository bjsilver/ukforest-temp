#%%
import xarray as xr
import rioxarray as rxr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from constants import STORAGE_DIR, TILE_STRINGS, UK_LATLON_BOUNDS
from dask.diagnostics import ProgressBar
import cartopy.feature as cfeature



def load_glcluc_data():
    das = []
    for tile_string in TILE_STRINGS:
        lat_str, lon_str = tile_string
        filename = f"{lat_str}_{lon_str}_2000-2020change.tif"
        filepath = STORAGE_DIR + "glcluc/" + filename

        # Open the GeoTIFF file using rioxarray
        da = rxr.open_rasterio(filepath, chunks={"x": 1000, "y": 1000})
        da = da.squeeze()
        da = da.rename({'x': 'lon', 'y': 'lat'})
        das.append(da)

    combined_da = xr.combine_by_coords(das, combine_attrs="override")

    combined_da = combined_da.loc[{'lat': slice(UK_LATLON_BOUNDS["north"], UK_LATLON_BOUNDS["south"]),
                                   'lon': slice(UK_LATLON_BOUNDS["west"], UK_LATLON_BOUNDS["east"])}]
    return combined_da


da = load_glcluc_data()

#%%
with ProgressBar():
    # extract values between 73 and 96 and normalize to 0 to 23
    gain = da.where((da >= 73) & (da <= 96)) - 70
    gain = gain.fillna(0)
    gain_coarse = gain.coarsen(lat=10, lon=10, boundary="trim").mean()
    # replace <1 with np.nan
    gain_coarse = gain_coarse.where(gain_coarse >= .2)
    gain_coarse = gain_coarse.compute(num_workers=16, memory_limit="4GB", scheduler="threads")

#%%



fig, ax = plt.subplots(figsize=(10, 10), subplot_kw={'projection': ccrs.PlateCarree()})
ax.set_extent([UK_LATLON_BOUNDS["west"], UK_LATLON_BOUNDS["east"], UK_LATLON_BOUNDS["south"], UK_LATLON_BOUNDS["north"]], crs=ccrs.PlateCarree())
ax.add_feature(cfeature.OCEAN, zorder=0)
ax.add_feature(cfeature.LAND, zorder=0)
gain_coarse.plot(ax=ax, cmap='Greens', 
                 #norm = plt.Normalize(vmin=0, vmax=23),
                 vmin=0,
                 cbar_kwargs={'label': 'mean tree height gain [m] (2000-2020)',
                              'shrink': 0.5, 'orientation': 'vertical'},
    
                 zorder=1, transform=ccrs.PlateCarree())
ax.set_title('')
fig.savefig('gain.png', dpi=600, bbox_inches='tight', pad_inches=0.1)