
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

    valid = (
        (original.read_masks(1) > 0) &
        (breached.read_masks(1) > 0)
    )

    difference = breached_data - original_data

    changes = difference[valid]

    lowered = changes < -0.001
    raised = changes > 0.001

    lowering = -changes[lowered]

    print("DETAILED BREACH ANALYSIS\n")

    print("Pixels lowered:", np.sum(lowered))
    print("Pixels raised:", np.sum(raised))

    print("\nLowering magnitude distribution:")

    for threshold in [1, 2, 5, 10, 20, 30]:
        count = np.sum(lowering > threshold)

        print(
            f"More than {threshold} metres:",
            count,
            f"({count / len(changes) * 100:.3f}%)"
        )

    # Find location of maximum lowering
    difference[~valid] = np.nan

    row, col = np.unravel_index(
        np.nanargmin(difference),
        difference.shape
    )

    x, y = original.transform * (col + 0.5, row + 0.5)

    print("\nLocation of maximum lowering:")
    print("Row:", row)
    print("Column:", col)
    print("Easting:", x)
    print("Northing:", y)

    print("Original elevation:",
          original_data[row, col], "m")

    print("Breached elevation:",
          breached_data[row, col], "m")

    print("Elevation change:",
          difference[row, col], "m")
