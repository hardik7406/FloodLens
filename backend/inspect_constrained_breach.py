
import os
import numpy as np
import rasterio

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

original_path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")
breached_path = os.path.join(
    DATA_DIR,
    "mumbai_dem_breached_constrained.tif"
)

with rasterio.open(original_path) as original, \
     rasterio.open(breached_path) as breached:

    original_data = original.read(1).astype("float64")
    breached_data = breached.read(1).astype("float64")

    valid = (
        (original.read_masks(1) > 0) &
        (breached.read_masks(1) > 0)
    )

    difference = breached_data[valid] - original_data[valid]

    lowered = difference < -0.001
    raised = difference > 0.001

    lowering = -difference[lowered]

    print("CONSTRAINED BREACHING COMPARISON\n")

    print("Valid pixels:", len(difference))
    print("Changed pixels:", np.sum(lowered | raised))

    print("Percentage changed:",
          np.mean(lowered | raised) * 100)

    print("\nElevation difference:")
    print("Minimum:", np.min(difference))
    print("Maximum:", np.max(difference))
    print("Mean:", np.mean(difference))
    print("Median:", np.median(difference))

    print("\nPixels lowered:", np.sum(lowered))
    print("Pixels raised:", np.sum(raised))

    print("\nLowering distribution:")

    for threshold in [1, 2, 5, 10, 20, 30]:
        count = np.sum(lowering > threshold)

        print(
            f"More than {threshold}m:",
            count,
            f"({count / len(difference) * 100:.3f}%)"
        )

    if len(lowering) > 0:
        print("\nMaximum lowering:", np.max(lowering))
        print("Mean lowering:", np.mean(lowering))
