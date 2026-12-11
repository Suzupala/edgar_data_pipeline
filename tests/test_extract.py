import pandas as pd
import pytest

from edgar_data_pipeline.extract import (
    annual_facts,
    derive_q4_facts,
    extract_facts,
    quarterly_facts,
)

TAXONOMY = "us-gaap"
XBRL_TAG = "RevenueFromContractWithCustomerExcludingAssessedTax"
UNIT = "USD"


@pytest.fixture(scope="module")
def facts():
    """Load cached companyfacts; skip the whole module if the cache is absent."""
    import json
    from pathlib import Path

    cache = Path("cache/CIK0000320193.json")
    if not cache.exists():
        pytest.skip("cache/CIK0000320193.json missing — run fetch once first")
    with cache.open() as f:
        return json.load(f)


@pytest.fixture(scope="module")
def all_facts(facts):
    return extract_facts(facts, TAXONOMY, XBRL_TAG, UNIT)


@pytest.fixture(scope="module")
def quarterly(all_facts):
    return quarterly_facts(all_facts)


@pytest.fixture(scope="module")
def annual(all_facts):
    return annual_facts(all_facts)


@pytest.fixture(scope="module")
def combined(quarterly, annual):
    return derive_q4_facts(quarterly, annual)


def test_extract_returns_rows(all_facts):
    assert len(all_facts) > 0
    assert set(all_facts.columns) >= {
        "period_end", "period_start", "duration", "value", "form", "filed"
    }


def test_extract_durations_are_positive(all_facts):
    assert (all_facts["duration"] > 0).all()


def test_quarterly_all_roughly_90_days(quarterly):
    assert len(quarterly) > 0
    assert quarterly["duration"].between(80, 100).all()


def test_annual_all_roughly_365_days(annual):
    assert len(annual) > 0
    assert annual["duration"].between(350, 380).all()


def test_no_duplicate_periods_in_quarterly(quarterly):
    assert not quarterly["period_end"].duplicated().any()


def test_no_duplicate_periods_in_annual(annual):
    assert not annual["period_end"].duplicated().any()


def test_combined_has_no_duplicate_periods(combined):
    assert not combined["period_end"].duplicated().any()


def test_derived_flag_present_and_typed(combined):
    assert "derived" in combined.columns
    assert combined["derived"].dtype == bool


def test_at_least_one_q4_derived(combined):
    assert combined["derived"].any()


def test_derived_q4_have_quarterly_duration(combined):
    """Catches the annual-span regression: derived Q4 must not be ~365 days."""
    q4 = combined[combined["derived"]]
    assert q4["duration"].between(60, 120).all(), (
        f"derived Q4 durations out of range: {q4['duration'].tolist()}"
    )


def test_derived_q4_are_positive(combined):
    q4 = combined[combined["derived"]]
    assert (q4["value"] > 0).all()


def test_periods_are_chronological(combined):
    assert combined["period_end"].is_monotonic_increasing


def test_continuum_no_large_gaps(combined):
    """Adjacent period_end values should be no more than ~100 days apart."""
    gaps = combined["period_end"].sort_values().diff().dt.days.dropna()
    assert (gaps <= 100).all(), f"gaps found: {gaps[gaps > 100].tolist()}"


def test_derived_q4_continues_from_prior_quarter(combined):
    """Each derived Q4's period_start should be the day after the prior quarter ends."""
    sorted_df = combined.sort_values("period_end").reset_index(drop=True)
    for i, row in sorted_df.iterrows():
        if not row["derived"]:
            continue
        prev_end = sorted_df.loc[i - 1, "period_end"]
        assert row["period_start"] == prev_end + pd.Timedelta(days=1), (
            f"Q4 at {row['period_end']} starts {row['period_start']}, "
            f"prior quarter ended {prev_end}"
        )
