"""Build a small Kazakhstan comparison from public elevation grids."""
import json
import sys
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from scipy.ndimage import gaussian_filter
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.ml.features import dem_patch_features

sites = [
    ("Bokty Mountain", 43.42249, 53.79967),
    ("Kyzylkup", 43.49001, 53.79552),
    ("Charyn Canyon", 43.3581, 79.0925),
    ("Sor Tuzbair", 44.00778, 53.23961),
    ("Torysh", 44.3614, 51.5611),
    ("Bozzhyra", 43.41397, 54.07343),
]
cache = Path(sys.argv[1])
cache.mkdir(exist_ok=True, parents=True)


def fetch(name, url):
    path = cache / name
    if not path.exists():
        urlretrieve(url, path.with_suffix(".part"))
        path.with_suffix(".part").replace(path)
    return path


def earth(lat, lon):
    grid = np.full((32, 32), np.nan)
    for y in range(int(lat-.08), int(lat+.08)+1):
        for x in range(int(lon-.11), int(lon+.11)+1):
            tile = f"Copernicus_DSM_COG_10_N{y}_00_E{x:03}_00_DEM"
            path = fetch(f"{y}{x}.tif", f"https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif")
            with rasterio.open(path) as ds:
                reproject(rasterio.band(ds, 1), grid, dst_crs=f"+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84",
                          dst_transform=rasterio.transform.from_origin(-7408, 7408, 463, 463),
                          resampling=Resampling.average, init_dest_nodata=False)
    if not np.isfinite(grid).all():
        raise ValueError("Incomplete Earth coverage")
    return grid


def features(z):
    return np.array([list(dem_patch_features(gaussian_filter(z, s), 463, 463).values())
                     for s in (1, 2, 4)])


url = "https://pds-geosciences.wustl.edu/mgs/mgs-m-mola-5-megdr-l3-v1/mgsl_300x/meg128/megt88n090hb.img"
mola = np.memmap(fetch("mars.img", url), dtype=">i2", mode="r", shape=(5632, 11520))
# MOLA longitude pixels narrow toward the pole. Average onto metric cells.
refs, coords = [], []
for lat in range(56, 65):
    for lon in range(91, 120):
        r, c = (88-lat)*128, (lon-90)*128
        edges = np.rint(np.arange(-16, 17)/np.cos(np.radians(lat))).astype(int)+c
        z = np.column_stack([mola[r-16:r+16, a:b].mean(axis=1) for a, b in zip(edges, edges[1:])])
        refs.append(features(z))
        coords.append((lat, lon))

grids = [earth(lat, lon) for _, lat, lon in sites]
X = np.log1p(np.asarray(refs))
Y = np.log1p(np.array([features(z) for z in grids]))
distance = np.zeros(len(sites))
for i in range(3):
    scaler = StandardScaler().fit(X[:, i])
    knn = NearestNeighbors(n_neighbors=5).fit(scaler.transform(X[:, i]))
    d, ix = knn.kneighbors(scaler.transform(Y[:, i]))
    distance += d.mean(axis=1)/3
    if i == 0:
        nearest = ix[:, 0]
        # Compare standardized values at the finest smoothing scale only.
        gaps = np.abs(scaler.transform(Y[:, i]) - scaler.transform(X[nearest, i]))
        labels = ["relief", "elevation variability", "roughness", "median slope",
                  "90th percentile slope", "99th percentile slope", "curvature variability",
                  "texture contrast", "texture uniformity", "texture energy"]
        assert gaps.shape[1] == len(labels)
rows = [dict(name=name, lat=lat, lon=lon, relief=round(float(np.ptp(grids[j]))),
             closest=labels[gaps[j].argmin()], largestGap=labels[gaps[j].argmax()],
             distance=round(float(distance[j]), 4), mars=coords[nearest[j]])
        for j, (name, lat, lon) in enumerate(sites)]
rows.sort(key=lambda row: row["distance"])
print("export const kazakhstan = " + json.dumps(rows, indent=2))
