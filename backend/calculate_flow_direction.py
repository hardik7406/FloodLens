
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
    output_dir, "mumbai_flow_direction.tif"
)

# Use the existing WhiteboxTools installation.
# Prevent the package from attempting another download.
whitebox_module.download_wbt = lambda: None

wbt = whitebox_module.WhiteboxTools()

wbt_dir = (
    r"D:\Floodlens\venv\Lib\site-packages"
    r"\whitebox\WBT"
)

wbt.set_whitebox_dir(wbt_dir)
wbt.set_working_dir(output_dir)

# Verify executable exists
exe_path = os.path.join(wbt_dir, "whitebox_tools.exe")

if not os.path.exists(exe_path):
    raise FileNotFoundError(
        f"WhiteboxTools executable not found: {exe_path}"
    )

print("WhiteboxTools executable found!")
print("Calculating flow direction...")

wbt.d8_pointer(
    dem_path,
    output_path,
    esri_pntr=False
)

print("\nFlow direction calculation complete!")
print("Output:", output_path)
