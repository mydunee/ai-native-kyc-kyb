import copy

import pytest

from conftest import SKILL, load
from review_capacity import check_scenarios, people_for, run_scenarios, zero_error_bound

CFG = load(SKILL / "assets" / "capacity-scenarios.example.json")


def test_quick_mode_arithmetic_matches_the_known_example():
    hours = 2000 * 0.05 * 8 / 60 + 150 * 12 / 60
    assert hours == pytest.approx(43.33, abs=0.01)
    assert people_for(hours, 6, 5) == pytest.approx(10.11, abs=0.01)


def test_scenarios_rank_as_expected_and_show_the_gap():
    out = run_scenarios(CFG)
    hours = {r["scenario"]: r["hours_per_day"] for r in out["results"]}
    assert hours["traditional"] > hours["ai_assisted"] > hours["ai_native"]
    assert all(r["people_needed_at_peak"] >= r["people_needed"] for r in out["results"])
    assert out["min_people_for_coverage"] == 2


def test_missing_rate_is_refused_not_defaulted():
    cfg = copy.deepcopy(CFG)
    del cfg["scenarios"]["ai_native"]["business_manual_rate"]
    assert any("business_manual_rate" in e for e in check_scenarios(cfg))


def test_rate_above_one_is_refused():
    cfg = copy.deepcopy(CFG)
    cfg["scenarios"]["ai_native"]["alert_suppression_rate"] = 1.2
    assert check_scenarios(cfg)


def test_zero_error_bound():
    assert zero_error_bound(300) == pytest.approx(0.00994, abs=1e-4)
