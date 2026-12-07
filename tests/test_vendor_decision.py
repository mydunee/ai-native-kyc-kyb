"""Decision rules: the sample cases, and malformed vendor data that must never crash or pass."""
import random

import pytest

from conftest import ROOT, load
from vendor_decision import decide

CASES = load(ROOT / "examples" / "mock-cases.json")


@pytest.mark.parametrize("case", CASES, ids=[c["case_id"] for c in CASES])
def test_sample_cases(case):
    assert decide(case)[0] == case["expected"]


def test_error_never_counts_as_pass():
    case = dict(CASES[0])
    case["results"] = [dict(r) for r in CASES[0]["results"]]
    case["results"][0]["status"] = "error"
    assert decide(case)[0] == "hold_retry"


def test_watchlist_review_always_goes_to_a_person():
    case = dict(CASES[0])
    case["results"] = [dict(r) for r in CASES[0]["results"]]
    for r in case["results"]:
        if r["check_type"] == "watchlist":
            r["status"] = "review"
    assert decide(case) == ("human_review", "R1")


@pytest.mark.parametrize("bad", [
    None, [], "case", {"results": "x"},
    {"customer_type": [], "risk_tier": "low", "results": []},
    {"customer_type": "individual", "risk_tier": {}, "results": []},
    {"customer_type": "individual", "risk_tier": "low", "results": [{"check_type": {"a": 1}, "status": "pass"}]},
    {"customer_type": "individual", "risk_tier": "low", "results": [{"check_type": "selfie", "status": ["pass"]}]},
    {"customer_type": "individual", "risk_tier": "low", "results": [{"check_type": "selfie", "status": "fail", "reason_codes": [{}]}]},
    {"customer_type": "individual", "risk_tier": "low", "results": [{"check_type": "selfie", "status": "fail", "reason_codes": "DOC_EXPIRED"}]},
])
def test_malformed_input_goes_to_review(bad):
    assert decide(bad) == ("human_review", "R2")


def test_random_malformed_input_never_crashes_or_proceeds():
    rng = random.Random(20261206)
    values = [None, 5, 1.5, True, "pass", "fail", "watchlist", "selfie", "low", "individual",
              [], {}, ["x"], {"a": 1}, ["ADDRESS_UNVERIFIED"], [3]]
    for _ in range(20000):
        results = [{k: rng.choice(values) for k in ("check_type", "status", "reason_codes") if rng.random() < 0.85}
                   for _ in range(rng.randint(0, 4))]
        case = {k: rng.choice(values) for k in ("customer_type", "risk_tier", "step_up_attempts") if rng.random() < 0.9}
        case["results"] = rng.choice([results, results, None, {}, "x"])
        action, _ = decide(case)
        assert action != "proceed" or case.get("customer_type") in ("individual", "business")
