import calendar
from pathlib import Path

import imdlib as imd
import yaml

ROOT = Path(__file__).resolve().parents[1]
config = yaml.safe_load((ROOT / "config/settings.yaml").read_text())["imd"]
raw_dir = ROOT / config["raw_dir"]
raw_dir.mkdir(parents=True, exist_ok=True)


def is_complete(year):
    path = raw_dir / "rain" / f"{year}.grd"
    days = 366 if calendar.isleap(year) else 365
    # 135 x 129 grid points, 4 bytes each, one grid per day
    return path.exists() and path.stat().st_size == days * 135 * 129 * 4


failed = []
for year in range(config["start_year"], config["end_year"] + 1):
    if is_complete(year):
        continue
    try:
        imd.get_data("rain", year, year, fn_format="yearwise", file_dir=str(raw_dir))
    except Exception as e:
        print(year, "failed:", type(e).__name__)
    if not is_complete(year):
        failed.append(year)

print("failed years:", failed or "none")