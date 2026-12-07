#!/usr/bin/env python3
"""Apply a written, versioned risk policy to made-up customer profiles (test data only).

Order: prohibited checks -> weighted factor score -> base tier -> mandatory floors ->
approved override -> change from the current tier. Every result is a decision record.
The weights and cut-offs belong to the company's policy; the example file is illustrative.
"""
import argparse
import json
import sys

ORDER = ["low", "medium", "high"]


def as_list(v):
    return v if isinstance(v, list) else [v]


def matches(rule, attrs):
    values = as_list(attrs.get(rule.get("field")))
    if "in" in rule:
        return any(isinstance(v, (str, int, float, bool)) and v in rule["in"] for v in values)
    if "equals" in rule:
        return any(v == rule["equals"] for v in values)
    if "at_least" in rule:
        return any(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= rule["at_least"] for v in values)
    return False


def check_policy(policy):
    errors = []
    if not isinstance(policy, dict):
        return ["policy must be a JSON object"]
    factors = policy.get("factors")
    if not isinstance(factors, dict) or not factors:
        errors.append("policy.factors must be a non-empty object")
    else:
        for name, f in factors.items():
            if not isinstance(f, dict) or not isinstance(f.get("weight"), (int, float)) or f["weight"] <= 0:
                errors.append(f"factor {name} needs a positive weight")
            elif not isinstance(f.get("scores"), dict) or not f["scores"]:
                errors.append(f"factor {name} needs scores")
    tiers = policy.get("tiers")
    if not isinstance(tiers, list) or [t.get("tier") for t in tiers if isinstance(t, dict)] != ORDER:
        errors.append("policy.tiers must list low, medium, high in order, each with max_score")
    elif any(not isinstance(t.get("max_score"), (int, float)) for t in tiers):
        errors.append("every tier needs a numeric max_score")
    if not isinstance(policy.get("unknown_score"), (int, float)):
        errors.append("policy.unknown_score is required (the score used when a value is unknown)")
    for f in policy.get("floors", []):
        if f.get("min_tier") not in ORDER:
            errors.append(f"floor {f.get('id')} has an unknown min_tier")
    return errors


