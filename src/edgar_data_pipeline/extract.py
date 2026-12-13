from typing import Any

import pandas as pd

from edgar_data_pipeline.errors import TagNotFoundError, TaxonomyNotFoundError, UnitNotFoundError


def extract_facts(facts: dict[str, Any], taxonomy: str, xbrl_tag: str, unit: str)-> pd.DataFrame:
    taxonomy_data = facts["facts"].get(taxonomy)
    if taxonomy_data is None:
        raise TaxonomyNotFoundError(taxonomy)
    tag_data = taxonomy_data.get(xbrl_tag)
    if tag_data is None:
        raise TagNotFoundError(xbrl_tag, taxonomy)
    units = tag_data["units"]
    if unit not in units:
        raise UnitNotFoundError(unit, list(units.keys()))
    entries = units[unit]
    columns = ["period_end", "period_start","duration", "value", "form", "filed", "fy", "fp", "accn", "derived"]
    rows = []
    for e in entries:
        if not e.get("start") or not e.get("end"):
            continue
        rows.append({
            "period_end": pd.Timestamp(e["end"]),
            "period_start": pd.Timestamp(e["start"]),
            "duration": (pd.Timestamp(e["end"]) - pd.Timestamp(e["start"])).days, 
            "value": e["val"],
            "form": e.get("form"),
            "filed": pd.Timestamp(e["filed"]),
            "fy": e.get("fy"),
            "fp": e.get("fp"),
            "accn": e.get("accn"),
            "derived": False,
        })
    df = pd.DataFrame(rows, columns=columns)
    return df


def _dedupe_latest(df: pd.DataFrame) -> pd.DataFrame:
    return (df.sort_values("filed")
            .drop_duplicates(subset=["period_end"], keep="last")
            .sort_values("period_end")
            .reset_index(drop=True))


def quarterly_facts(facts: pd.DataFrame) -> pd.DataFrame:
    mask = (facts["duration"] >= 80) & (facts["duration"] <= 100)
    return _dedupe_latest(facts[mask])   
    

def annual_facts(facts: pd.DataFrame) -> pd.DataFrame:
    mask = (facts["duration"] >= 350) & (facts["duration"] <= 380)
    return _dedupe_latest(facts[mask])


def derive_q4_facts(quarterly: pd.DataFrame, annual: pd.DataFrame) -> pd.DataFrame:
    quarterly = quarterly.copy()
    derived_rows = []

    for _, ann in annual.iterrows():
        mask = (quarterly["period_start"] >= ann["period_start"]) & (quarterly["period_end"] <= ann["period_end"])
        quarters_for_fy = quarterly[mask]
        if len(quarters_for_fy) != 3:
            continue
        q4_value = ann["value"] - quarters_for_fy["value"].sum()
        q4_start = quarters_for_fy["period_end"].max() + pd.Timedelta(days=1)
        if q4_value <= 0:
            continue
        derived_rows.append({
            "period_end": ann["period_end"],
            "period_start": q4_start,
            "duration": (ann["period_end"] - q4_start).days,
            "value": q4_value,
            "form": ann["form"],
            "filed": ann["filed"],
            "fy": ann["fy"],
            "fp": "Q4",
            "accn": ann["accn"],
            "derived": True,
        })

    if not derived_rows:
        return quarterly
    
    result = pd.concat([quarterly, pd.DataFrame(derived_rows)], ignore_index=True)
    return result.sort_values("period_end").reset_index(drop=True)        
            

