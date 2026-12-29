import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from monsoonlink.ingest.client import DataGovClient  # noqa: E402

client = DataGovClient(os.environ["MANDI_RESOURCE_ID"])
base = {"State": "Karnataka", "Commodity": "Onion"}
dated = {**base, "Arrival_Date": "04/03/2020"}

for label, filters in [("with date", dated), ("no date", base)]:
    for limit in (1, 1000):
        data = client.get_page(filters, limit=limit)
        print(label, "| limit", limit, "| total", data["total"],
              "| records", len(data["records"]), "|", data.get("message"))