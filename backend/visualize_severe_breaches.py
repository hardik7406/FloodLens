
import os
import numpy as np
import rasterio
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

original_path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")
breached_path = os.path.join(DATA_DIR, "mumbai_dem_breached.tif")

output_path = os.path.join(
    DATA_DIR,
    "mumbai_severe_breaches.png"
)

with rasterio.open(original_path) as original, \
     rasterio.open(breached_path) as breached:

    original_data = original.read(1).astype("float32")
    breached_data = breached.read(1).astype("float32")

    valid = (
        (original.read_masks(1) > 0) &
        (breached.read_masks(1) > 0)
    )

    difference = breached_data - original_data

    severe = np.where(
        valid & (difference < -10),
        -difference,
        np.nan
    )

    fig, axes = plt.subplots(1, 2, figsize=(15, 7))

    original_display = np.where(valid, original_data, np.nan)

    axes[0].imshow(original_display, cmap="terrain")
    axes[0].set_title("Original DEM")

    image = axes[1].imshow(
        severe,
        cmap="inferno",
        vmin=10,
        vmax=40
    )

    axes[1].set_title("Severe Breaching (>10 m)")

    fig.colorbar(
        image,
        ax=axes[1],
        label="Elevation lowering (metres)"
    )

    for ax in axes:
        ax.set_xlabel("Raster columns")
        ax.set_ylabel("Raster rows")

    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.show()

print("Map saved:", output_path)
