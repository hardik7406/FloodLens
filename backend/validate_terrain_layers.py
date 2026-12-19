
import rasterio
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

files = {
    "Elevation": DATA_DIR / "mumbai_dem_utm.tif",
    "Slope": DATA_DIR / "mumbai_slope_utm_corrected.tif",
    "Waterway Distance": DATA_DIR / "mumbai_waterway_distance.tif"
}

datasets = {}

print("VALIDATING FLOODLENS TERRAIN LAYERS\n")

for name, path in files.items():
    with rasterio.open(path) as src:
        data = src.read(1)

        valid = np.isfinite(data)

        if src.nodata is not None:
            if np.isnan(src.nodata):
                valid &= np.isfinite(data)
            else:
                valid &= data != src.nodata

        datasets[name] = {
            "valid": valid,
            "crs": src.crs,
            "transform": src.transform,
            "shape": data.shape,
            "bounds": src.bounds,
            "resolution": src.res
        }

        print(f"\n{name}")
        print("CRS:", src.crs)
        print("Dimensions:", src.width, "x", src.height)
        print("Resolution:", src.res)
        print("Valid pixels:", np.count_nonzero(valid))

# Check alignment
reference = datasets["Elevation"]

print("\n--- ALIGNMENT CHECK ---")

for name, item in datasets.items():
    aligned = (
        item["crs"] == reference["crs"]
        and item["transform"] == reference["transform"]
        and item["shape"] == reference["shape"]
    )

    print(f"{name} aligned with elevation:", aligned)

# Find pixels valid in all three datasets
common_valid = (
    datasets["Elevation"]["valid"]
    & datasets["Slope"]["valid"]
    & datasets["Waterway Distance"]["valid"]
)

print("\n--- COMMON VALID COVERAGE ---")
print("Common valid pixels:", np.count_nonzero(common_valid))
print(
    "Coverage:",
    round(np.count_nonzero(common_valid) / common_valid.size * 100, 2),
    "%"
)
