
import rasterio
import numpy as np
import matplotlib.pyplot as plt

file_path = "data/raw/mumbai_dem.tif"

with rasterio.open(file_path) as dataset:
    elevation = dataset.read(1, masked=True)

    bounds = dataset.bounds

    plt.figure(figsize=(12, 9))

    image = plt.imshow(
        elevation,
        cmap="terrain",
        extent=[
            bounds.left,
            bounds.right,
            bounds.bottom,
            bounds.top
        ],
        origin="upper"
    )

    plt.colorbar(image, label="Elevation (meters)")

    plt.title("FloodLens - Mumbai Digital Elevation Model")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")

    plt.tight_layout()
    plt.savefig("mumbai_elevation.png", dpi=200)
    plt.show()


# Additional diagnostics
values = elevation.compressed()

print("\n--- DEM VISUAL DIAGNOSTICS ---")

print("Top-left elevation:", elevation[0, 0])
print("Top-right elevation:", elevation[0, -1])
print("Bottom-left elevation:", elevation[-1, 0])
print("Bottom-right elevation:", elevation[-1, -1])

print("\nElevation percentiles:")
for p in [1, 5, 10, 25, 50, 75, 90, 95, 99]:
    print(f"{p}%:", np.percentile(values, p))

print("\nNegative elevations:", np.sum(values < 0))
print("Elevations below 2m:", np.sum(values < 2))
print("Elevations below 5m:", np.sum(values < 5))
