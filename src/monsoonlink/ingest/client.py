import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()
BASE_URL = "https://api.data.gov.in/resource/"


class APIError(Exception):
    pass


class DataGovClient:
    def __init__(self, resource_id, timeout=180, retries=5):
        self.url = BASE_URL + resource_id
        self.key = os.environ["DATA_GOV_API_KEY"]
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "Mozilla/5.0"

    def get_page(self, filters, offset=0, limit=1000):
        params = {"api-key": self.key, "format": "json",
                  "offset": offset, "limit": limit}
        params.update({f"filters[{k}]": v for k, v in filters.items()})

        for attempt in range(1, self.retries + 1):
            try:
                r = self.session.get(self.url, params=params, timeout=self.timeout)
                r.raise_for_status()
                data = r.json()
                if "records" not in data or "total" not in data:
                    raise ValueError("unexpected response")
                if int(data["total"]) == 0:
                    raise ValueError("empty response")
                return data
            except (requests.RequestException, ValueError) as e:
                response = getattr(e, "response", None)
                status = response.status_code if response is not None else ""
                print(f"attempt {attempt} failed: {type(e).__name__} {status}")
                if attempt < self.retries:
                    time.sleep(min(60, 5 * 2 ** attempt))

        raise APIError(f"gave up at offset {offset} for {filters}")