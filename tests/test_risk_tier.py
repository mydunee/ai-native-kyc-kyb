import copy

import pytest

from conftest import SKILL, load
from risk_tier import assess, check_policy

POLICY = load(SKILL / "assets" / "risk-policy.example.json")
CUSTOMERS = load(SKILL / "assets" / "customers.example.json")


def test_example_policy_is_valid():
    assert check_policy(POLICY) == []


@pytest.mark.parametrize("c", CUSTOMERS, ids=[c["id"] for c in CUSTOMERS])
def test_example_customers(c):
    r = assess(POLICY, c)
    assert (r.get("controls_applied_tier") or r["outcome"]) == c["expected"]


def test_prohibited_is_not_a_tier_and_not_an_automatic_decline():
    r = assess(POLICY, {"id": "x", "attributes": {"industry": "prohibited"}})
    assert r["outcome"] == "prohibited" and "named person" in r["next_step"]


def test_unknown_value_is_scored_cautiously_and_flagged():
    base = copy.deepcopy(CUSTOMERS[0])
    del base["attributes"]["country_risk"]
    r = assess(POLICY, base)
    assert any(f.startswith("UNKNOWN_COUNTRY_RISK") for f in r["flags"])
    assert r["assessed_tier"] in ("medium", "high")


def test_override_needs_named_approver():
    c = copy.deepcopy(CUSTOMERS[0])
    c["override"] = {"tier": "high", "reason": "gut feel"}
    r = assess(POLICY, c)
    assert r["assessed_tier"] == "low" and any(f.startswith("OVERRIDE_REJECTED") for f in r["flags"])


def test_upgrade_applies_now_downgrade_waits():
    up = next(c for c in CUSTOMERS if c["id"] == "BUS-04")
    down = next(c for c in CUSTOMERS if c["id"] == "BUS-03")
    assert "apply new controls now" in assess(POLICY, up)["change"]
    r = assess(POLICY, down)
    assert r["assessed_tier"] == "medium" and r["controls_applied_tier"] == "high"


def test_malformed_profile_goes_to_review():
    assert assess(POLICY, {"id": "x", "attributes": "nope"})["outcome"] == "human_review"
