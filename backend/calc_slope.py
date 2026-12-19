
import rasterio
import numpy as np

from rasterio.transform import xy

input_file = "data/raw/mumbai_dem.tif"
output_file = "data/processed/mumbai_slope.tif"

with rasterio.open(input_file) as src:

    elevation = src.read(1).astype("float32")

    # Convert masked / NoData pixels to NaN
    if src.nodata is not None:
        elevation[elevation == src.nodata] = np.nan

    # Approximate pixel dimensions in metres
    latitude = (src.bounds.top + src.bounds.bottom) / 2

    pixel_height = abs(src.res[1]) * 111320
    pixel_width = abs(src.res[0]) * 111320 * np.cos(
        np.radians(latitude)
    )

    # Calculate elevation gradients
    gradient_y, gradient_x = np.gradient(
        elevation,
        pixel_height,
        pixel_width
    )

    # Calculate slope in degrees
    slope = np.degrees(
        np.arctan(np.sqrt(gradient_x**2 + gradient_y**2))
    )

    slope = slope.astype("float32")

    profile = src.profile.copy()
    profile.update(
        dtype="float32",
        count=1,
        nodata=-9999,
        compress="lzw"
    )

    slope[np.isnan(slope)] = -9999

    with rasterio.open(output_file, "w", **profile) as dst:
        dst.write(slope, 1)

    valid_slope = slope[slope != -9999]

    print("Slope raster created:", output_file)
    print("Minimum slope:", np.min(valid_slope))
    print("Maximum slope:", np.max(valid_slope))
    print("Mean slope:", np.mean(valid_slope))
    print("Median slope:", np.median(valid_slope))

    print("\nSlope categories:")
    print("Flat (0-2 degrees):", np.sum(valid_slope < 2))
    print("Gentle (2-5 degrees):", np.sum(
        (valid_slope >= 2) & (valid_slope < 5)
    ))
    print("Moderate (5-15 degrees):", np.sum(
        (valid_slope >= 5) & (valid_slope < 15)
    ))
    print("Steep (15+ degrees):", np.sum(valid_slope >= 15))
