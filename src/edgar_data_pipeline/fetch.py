import json
import os
import urllib.request
from typing import Any

from edgar_data_pipeline.errors import CikNotFoundError

CACHE_DIR = "cache"


def cache_path(cik: str) -> str:
    os.makedirs(CACHE_DIR, exist_ok=True)
    return os.path.join(CACHE_DIR, f"{cik}.json")


def fetch_companyfacts(cik: str, user_agent: str, force: bool = False) -> dict[str, Any]: 
    path = cache_path(cik)
    if os.path.exists(path) and not force:
        with open(path) as f:
            cached: dict[str, Any] = json.load(f)
            return cached
    url = f"https://data.sec.gov/api/xbrl/companyfacts/{cik}.json"
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data: dict[str, Any] = json.load(resp)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise CikNotFoundError(cik) from e
        raise
    with open(path, "w") as f:
        json.dump(data, f)
    return data
