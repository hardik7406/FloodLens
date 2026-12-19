
import os
import numpy as np
import rasterio

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")

with rasterio.open(path) as src:

    dem = src.read(1).astype("float64")
    valid = src.read_masks(1) > 0

    values = dem[valid]

    print("ORIGINAL DEM ELEVATION ANALYSIS\n")

    print("Minimum:", np.min(values))
    print("Maximum:", np.max(values))
    print("Mean:", np.mean(values))

    print("\nNegative elevation distribution:")

    for threshold in [0, -1, -2, -5, -10, -20]:
        count = np.sum(values < threshold)

        print(
            f"Below {threshold}m:",
            count,
            f"({count / len(values) * 100:.2f}%)"
        )

    print("\nElevation bands:")

    for lower, upper in [
        (-30, -10),
        (-10, -5),
        (-5, 0),
        (0, 2),
        (2, 5),
        (5, 10),
        (10, 20),
        (20, 50),
        (50, 100),
        (100, 400)
    ]:

        count = np.sum(
            (values >= lower) & (values < upper)
        )

        print(f"{lower} to {upper}m: {count}")
