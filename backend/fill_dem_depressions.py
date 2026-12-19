
import os
import whitebox.whitebox_tools as whitebox_module

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

dem_path = os.path.join(
    BASE_DIR, "data", "processed", "mumbai_dem_utm.tif"
)

output_dir = os.path.join(
    BASE_DIR, "data", "processed"
)

output_path = os.path.join(
    output_dir, "mumbai_dem_filled.tif"
)

# Prevent automatic re-download
whitebox_module.download_wbt = lambda: None

wbt = whitebox_module.WhiteboxTools()

wbt_dir = (
    r"D:\Floodlens\venv\Lib\site-packages"
    r"\whitebox\WBT"
)

wbt.set_whitebox_dir(wbt_dir)
wbt.set_working_dir(output_dir)

print("Filling DEM depressions...")

wbt.fill_depressions(
    dem_path,
    output_path,
    fix_flats=True
)

print("\nDEM depression filling complete!")
print("Output:", output_path)
