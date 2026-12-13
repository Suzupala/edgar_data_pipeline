import pandas as pd


def _check_for_duplicate_period_ends(df: pd.DataFrame) -> list[str]:
    dup_mask = df.duplicated(subset=["period_end"], keep=False)
    return [f"Duplicate period_end on rows {df.index[dup_mask].tolist()}"] if dup_mask.any() else []

def _check_min_quarters(df: pd.DataFrame, min_quarters: int) -> list[str]:
    return [f"Only {len(df)} quarters returned, when requesting {min_quarters} quarters."] if len(df) < min_quarters else []

def _check_duration(df: pd.DataFrame) -> list[str]:
    bad = (df["duration"] < 80) | (df["duration"] > 100)
    if not bad.any():
        return []
    rows = df.index[bad].tolist()
    return [f"Duration of rows {rows} outside of the expected 80-100 day range"]

def _check_positive_values(df: pd.DataFrame) -> list[str]:
    bad = (df["value"] < 0)
    if not bad.any():
        return []
    rows = df.index[bad].tolist()
    return [f"Values of rows {rows} are negative, expected positive values"]

def _check_sorted(df: pd.DataFrame) -> list[str]:
    if df["period_end"].is_monotonic_increasing:
        return []
    return ["Rows are not in chronological order"]

def _check_continuity(df: pd.DataFrame) -> list[str]:
    s = df.sort_values("period_end")
    prev_end = s["period_end"].shift(1)
    days_off = ((s["period_start"] - prev_end).dt.days - 1).astype("Int64")
    bad = days_off != 0
    bad.iloc[0] = False
    if not bad.any():
        return []
    rows = s.index[bad].tolist()
    values = days_off[bad].tolist()
    pairs = sorted(zip(rows, values))
    rows_sorted = [r for r, _ in pairs]
    values_sorted = [v for _, v in pairs]
    return [f"Fiscal periods don't chain on rows {rows_sorted}: off by {values_sorted} days"]

    

def validate(df: pd.DataFrame, min_quarters: int) -> bool:
    failures: list[str] = []
    failures.extend(_check_for_duplicate_period_ends(df))
    failures.extend(_check_min_quarters(df, min_quarters))
    failures.extend(_check_duration(df))
    failures.extend(_check_positive_values(df))
    failures.extend(_check_sorted(df))
    failures.extend(_check_continuity(df))
    if failures:
        print(f"VALIDATION FAILURES FOUND\n\n{failures}")
        return False
    print("No validation failures found")
    return True

