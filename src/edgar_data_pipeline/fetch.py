import json
import os
import urllib.request


CACHE_DIR = "cache"


def cache_path(cik: str) -> str:
    os.makedirs(CACHE_DIR, exist_ok=True)
    return os.path.join(CACHE_DIR, f"{cik}.json")


def fetch_companyfacts(cik: str, user_agent: str, force: bool = False) -> dict: 
    path = cache_path(cik)
    if os.path.exists(path) and not force:
        with open(path) as f:
            return json.load(f)
    url = f"https://data.sec.gov/api/xbrl/companyfacts/{cik}.json"
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data=json.load(resp)
    with open(path, "w") as f:
        json.dump(data, f)
    return data
