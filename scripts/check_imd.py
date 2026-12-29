from pathlib import Path

import imdlib as imd

OUT = Path("data/raw/imd")
OUT.mkdir(parents=True, exist_ok=True)

data = imd.get_data("rain", 2015, 2015, fn_format="yearwise", file_dir=str(OUT))
ds = data.get_xarray()
ds = ds.where(ds["rain"] != -999.0)  # -999 marks no data

print(ds)
print("mean daily rain (mm):", float(ds["rain"].mean()))