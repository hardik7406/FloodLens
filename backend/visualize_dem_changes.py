
import os
import numpy as np
import rasterio
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

original_path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")
filled_path = os.path.join(DATA_DIR, "mumbai_dem_filled.tif")

output_path = os.path.join(
    DATA_DIR,
    "mumbai_dem_fill_difference.png"
)

with rasterio.open(original_path) as original, \
     rasterio.open(filled_path) as filled:

    original_data = original.read(1).astype("float32")
    filled_data = filled.read(1).astype("float32")

    valid = (
        (original.read_masks(1) > 0) &
        (filled.read_masks(1) > 0)
    )

    difference = np.full(
        original_data.shape,
        np.nan,
        dtype="float32"
    )

    difference[valid] = (
        filled_data[valid] - original_data[valid]
    )

plt.figure(figsize=(12, 8))

image = plt.imshow(
    difference,
    cmap="inferno",
    vmin=0,
    vmax=10
)

plt.colorbar(
    image,
    label="Elevation increase (metres)"
)

plt.title("Mumbai DEM: Elevation Changes After Depression Filling")
plt.xlabel("Raster columns")
plt.ylabel("Raster rows")

plt.tight_layout()
plt.savefig(output_path, dpi=200)
plt.show()

print("Difference map saved to:", output_path)
