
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

    lowering = np.where(
        valid,
        difference < -0.001,
        False
    )

    severe = np.where(
        valid,
        difference < -10,
        False
    )

    height, width = difference.shape

    print("BREACHING EDGE ANALYSIS\n")

    for distance in [5, 10, 20, 30]:

        edge = np.zeros((height, width), dtype=bool)

        edge[:distance, :] = True
        edge[-distance:, :] = True
        edge[:, :distance] = True
        edge[:, -distance:] = True

        edge_lowered = lowering & edge
        edge_severe = severe & edge

        print(f"Within {distance} pixels of boundary:")
        print("Changed pixels:", np.sum(edge_lowered))
        print("Severely lowered pixels:", np.sum(edge_severe))
        print("-" * 40)

    interior = np.ones((height, width), dtype=bool)
    interior[:30, :] = False
    interior[-30:, :] = False
    interior[:, :30] = False
    interior[:, -30:] = False

    interior_values = difference[valid & interior]

    print("\nINTERIOR (more than 30 pixels from edge)")
    print("Maximum elevation change:",
          np.min(interior_values), "m")
    print("Pixels lowered by more than 10m:",
          np.sum(interior_values < -10))
