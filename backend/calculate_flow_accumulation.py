
import os
import whitebox.whitebox_tools as whitebox_module

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

flow_path = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "mumbai_flow_direction.tif"
)

output_dir = os.path.join(
    BASE_DIR, "data", "processed"
)

output_path = os.path.join(
    output_dir, "mumbai_flow_accumulation.tif"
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

print("Calculating flow accumulation...")

wbt.d8_flow_accumulation(
    flow_path,
    output_path,
    out_type="cells",
    log=False,
    clip=False,
    pntr=True
)

print("\nFlow accumulation calculation complete!")
print("Output:", output_path)
