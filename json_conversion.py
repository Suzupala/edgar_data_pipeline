"""Convert SEC's company_tickers.json into a CIK-keyed companies.yaml."""
import json

import yaml


def main() -> None:
    with open("company_tickers.json") as f:
        raw = json.load(f)

    companies: dict[str, dict[str, str]] = {}
    for entry in raw.values():
        cik = f"CIK{entry['cik_str']:010d}"
        # First ticker seen for a CIK wins; later ones (ETNs, preferred series) are skipped.
        if cik not in companies:
            companies[cik] = {
                "ticker": entry["ticker"],
                "company": entry["title"],
            }

    with open("companies.yaml", "w") as f:
        yaml.safe_dump(companies, f, sort_keys=True, allow_unicode=True)

    print(f"Wrote {len(companies)} companies to companies.yaml")


if __name__ == "__main__":
    main()
