
import os
import numpy as np
import rasterio

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

original_path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")
filled_path = os.path.join(DATA_DIR, "mumbai_dem_filled.tif")

with rasterio.open(original_path) as original, \
     rasterio.open(filled_path) as filled:

    original_data = original.read(1).astype("float64")
    filled_data = filled.read(1).astype("float64")

    valid = (
        (original.read_masks(1) > 0) &
        (filled.read_masks(1) > 0)
    )

    difference = filled_data - original_data

    width = original.width
    boundaries = np.linspace(0, width, 5, dtype=int)

    print("\nREGIONAL DEM FILLING ANALYSIS\n")

    for i in range(4):
        start = boundaries[i]
        end = boundaries[i + 1]

        region_valid = valid[:, start:end]
        region_diff = difference[:, start:end][region_valid]

        changed = region_diff > 0.001

        print(f"REGION {i + 1} (columns {start}-{end - 1})")
        print("Changed pixels:", np.sum(changed))
        print(
            "Percentage changed:",
            round(np.mean(changed) * 100, 2), "%"
        )
        print("Mean elevation increase:",
              round(np.mean(region_diff), 3), "m")
        print("Maximum increase:",
              round(np.max(region_diff), 3), "m")
        print("-" * 40)

