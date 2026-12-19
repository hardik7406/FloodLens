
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

    original_valid = original.read_masks(1) > 0
    filled_valid = filled.read_masks(1) > 0

    valid = original_valid & filled_valid

    difference = filled_data[valid] - original_data[valid]

    changed = difference > 0.001

    print("DEM FILLING COMPARISON\n")

    print("Original dimensions:", original.width, "x", original.height)
    print("Filled dimensions:", filled.width, "x", filled.height)

    print("\nValid pixels:", len(difference))
    print("Changed pixels:", np.sum(changed))
    print("Percentage changed:", 
          np.sum(changed) / len(difference) * 100)

    print("\nElevation difference (metres):")
    print("Minimum:", np.min(difference))
    print("Maximum:", np.max(difference))
    print("Mean:", np.mean(difference))
    print("Median:", np.median(difference))

    print("\nDifference percentiles:")
    for p in [90, 95, 99, 99.9]:
        print(f"{p}th percentile:", np.percentile(difference, p))
