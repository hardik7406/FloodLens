
import rasterio
import numpy as np

file_path = "data/processed/mumbai_waterway_distance.tif"

with rasterio.open(file_path) as src:
    distance = src.read(1)

    print("CRS:", src.crs)
    print("Dimensions:", src.width, "x", src.height)
    print("Resolution:", src.res)
    print("Bounds:", src.bounds)
    print("NoData:", src.nodata)

    valid = distance != src.nodata
    values = distance[valid]

    print("\nValid pixels:", len(values))
    print("Minimum:", np.min(values))
    print("Maximum:", np.max(values))
    print("Mean:", np.mean(values))
    print("Median:", np.median(values))

    print("\nDistance categories:")

    categories = {
        "0-100m": (0, 100),
        "100-250m": (100, 250),
        "250-500m": (250, 500),
        "500-1000m": (500, 1000),
        "Above 1000m": (1000, float("inf"))
    }

    for name, (lower, upper) in categories.items():
        count = np.count_nonzero(
            (values >= lower) & (values < upper)
        )
        print(f"{name}: {count}")
