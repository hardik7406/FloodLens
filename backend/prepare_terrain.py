
import rasterio
import numpy as np

from rasterio.warp import calculate_default_transform, reproject
from rasterio.enums import Resampling

input_file = "data/raw/mumbai_dem.tif"
dem_output = "data/processed/mumbai_dem_utm.tif"
slope_output = "data/processed/mumbai_slope_utm.tif"

target_crs = "EPSG:32643"
nodata = -9999.0

# STEP 1: Reproject DEM into metres
with rasterio.open(input_file) as src:

    transform, width, height = calculate_default_transform(
        src.crs,
        target_crs,
        src.width,
        src.height,
        *src.bounds
    )

    profile = src.profile.copy()
    profile.update(
        crs=target_crs,
        transform=transform,
        width=width,
        height=height,
        dtype="float32",
        count=1,
        nodata=nodata,
        compress="lzw"
    )

    projected_dem = np.full(
        (height, width),
        nodata,
        dtype="float32"
    )

    reproject(
        source=rasterio.band(src, 1),
        destination=projected_dem,
        src_transform=src.transform,
        src_crs=src.crs,
        src_nodata=src.nodata,
        dst_transform=transform,
        dst_crs=target_crs,
        dst_nodata=nodata,
        resampling=Resampling.bilinear
    )

    with rasterio.open(dem_output, "w", **profile) as dst:
        dst.write(projected_dem, 1)

print("Projected DEM created:", dem_output)

# STEP 2: Calculate slope in metres
valid = projected_dem != nodata

elevation = projected_dem.copy()
elevation[~valid] = np.nan

pixel_size_y = abs(transform.e)
pixel_size_x = abs(transform.a)

gradient_y, gradient_x = np.gradient(
    elevation,
    pixel_size_y,
    pixel_size_x
)

slope = np.degrees(
    np.arctan(np.sqrt(gradient_x**2 + gradient_y**2))
)

slope[~valid] = nodata
slope[~np.isfinite(slope)] = nodata

# STEP 3: Save slope raster
with rasterio.open(slope_output, "w", **profile) as dst:
    dst.write(slope.astype("float32"), 1)

valid_slope = slope[slope != nodata]

print("\nProjected terrain information")
print("CRS:", target_crs)
print("Pixel width:", pixel_size_x, "metres")
print("Pixel height:", pixel_size_y, "metres")

print("\nCorrected slope statistics")
print("Valid pixels:", valid_slope.size)
print("Minimum:", np.min(valid_slope))
print("Maximum:", np.max(valid_slope))
print("Mean:", np.mean(valid_slope))
print("Median:", np.median(valid_slope))

print("\nSlope categories")
print("Flat (0-2):", np.sum(valid_slope < 2))
print("Gentle (2-5):", np.sum(
    (valid_slope >= 2) & (valid_slope < 5)
))
print("Moderate (5-15):", np.sum(
    (valid_slope >= 5) & (valid_slope < 15)
))
print("Steep (15+):", np.sum(valid_slope >= 15))
