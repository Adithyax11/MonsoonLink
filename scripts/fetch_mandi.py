import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from monsoonlink.ingest.client import APIError, DataGovClient  # noqa: E402
from monsoonlink.ingest.mandi import fetch_pair  # noqa: E402
import os  # noqa: E402

config = yaml.safe_load((ROOT / "config/settings.yaml").read_text())
mandi = config["mandi"]
client = DataGovClient(os.environ["MANDI_RESOURCE_ID"])
failed = []

for state in config["states"]:
    for commodity in config["commodities"]:
        print(f"{state} | {commodity}", flush=True)
        try:
            fetch_pair(client, state, commodity,
                       ROOT / mandi["raw_dir"], mandi["page_size"])
        except APIError as e:
            print(" ", e)
            failed.append((state, commodity))

print("failed:", failed or "none")