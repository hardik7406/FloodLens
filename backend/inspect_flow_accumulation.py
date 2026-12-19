
import os
import numpy as np
import rasterio

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

raster_path = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "mumbai_flow_accumulation.tif"
)

with rasterio.open(raster_path) as src:
    data = src.read(1)
    nodata = src.nodata

    valid = data != nodata if nodata is not None else np.isfinite(data)
    values = data[valid]

    print("FLOW ACCUMULATION STATISTICS\n")
    print("Raster dimensions:", src.width, "x", src.height)
    print("CRS:", src.crs)
    print("Valid pixels:", len(values))
    print("Minimum:", np.min(values))
    print("Maximum:", np.max(values))
    print("Mean:", np.mean(values))
    print("Median:", np.median(values))

    print("\nPercentiles:")
    for p in [75, 90, 95, 99, 99.9]:
        print(f"{p}th percentile:", np.percentile(values, p))
