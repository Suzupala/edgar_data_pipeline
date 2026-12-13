# edgar-data-pipeline

A personal project built to learn pandas and Python by accomplishing a real-world task.
The program pulls financial data out of SEC EDGAR and turns it into a clean CSV.

While the project is primarily for learning purposes, it's built with the intent to be useful.
The functions are modular, and hopefully versatile enough to be useful in future projects, 
or in other parts of this project when the project evolves.

## Roadmap

### Foundation
[x] Fetch and extract facts
[x] Filter for quarterly facts
[x] Filter for annual facts
[x] Derive Q4 facts from FY-(Q1+Q2+Q3)
[x] Refactor script to get arguments from config
[x] End-to-end run.py, fetches facts defined by config, writes a .csv
[x] Validate output before writing
[ ] Test against different duration-tagged facts and companies with different filing tendencies
[ ] Verify/enable support for ifrs-full taxonomy
### Build
[ ] Excel history tab generated from the CSV
[ ] Batch mode. Companies x tags matrix fetch with a long format output


## How to use

### Set up

Requires Python 3.11 or newer. From the project root:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```
The editable install puts src/ on the path, so run.py can import the package.
It also installs pytest, ruff and mypy.


### Configure the target company in config.yaml:

```yaml
user_agent: "FirstnameLastname youremail@email.com"
ticker: "AAPL"
cik: "CIK0000320193"
taxonomy: "us-gaap"
xbrl_tag: "RevenueFromContractWithCustomerExcludingAssessedTax"
unit: "USD"
history_quarters: 8
```

- `user_agent`: SEC requires the user-agent to contain a name and contact email in the format "Sample Name contact@samplemail.com"
- `ticker`: will determine the name of the .csv
- `cik`: can be found for example at https://www.sec.gov/search-filings/cik-lookup
- `taxonomy`: not all SEC filings use us-gaap, mark accordingly
- `xbrl_tag`: XBRL concept you want to fetch. The taxonomy defines many similar concepts, and companies pick different ones — check the filings for the right tag 
- `unit`: unit of measurement for the xbrl_tag, changes depending on what you want to fetch
- `history_quarters`: number of quarters you want to include. returns the N most recent quarters


### Run the program:

```
python run.py
```
Output is written to output/<ticker>.csv, and output folder is created if it doesn't exist.
If you rerun the program using the same ticker, the old .csv will be overwritten. Use different tickers for multiple files.A validation report prints before the CSV is written. Failures don't block the write, the file is still produced so the flagged rows can be inspected. 

## Data flow

1. **Load** — `config.yaml` is read for the target company, tag, and unit.
2. **Fetch** — the company's raw XBRL facts are pulled from SEC EDGAR and cached as JSON on disk.
3. **Extract** — the raw JSON is parsed into a single DataFrame of every duration-tagged fact, with a `duration` column.
4. **Slice** — the DataFrame is split into quarterly (~90-day) and annual (~365-day) facts, each deduped to the latest filing per period.
5. **Derive** — each fiscal year's missing Q4 is computed as `annual − (Q1 + Q2 + Q3)` and flagged `derived = True`.
6. **Validate** — the series is checked for duplicate periods, gaps, durations, and negative values.
7. **Write** — the series is trimmed to the most recent N quarters and written to `output/<ticker>.csv`.

## Output

`output/aapl.csv` — one row per fiscal quarter. `derived = True` marks quarters computed as `annual − (Q1 + Q2 + Q3)` rather than filed directly.

```csv
period_end,period_start,duration,value,form,filed,fy,fp,accn,derived
2025-03-29,2024-12-29,90,95359000000,10-Q,2026-05-01,2026,Q2,0000320193-26-000013,False
2025-06-28,2025-03-30,90,94036000000,10-Q,2026-07-31,2026,Q3,0000320193-26-000020,False
2025-09-27,2025-06-29,90,102466000000,10-K,2026-11-03,2026,Q4,0000320193-26-000026,True
2025-12-27,2025-09-28,90,143756000000,10-Q,2026-01-30,2026,Q1,0000320193-26-000006,False
```