def assess(policy, customer):
    attrs = customer.get("attributes") if isinstance(customer, dict) else None
    record = {"customer": customer.get("id", "?") if isinstance(customer, dict) else "?",
              "policy_version": policy.get("version", "UNVERSIONED"), "flags": []}
    if not isinstance(attrs, dict):
        record.update(outcome="human_review", reason="profile missing or malformed")
        return record

    hits = [p for p in policy.get("prohibited", []) if matches(p, attrs)]
    if hits:
        record.update(outcome="prohibited",
                      reason="; ".join(f"{p['id']}: {p['reason']}" for p in hits),
                      next_step="Do not onboard or continue. A named person confirms and decides any exit; "
                                "AI does not decline or exit on its own.")
        return record

    total_w, total, scores = 0.0, 0.0, {}
    for name, f in policy["factors"].items():
        values = as_list(attrs.get(name))
        known = [f["scores"][v] for v in values if isinstance(v, str) and v in f["scores"]]
        if not known or len(known) < len(values):
            record["flags"].append(f"UNKNOWN_{name.upper()}: scored {policy['unknown_score']} until confirmed")
            known.append(policy["unknown_score"])
        s = max(known)
        scores[name] = s
        total_w += f["weight"]
        total += f["weight"] * s
    score = round(total / total_w, 3)
    base = next(t["tier"] for t in policy["tiers"] if score <= t["max_score"] + 1e-9) \
        if score <= policy["tiers"][-1]["max_score"] + 1e-9 else "high"
    tier = base
    # A weighted average can hide one very high factor, so a single factor at or above the set
    # score raises the tier to at least the set minimum.
    esc = policy.get("factor_escalation")
    escalated = []
    if isinstance(esc, dict) and esc.get("min_tier") in ORDER:
        escalated = [n for n, v in scores.items() if v >= esc.get("score", 99)]
        if escalated and ORDER.index(esc["min_tier"]) > ORDER.index(tier):
            tier = esc["min_tier"]
    floors = [f for f in policy.get("floors", []) if matches(f, attrs)]
    for f in floors:
        if ORDER.index(f["min_tier"]) > ORDER.index(tier):
            tier = f["min_tier"]
    floor_tier = tier

    ov = customer.get("override")
    override_note = None
    if ov:
        if not (isinstance(ov, dict) and ov.get("approved_by") and ov.get("reason") and ov.get("tier") in ORDER):
            record["flags"].append("OVERRIDE_REJECTED: needs tier, reason and a named approver")
        elif ORDER.index(ov["tier"]) < ORDER.index(floor_tier):
            record["flags"].append(f"OVERRIDE_REJECTED: cannot go below mandatory floor ({floor_tier})")
        else:
            tier = ov["tier"]
            override_note = f"{ov['tier']} approved by {ov['approved_by']}: {ov['reason']}" + \
                (f" (expires {ov['expires']})" if ov.get("expires") else " (no expiry set)")
            if not ov.get("expires"):
                record["flags"].append("OVERRIDE_NO_EXPIRY: set a review date")

    current = customer.get("current_tier")
    if current not in ORDER:
        change = "new customer"
        applied = tier
    elif ORDER.index(tier) > ORDER.index(current):
        change = f"up from {current}: apply new controls now"
        applied = tier
    elif ORDER.index(tier) < ORDER.index(current):
        if policy.get("downgrade_requires_approval", True):
            change = f"down from {current}: keep {current} controls until a named person approves"
            applied = current
        else:
            change = f"down from {current}"
            applied = tier
    else:
        change = "no change"
        applied = tier

    record.update(outcome="tiered", factor_scores=scores, weighted_score=score, base_tier=base,
                  factors_at_escalation_score=escalated,
                  floors=[f"{f['id']}: {f['reason']} (min {f['min_tier']})" for f in floors],
                  override=override_note, assessed_tier=tier, controls_applied_tier=applied, change=change,
                  controls=policy.get("tier_controls", {}).get(applied),
                  trigger=customer.get("trigger", "onboarding"))
    if any(f.startswith("UNKNOWN") for f in record["flags"]):
        record["next_step"] = "Collect the unknown values; the cautious score stays until they are confirmed."
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("policy", help="risk policy JSON")
    p.add_argument("customers", help="JSON list of customer profiles (made-up)")
    p.add_argument("--json", action="store_true", help="print full decision records as JSON")
    a = p.parse_args()
    try:
        with open(a.policy, encoding="utf-8") as f:
            policy = json.load(f)
        with open(a.customers, encoding="utf-8") as f:
            customers = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not read input: {exc}")
        sys.exit(2)
    errors = check_policy(policy)
    if errors:
        print("POLICY INVALID\n" + "\n".join(f"- {e}" for e in errors))
        sys.exit(2)
    if not isinstance(customers, list):
        print("customers file must hold a list")
        sys.exit(2)

    records, mismatches = [], 0
    for c in customers:
        r = assess(policy, c)
        records.append(r)
        got = r.get("controls_applied_tier") or r["outcome"]
        exp = c.get("expected") if isinstance(c, dict) else None
        if exp and exp != got:
            mismatches += 1
            r["mismatch"] = f"expected {exp}, got {got}"
    if a.json:
        print(json.dumps(records, indent=2, ensure_ascii=False))
    else:
        print(f"Policy: {policy.get('version', 'UNVERSIONED')}")
        for r in records:
            if r["outcome"] != "tiered":
                line = f"{r['customer']:8} {r['outcome'].upper()}: {r.get('reason')}"
            else:
                line = (f"{r['customer']:8} score {r['weighted_score']:.2f} -> base {r['base_tier']}, "
                        f"assessed {r['assessed_tier']}, controls {r['controls_applied_tier']} ({r['change']})")
                if r["factors_at_escalation_score"]:
                    line += f"\n{'':9}high factor: " + ", ".join(r["factors_at_escalation_score"])
                if r["floors"]:
                    line += f"\n{'':9}floor: " + "; ".join(r["floors"])
                if r["override"]:
                    line += f"\n{'':9}override: {r['override']}"
            for fl in r["flags"]:
                line += f"\n{'':9}flag: {fl}"
            if r.get("mismatch"):
                line += f"\n{'':9}MISMATCH: {r['mismatch']}"
            print(line)
        print(f"Mismatches: {mismatches} of {len(records)}")
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
