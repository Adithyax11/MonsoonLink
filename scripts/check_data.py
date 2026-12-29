import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()
KEY = os.environ["DATA_GOV_API_KEY"]
OUT = Path("data/raw/samples")
OUT.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}

for name in ["MANDI", "RAINFALL"]:
    url = f"https://api.data.gov.in/resource/{os.environ[name + '_RESOURCE_ID']}"
    params = {"api-key": KEY, "format": "json", "limit": 1}
    data = None
    for attempt in range(1, 4):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=180)
            r.raise_for_status()
            data = r.json()
            break
        except (requests.RequestException, ValueError) as e:
            # print only the type, since the message can contain your key
            print(f"{name} attempt {attempt} failed: {type(e).__name__}")
            time.sleep(10)
    if data is None:
        continue

    (OUT / f"{name.lower()}.json").write_text(json.dumps(data, indent=2))
    print(f"\n=== {name} ===")
    print("title:", data.get("title"))
    print("total rows:", data.get("total"))
    print("columns:", [f["id"] for f in data.get("field", [])])
    print(data.get("records", [])[:1])