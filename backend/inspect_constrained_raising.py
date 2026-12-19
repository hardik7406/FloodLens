
import os
import numpy as np
import rasterio

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

original_path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")
constrained_path = os.path.join(
    DATA_DIR,
    "mumbai_dem_breached_constrained.tif"
)

with rasterio.open(original_path) as original, \
     rasterio.open(constrained_path) as constrained:

    a = original.read(1).astype("float64")
    b = constrained.read(1).astype("float64")

    valid = (
        (original.read_masks(1) > 0) &
        (constrained.read_masks(1) > 0)
    )

    difference = b - a
    values = difference[valid]

    raised = values > 0.001
    increases = values[raised]

    print("CONSTRAINED DEM RAISING ANALYSIS\n")

    print("Pixels raised:", len(increases))
    print("Mean increase:", np.mean(increases))
    print("Maximum increase:", np.max(increases))

    print("\nElevation increase distribution:")

    for threshold in [0.1, 1, 2, 5, 10, 20, 30]:
        count = np.sum(increases > threshold)
        print(
            f"More than {threshold}m:",
            count,
            f"({count / len(values) * 100:.3f}% of valid pixels)"
        )

    # Maximum increase location
    difference[~valid] = np.nan

    row, col = np.unravel_index(
        np.nanargmax(difference),
        difference.shape
    )

    print("\nMaximum increase location:")
    print("Row:", row)
    print("Column:", col)
    print("Original elevation:", a[row, col])
    print("Constrained elevation:", b[row, col])
    print("Elevation increase:", difference[row, col])

    # Regional analysis
    height, width = difference.shape
    boundaries = np.linspace(0, width, 5, dtype=int)

    print("\nREGIONAL RAISING ANALYSIS\n")

    for i in range(4):
        region_valid = valid[:, boundaries[i]:boundaries[i+1]]
        region_diff = difference[:, boundaries[i]:boundaries[i+1]]

        region_values = region_diff[region_valid]
        changed = region_values > 0.001

        print(
            f"Region {i+1}: "
            f"{np.sum(changed)} raised pixels, "
            f"{np.mean(changed)*100:.2f}% changed, "
            f"maximum increase {np.max(region_values):.2f}m"
        )
