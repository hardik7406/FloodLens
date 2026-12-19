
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

    height, width = difference.shape

    interior = np.zeros((height, width), dtype=bool)
    interior[30:-30, 30:-30] = True

    severe = (
        valid &
        interior &
        (difference < -10)
    )

    rows, cols = np.where(severe)

    changes = difference[rows, cols]

    order = np.argsort(changes)

    print("TOP 15 INTERIOR BREACHES\n")

    for index in order[:15]:
        row = rows[index]
        col = cols[index]

        x, y = original.transform * (col + 0.5, row + 0.5)

        print(
            f"Row: {row}, Column: {col}, "
            f"Original: {original_data[row, col]:.2f} m, "
            f"Breached: {breached_data[row, col]:.2f} m, "
            f"Change: {difference[row, col]:.2f} m"
        )

    print("\nSEVERE BREACHES BY REGION\n")

    boundaries = np.linspace(0, width, 5, dtype=int)

    for i in range(4):
        region = (
            severe[:, boundaries[i]:boundaries[i + 1]]
        )

        print(
            f"Region {i + 1}: {np.sum(region)} "
            "pixels lowered by more than 10 m"
        )
