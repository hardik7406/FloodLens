
import os

import whitebox.whitebox_tools as whitebox_module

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
    "mumbai_dem_breached_constrained.tif"
)

print("Starting constrained DEM breaching...")

result = wbt.breach_depressions(
    dem=dem_path,
    output=output_path,
    max_depth=5.0,
    max_length=20,
    fill_pits=True
)

print("\nConstrained breaching completed.")
print("Output:", output_path)
print("Tool result:", result)
