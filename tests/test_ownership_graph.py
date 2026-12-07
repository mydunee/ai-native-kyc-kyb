"""Ownership resolution: arithmetic, aggregation, thresholds and the cases that must go to a person."""
import copy

import pytest

from conftest import SKILL, load
from ownership_graph import resolve

EXAMPLE = load(SKILL / "assets" / "ownership.example.json")
POLICY = {"version": "test", "ownership_threshold": 0.25, "threshold_rule": "at_least", "aggregate_paths": True,
          "control_prong": "when_no_owner_meets_threshold", "control_roles": ["senior_managing_official"],
          "verify_roles": ["legal_representative"]}


def structure(ownership, people=("X", "Y", "Z"), companies=("B", "C"), control=None, policy=None, **extra):
    ents = [{"id": "APP", "type": "company"}] + [{"id": c, "type": "company"} for c in companies] \
        + [{"id": p, "type": "person"} for p in people]
    ents += extra.pop("more_entities", [])
    data = {"applicant": "APP", "policy": policy or dict(POLICY), "entities": ents,
            "ownership": [dict(owner=o, owned=d, share=s, evidence="test") for o, d, s in ownership],
            "control": control if control is not None else
            [{"person": "Z", "entity": "APP", "role": "senior_managing_official"}]}
    data.update(extra)
    return data


def interest(result, name):
    return next(p["interest"] for p in result["persons"] if p["name"] == name)


def test_review_example_indirect_interests():
    r = resolve(structure([("B", "APP", 0.6), ("C", "APP", 0.4), ("X", "B", 0.4), ("Y", "C", 0.7),
                           ("Z", "B", 0.6), ("Z", "C", 0.3)]))
    assert interest(r, "X") == pytest.approx(0.24)
    assert interest(r, "Y") == pytest.approx(0.28)
    assert "Y" in r["beneficial_owners_by_ownership"] and "X" not in r["beneficial_owners_by_ownership"]


def test_paths_are_added_together_when_policy_says_so():
    own = [("B", "APP", 0.6), ("C", "APP", 0.4), ("X", "B", 0.4), ("X", "C", 0.05), ("Y", "B", 0.6), ("Y", "C", 0.95)]
    r = resolve(structure(own))
    assert interest(r, "X") == pytest.approx(0.26)
    assert "X" in r["beneficial_owners_by_ownership"]
    p = dict(POLICY, aggregate_paths=False)
    r2 = resolve(structure(own, policy=p))
    assert "X" not in r2["beneficial_owners_by_ownership"]


@pytest.mark.parametrize("rule,expected", [("at_least", True), ("more_than", False)])
def test_exactly_at_threshold_depends_on_the_rule(rule, expected):
    r = resolve(structure([("X", "APP", 0.25), ("Y", "APP", 0.75)], companies=(), policy=dict(POLICY, threshold_rule=rule)))
    assert ("X" in r["beneficial_owners_by_ownership"]) is expected


def test_control_prong_when_nobody_meets_threshold():
    r = resolve(structure([("X", "APP", 0.2), ("Y", "APP", 0.2), ("B", "APP", 0.6), ("Z", "B", 0.1)]))
    assert r["control_prong_applies"]
    assert {"name": "Z", "role": "senior_managing_official"} in r["control_persons"]


def test_untraced_share_that_could_hide_an_owner_needs_review():
    r = resolve(structure([("X", "APP", 0.5), ("B", "APP", 0.5), ("Y", "B", 0.4)]))
    assert r["unresolved_share"] == pytest.approx(0.3)
    assert r["status"] == "needs_human_review"
    assert any(f["code"] == "UNRESOLVED_OWNERSHIP" for f in r["flags"])


def test_small_untraced_share_alone_does_not_block():
    r = resolve(structure([("X", "APP", 0.95), ("B", "APP", 0.05)]))
    assert r["status"] == "resolved"


def test_circular_ownership_is_flagged_not_looped():
    r = resolve(structure([("B", "APP", 0.5), ("C", "B", 1.0), ("B", "C", 0.5), ("X", "APP", 0.5)]))
    assert any(f["code"] == "CIRCULAR_OWNERSHIP" for f in r["flags"])
    assert r["status"] == "needs_human_review"


def test_shares_over_100_percent_flagged():
    r = resolve(structure([("X", "APP", 0.7), ("Y", "APP", 0.6)], companies=()))
    assert any(f["code"] == "SHARES_OVER_100" for f in r["flags"])


def test_conflicting_sources_use_higher_share_and_need_review():
    r = resolve(EXAMPLE)
    assert any(f["code"] == "CONFLICTING_EVIDENCE" for f in r["flags"])
    assert interest(r, "Person W") == pytest.approx(0.36)
    assert r["status"] == "needs_human_review"


def test_trust_is_not_looked_through_and_parties_are_listed():
    r = resolve(EXAMPLE)
    assert any(u["reason"] == "LEGAL_ARRANGEMENT" for u in r["unresolved"])
    names = {p["name"] for p in r["to_verify_and_screen"]["people"]}
    assert {"Person S", "Person R", "Person V"} <= names


def test_nominee_and_missing_evidence_flagged():
    data = structure([("X", "APP", 1.0)], companies=())
    data["ownership"][0]["nominee"] = True
    del data["ownership"][0]["evidence"]
    codes = {f["code"] for f in resolve(data)["flags"]}
    assert {"NOMINEE", "MISSING_EVIDENCE"} <= codes


@pytest.mark.parametrize("mutate", [
    lambda d: d.update(applicant="NOPE"),
    lambda d: d["ownership"].append({"owner": "GHOST", "owned": "APP", "share": 0.1}),
    lambda d: d["ownership"].append({"owner": "X", "owned": "APP", "share": 1.5}),
    lambda d: d["policy"].update(threshold_rule="about"),
    lambda d: d.update(entities="none"),
    lambda d: d.update(policy=None),
])
def test_bad_input_is_reported_not_crashed(mutate):
    data = copy.deepcopy(EXAMPLE)
    mutate(data)
    assert resolve(data)["status"] == "invalid_input"
