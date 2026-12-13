import yaml
import os
import sys

from edgar_data_pipeline.fetch import fetch_companyfacts
from edgar_data_pipeline.extract import (
        extract_facts,
        quarterly_facts,
        annual_facts,
        derive_q4_facts,
        )
from edgar_data_pipeline.validate import validate
from edgar_data_pipeline.errors import EdgarPipelineError

def load_config(path: str = "config.yaml") -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def main():
    c = load_config()
    try:
        facts = fetch_companyfacts(c["cik"], c["user_agent"])
        all_facts = extract_facts(facts, c["taxonomy"], c["xbrl_tag"], c["unit"])
        quarterly = quarterly_facts(all_facts)
        annual = annual_facts(all_facts)
        combined = derive_q4_facts(quarterly, annual)
    except EdgarPipelineError as e:
        print(f"Error: {e}")
        sys.exit(1)
    combined = combined.tail(c["history_quarters"])
    valid = validate(combined, c["history_quarters"])

    os.makedirs("output", exist_ok=True)
    ticker_lower = c["ticker"].lower()
    combined.to_csv(f"output/{ticker_lower}.csv", index=False)
    print(f"Wrote {len(combined)} quarters to output/{ticker_lower}.csv") 

if __name__ == "__main__":
    main()
