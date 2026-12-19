import os
import numpy as np
import rasterio
from rasterio.transform import xy
from rasterio.warp import transform

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "mumbai_dem_utm.tif"
)

with rasterio.open(path) as src:

    dem = src.read(1).astype("float64")
    valid = src.read_masks(1) > 0

    negative = valid & (dem < 0)

    rows, cols = np.where(negative)

    print("NEGATIVE ELEVATION LOCATION ANALYSIS\n")

    print("Total negative pixels:", len(rows))

    print("\nSpatial distribution:")

    row_mid = dem.shape[0] // 2
    col_mid = dem.shape[1] // 2

    regions = {
        "Top-left": (rows < row_mid) & (cols < col_mid),
        "Top-right": (rows < row_mid) & (cols >= col_mid),
        "Bottom-left": (rows >= row_mid) & (cols < col_mid),
        "Bottom-right": (rows >= row_mid) & (cols >= col_mid)
    }

    for name, mask in regions.items():
        print(f"{name}: {np.sum(mask)}")

    print("\nLocations of the 10 lowest pixels:")

    lowest_indices = np.argsort(dem[negative])[:10]

    for index in lowest_indices:

        row = rows[index]
        col = cols[index]

        x, y = xy(src.transform, row, col)

        lon, lat = transform(
            src.crs,
            "EPSG:4326",
            [x],
            [y]
        )

        print(
            f"Elevation: {dem[row, col]:.2f}m | "
            f"Latitude: {lat[0]:.6f} | "
            f"Longitude: {lon[0]:.6f}"
        )

    print("\nNegative elevation bounding box:")

    x_min, y_min = xy(
        src.transform,
        rows.max(),
        cols.min()
    )

    x_max, y_max = xy(
        src.transform,
        rows.min(),
        cols.max()
    )

    print("Row range:", rows.min(), "to", rows.max())
    print("Column range:", cols.min(), "to", cols.max())