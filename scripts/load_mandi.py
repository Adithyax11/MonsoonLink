import gzip
import json
import os
from datetime import datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

FIELDS = ["State", "District", "Market", "Commodity", "Commodity_Code",
          "Variety", "Grade", "Min_Price", "Max_Price", "Modal_Price"]
COLUMNS = "arrival_date, " + ", ".join(f.lower() for f in FIELDS)


def rows(folder):
    seen = set()
    for page in sorted(folder.glob("part_*.json.gz")):
        with gzip.open(page, "rt", encoding="utf-8") as f:
            for rec in json.load(f):
                day = datetime.strptime(rec["Arrival_Date"], "%d/%m/%Y").date()
                if not 2015 <= day.year <= 2025:
                    continue
                row = (day, *(None if rec.get(k) is None else str(rec[k])
                              for k in FIELDS))
                if row not in seen:
                    seen.add(row)
                    yield row


with psycopg.connect(os.environ["DATABASE_URL"]) as conn, conn.cursor() as cur:
    cur.execute((ROOT / "sql/schema.sql").read_text())
    cur.execute("TRUNCATE raw.mandi_prices")

    for folder in sorted((ROOT / "data/raw/mandi").glob("*/*")):
        if not (folder / "DONE").exists():
            print("SKIPPED (incomplete):", folder.parent.name, folder.name)
            continue
        count = 0
        with cur.copy(f"COPY raw.mandi_prices ({COLUMNS}) FROM STDIN") as copy:
            for row in rows(folder):
                copy.write_row(row)
                count += 1
        print(folder.parent.name, folder.name, count, flush=True)

    cur.execute("SELECT count(*), min(arrival_date), max(arrival_date) "
                "FROM raw.mandi_prices")
    print("total:", cur.fetchone())