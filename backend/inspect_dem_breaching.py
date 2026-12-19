
import os
import numpy as np
import rasterio

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

original_path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")
breached_path = os.path.join(DATA_DIR, "mumbai_dem_breached.tif")

with rasterio.open(original_path) as original, \
     rasterio.open(breached_path) as breached:

    original_data = original.read(1).astype("float64")
    breached_data = breached.read(1).astype("float64")

    original_valid = original.read_masks(1) > 0
    breached_valid = breached.read_masks(1) > 0

    valid = original_valid & breached_valid

    difference = breached_data[valid] - original_data[valid]

    changed = difference < -0.001

    print("DEM BREACHING COMPARISON\n")

    print("Original dimensions:",
          original.width, "x", original.height)

    print("Breached dimensions:",
          breached.width, "x", breached.height)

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
        print(f"{p}th percentile:",
              np.percentile(difference, p))

    print("\nElevation lowering:")
    lowering = -difference[difference < -0.001]

    if len(lowering) > 0:
        print("Maximum lowering:", np.max(lowering))
        print("Mean lowering:", np.mean(lowering))
    else:
        print("No significant lowering detected.")
