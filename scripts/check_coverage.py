import os
import time
from datetime import date, timedelta

import requests
from dotenv import load_dotenv

load_dotenv()
KEY = os.environ["DATA_GOV_API_KEY"]
HEADERS = {"User-Agent": "Mozilla/5.0"}
YEARS = range(2015, 2027)
PAIRS = [
    ("Maharashtra", "Onion"),
    ("Karnataka", "Onion"),
    ("Maharashtra", "Arhar (Tur/Red Gram)(Whole)"),
    ("Madhya Pradesh", "Soyabean"),
]

def count(dataset, **filters):
    url = f"https://api.data.gov.in/resource/{os.environ[dataset + '_RESOURCE_ID']}"
    params = {"api-key": KEY, "format": "json", "limit": 1}
    params.update({f"filters[{k}]": v for k, v in filters.items()})
    for _ in range(3):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=180)
            r.raise_for_status()
            return int(r.json()["total"])
        except (requests.RequestException, ValueError, KeyError):
            time.sleep(10)
    return None  # request failed, which is not the same as zero rows

def first_wednesday(year, month):
    d = date(year, month, 1)
    return d + timedelta(days=(2 - d.weekday()) % 7)

print("RAINFALL rows per year")
for state in sorted({s for s, _ in PAIRS}):
    for year in YEARS:
        print(state, year, count("RAINFALL", State=state, Year=year), flush=True)

print("\nMANDI rows on probe days")
for state, crop in PAIRS:
    for year in YEARS:
        counts = [
            count("MANDI", State=state, Commodity=crop,
                  Arrival_Date=first_wednesday(year, m).strftime("%d/%m/%Y"))
            for m in (3, 11)
        ]
        print(state, crop, year, counts, flush=True)