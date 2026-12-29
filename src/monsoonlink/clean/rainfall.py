import os
from pathlib import Path

import geopandas as gpd
import imdlib as imd
import pandas as pd
import psycopg
import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[3]
load_dotenv(ROOT / ".env")
config = yaml.safe_load((ROOT / "config/settings.yaml").read_text())
RAW = str(ROOT / config["imd"]["raw_dir"])


def monthly_grid(year):
    ds = imd.open_data("rain", year, year, "yearwise", RAW).get_xarray()
    rain = ds["rain"].where(ds["rain"] != -999.0)
    monthly = rain.resample(time="MS").sum(min_count=1)
    return monthly.to_dataframe().reset_index().dropna(subset=["rain"])


def cells_by_state(grid):
    states = gpd.read_file(ROOT / "data/raw/boundaries/Admin2.shp")
    if states.crs is None:
        states = states.set_crs(4326)
    states = states.to_crs(4326)
    states = states[states["ST_NM"].isin(config["states"])]
    missing = set(config["states"]) - set(states["ST_NM"])
    assert not missing, f"states not found in shapefile: {missing}"

    cells = grid[["lat", "lon"]].drop_duplicates()
    points = gpd.GeoDataFrame(
        cells, geometry=gpd.points_from_xy(cells.lon, cells.lat), crs=4326)
    joined = gpd.sjoin(points, states[["ST_NM", "geometry"]], predicate="within")
    return joined[["lat", "lon", "ST_NM"]].rename(columns={"ST_NM": "state"})


def main():
    cells, parts = None, []
    for year in range(config["imd"]["start_year"], config["imd"]["end_year"] + 1):
        grid = monthly_grid(year)
        if cells is None:
            cells = cells_by_state(grid)
        merged = grid.merge(cells, on=["lat", "lon"])
        parts.append(merged.groupby(["state", "time"], as_index=False)["rain"].mean())
        print(year, flush=True)

    df = pd.concat(parts).sort_values(["state", "time"])
    df["month_no"] = df["time"].dt.month
    base = df[df["time"].dt.year.between(1991, 2020)]
    normal = base.groupby(["state", "month_no"])["rain"].mean().rename("normal")
    df = df.join(normal, on=["state", "month_no"])

    df["departure_pct"] = (df["rain"] / df["normal"] - 1) * 100
    rolled = df.groupby("state")[["rain", "normal"]].rolling(3).sum()
    rolled = rolled.reset_index(level=0, drop=True)
    df["departure_3m_pct"] = (rolled["rain"] / rolled["normal"] - 1) * 100
    df = df[df["time"].dt.year >= 2014]  # extra year for lags

    with psycopg.connect(os.environ["DATABASE_URL"]) as conn, conn.cursor() as cur:
        cur.execute("CREATE SCHEMA IF NOT EXISTS clean")
        cur.execute("DROP TABLE IF EXISTS clean.state_rainfall")
        cur.execute("""CREATE TABLE clean.state_rainfall (
            state text, month date, rain_mm float, normal_mm float,
            departure_pct float, departure_3m_pct float)""")
        with cur.copy("COPY clean.state_rainfall FROM STDIN") as copy:
            for r in df.itertuples():
                copy.write_row((r.state, r.time.date(), r.rain, r.normal,
                                r.departure_pct, r.departure_3m_pct))
    print("rows:", len(df))


if __name__ == "__main__":
    main()