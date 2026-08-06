#%%
import xarray as xr
import rioxarray as rxr
from glob import glob
from constants import  CEH_LC_DIR
import numpy as np
from ufuncs import local_cluster

def open_ceh_data(year, res, gb_or_ni='gb'):
    dirpath = CEH_LC_DIR + f"{res}/{year}/data/"
    tif_fpaths = glob(dirpath + f"*{gb_or_ni}*.tif")
    das = []
    for tif_fpath in tif_fpaths:

        fname = tif_fpath.split("/")[-1]
        if res == '1km':
            var_name = "_".join(fname.split(".")[0].split("_")[1:3])
        elif res == '25m':
            var_name = 'lc'
        da = rxr.open_rasterio(tif_fpath, masked=True, chunks={'x':1000, 'y':1000}).squeeze()
        da.name = var_name
        das.append(da)
    if len(das) > 1:
        ds = xr.merge(das, join='outer')
        return ds
    else:
        return das[0]

def load_25m_ceh_data():
    BAND_VAR_NAMES = {0: 'lctype', 1: 'purity', 2: 'confidence'}
    dss = []
    for year in [2018, 2024]:
        da = open_ceh_data(year, res='25m')
        # convert band dimension to data vars
        da = da.assign_coords({'band': [BAND_VAR_NAMES[i] for i in range(da.sizes['band'])]})
        ds = da.to_dataset(dim='band')
        ds = ds.assign_coords({'year': year})
        dss.append(ds)

    ds = xr.concat(dss, dim='year')
    return ds


def calc_forest_change(da):

    # mask = da.loc[{'year': 2018}].notnull() & da.loc[{'year': 2024}].notnull()

    start_forest = da.loc[{'year': 2018}].isin([1,2])
    start_nonforest = ~start_forest
    end_forest = da.loc[{'year': 2024}].isin([1,2])
    end_nonforest = ~end_forest

    forest_gain = start_nonforest & end_forest
    forest_loss = start_forest & end_nonforest

    forest_change = xr.Dataset({
        'gain': forest_gain.astype("uint8"),
        'loss': forest_loss.astype("uint8"),
        # 'landmask': mask.astype("uint8")
    })
    return forest_change

def main():
    da = load_25m_ceh_data()['lctype']
    forest_change = calc_forest_change(da)
    spath = CEH_LC_DIR + "forest_change/forest_change.zarr"
    encoding = {var: {"_FillValue": 255, "dtype": "uint8"} for var in forest_change.data_vars}
    # save as zarr with compression
    forest_change.to_zarr(spath, mode='w', encoding=encoding, consolidated=True)
#%%
if __name__ == "__main__":
    with local_cluster(n_workers=16, threads_per_worker=1, memory_limit='20GB', suppress_dask_warnings=True) as client:
        main()