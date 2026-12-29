import gzip
import json
import re
from .client import APIError
from pathlib import Path


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def read_page(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def fetch_pair(client, state, commodity, raw_dir, page_size):
    folder = Path(raw_dir) / slug(state) / slug(commodity)
    folder.mkdir(parents=True, exist_ok=True)
    done = folder / "DONE"
    if done.exists():
        print("  already done")
        return

    pages = sorted(folder.glob("part_*.json.gz"))
    offset = 0
    if pages:
        last = pages[-1]
        offset = int(last.name.split("_")[1].split(".")[0]) + len(read_page(last))

    filters = {"State": state, "Commodity": commodity}
    while True:
        data = client.get_page(filters, offset=offset, limit=page_size)
        records, total = data["records"], int(data["total"])
        if not records:
            break

        path = folder / f"part_{offset:09d}.json.gz"
        tmp = folder / "page.tmp"
        with gzip.open(tmp, "wt", encoding="utf-8") as f:
            json.dump(records, f)
        tmp.replace(path)  # a half-written page never counts

        offset += len(records)
        print(f"  {offset}/{total}", flush=True)
        if offset >= total:
            break

    if total == 0 or offset < total:
        raise APIError(f"got {offset}/{total} rows, not marking done")
    done.write_text(str(offset))