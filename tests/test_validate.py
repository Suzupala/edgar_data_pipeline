import pandas as pd

from edgar_data_pipeline.validate import (
    _check_continuity,
    _check_duration,
    _check_for_duplicate_period_ends,
    _check_positive_values,
    _check_sorted,
    validate,
)

#Full validate runs

def test_validate_clean_frame_passes():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-03-31", "2025-06-30", "2025-09-30"]),
        "period_start": pd.to_datetime(["2025-01-01", "2025-04-01", "2025-07-01"]),
        "duration": [90, 90, 91],
        "value": [100, 100, 100],
    })
    assert validate(df, min_quarters=3) is True


def test_validate_fails_on_duplicate():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-03-31", "2025-03-31"]),
        "period_start": pd.to_datetime(["2025-01-01", "2025-01-01"]),
        "duration": [90, 90],
        "value": [100, 100],
    })
    assert validate(df, min_quarters=2) is False


#Individual checks

def test_check_for_duplicate_period_ends_valid():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2024-12-31", "2025-03-31"]),
    })
    failures = _check_for_duplicate_period_ends(df)
    assert len(failures) == 0


def test_check_for_duplicate_period_ends_invalid():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-03-31", "2025-03-31"]),
    })
    failures = _check_for_duplicate_period_ends(df)
    assert len(failures) == 1
    assert "Duplicate period_end" in failures[0]


def test_check_duration_valid():
    df = pd.DataFrame({
        "duration": [80, 90],
    })
    failures = _check_duration(df)
    assert len(failures) == 0


def test_check_duration_invalid():
    df = pd.DataFrame({
        "duration": [79, 80, 90, 101],
    })
    failures = _check_duration(df)
    assert len(failures) == 1
    assert "0, 3" in failures[0]


def test_check_positive_values_valid():
    df = pd.DataFrame({
        "value": [100, 100],
    })
    failures = _check_positive_values(df)
    assert len(failures) == 0


def test_check_positive_values_invalid():
    df = pd.DataFrame({
        "value": [100, -100],
    })
    failures = _check_positive_values(df)
    assert len(failures) == 1
    assert "Values of rows [1]" in failures[0]


def test_check_sorted_valid():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-03-30", "2025-03-31"]),
    })
    failures = _check_sorted(df)
    assert len(failures) == 0


def test_check_sorted_invalid():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-04-01", "2025-03-31"]),
    })
    failures = _check_sorted(df)
    assert len(failures) == 1
    assert "chronological" in failures[0]


def test_check_continuity_valid():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-03-31", "2025-06-30", "2025-09-30"]),
        "period_start": pd.to_datetime(["2025-01-01", "2025-04-01", "2025-07-01"]),
    })
    failures = _check_continuity(df)
    assert len(failures) == 0


def test_check_continuity_invalid():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-03-30", "2025-06-30", "2025-09-29"]),
        "period_start": pd.to_datetime(["2025-01-01", "2025-04-01", "2025-07-01"]),
    })
    failures = _check_continuity(df)
    assert len(failures) == 1
    assert "off by [1] days" in failures[0]


def test_check_continuity_unsorted_reports_original_rows():
    df = pd.DataFrame({
        "period_end": pd.to_datetime(["2025-09-29", "2025-03-30", "2025-06-30"]),
        "period_start": pd.to_datetime(["2025-07-10", "2025-01-01", "2025-04-01"]),
    })
    failures = _check_continuity(df)
    assert len(failures) == 1
    assert "rows [0, 2]" in failures[0]
