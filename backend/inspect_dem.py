
import rasterio
import numpy as np

file_path = "data/raw/mumbai_dem.tif"

with rasterio.open(file_path) as dataset:
    elevation = dataset.read(1, masked=True)
    valid = elevation.compressed()

    # Elevation percentiles
    print("ELEVATION PERCENTILES")
    for p in [0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100]:
        print(f"{p}th percentile:", np.percentile(valid, p))

    # Elevation ranges
    print("\nELEVATION RANGES")
    bins = [-100, -10, 0, 5, 10, 20, 50, 100, 200, 400]

    for i in range(len(bins) - 1):
        count = np.sum(
            (valid >= bins[i]) & (valid < bins[i + 1])
        )
        print(f"{bins[i]}m to {bins[i + 1]}m:", count)

    # Sample locations of negative elevations
    print("\nSAMPLE NEGATIVE ELEVATION LOCATIONS")

    rows, cols = np.where(elevation.data < 0)

    for row, col in zip(rows[:15], cols[:15]):
        lon, lat = dataset.xy(row, col)
        print(
            f"Elevation: {elevation.data[row, col]}m | "
            f"Latitude: {lat:.6f} | Longitude: {lon:.6f}"
        )
