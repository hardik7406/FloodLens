
import os

import whitebox.whitebox_tools as whitebox_module

# Prevent automatic WhiteboxTools download
whitebox_module.download_wbt = lambda: None

wbt = whitebox_module.WhiteboxTools()

wbt.set_whitebox_dir(
    r"D:\Floodlens\venv\Lib\site-packages\whitebox\WBT"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

dem_path = os.path.join(DATA_DIR, "mumbai_dem_utm.tif")

output_path = os.path.join(
    DATA_DIR,
    "mumbai_dem_breached.tif"
)

print("Starting DEM depression breaching...")

result = wbt.breach_depressions(
    dem=dem_path,
    output=output_path,
    max_depth=None,
    max_length=None,
    fill_pits=True
)

print("\nBreaching process completed.")
print("Output:", output_path)
print("Tool result:", result)
