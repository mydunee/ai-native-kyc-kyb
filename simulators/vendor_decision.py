#!/usr/bin/env python3
"""Apply the default decision rules to normalized verification results (test data only)."""
import argparse
import json
import sys
from pathlib import Path

REQUIRED = {
    "individual": {"individual_database", "document", "selfie", "watchlist"},
    "business": {"business_registry", "owner_identity", "watchlist"},
}
STATUSES = {"pass", "fail", "review", "no_record", "error"}
TIERS = {"low", "medium", "high"}
CODES = json.loads(
    (Path(__file__).resolve().parent.parent / "plugin" / "skills" / "kyc-kyb-program-design" / "references" / "reason-codes.json").read_text(encoding="utf-8")
)


def codes_of(result):
    return result.get("reason_codes") or []


def well_formed(case):
    """Vendor data is untrusted: check every field's type before any rule reads it."""
    if not isinstance(case, dict):
        return False
    results = case.get("results")
    if not isinstance(results, list):
        return False
    for field in ("customer_type", "risk_tier"):
        if not isinstance(case.get(field), str):
            return False
    for r in results:
        if not isinstance(r, dict) or not isinstance(r.get("check_type"), str):
            return False
        if "status" in r and not isinstance(r["status"], str):
            return False
        codes = r.get("reason_codes")
        if codes is not None and (not isinstance(codes, list) or not all(isinstance(c, str) for c in codes)):
            return False
    return True


def decide(case):
    if not well_formed(case):
        return "human_review", "R2"
    results = case["results"]
    required = REQUIRED.get(case.get("customer_type"))
    attempts = case.get("step_up_attempts", 0)
    if any(r.get("check_type") == "watchlist" and r.get("status") in {"fail", "review"} for r in results):
        return "human_review", "R1"
    types = [r.get("check_type") for r in results]
    if (required is None or any(not isinstance(r.get("reason_codes", []), (list, type(None))) for r in results)
            or case.get("risk_tier") not in TIERS or type(attempts) is not int or attempts < 0
            or len(types) != len(set(types)) or set(types) - required):
        return "human_review", "R2"
    if any(c in CODES["restricted"] for r in results for c in codes_of(r)):
        return "human_review", "R3"
    statuses = [r.get("status") if r.get("status") in STATUSES else "error" for r in results]
    if required - set(types) or "error" in statuses:
        return "hold_retry", "R4"
    if "review" in statuses:
        return "human_review", "R5"
    for r in results:
        codes = codes_of(r)
        failed = r["status"] in {"fail", "no_record"}
        unmapped = any(
            c not in CODES["eligible"] or r["check_type"] not in CODES["eligible"][c]["checks"] for c in codes
        )
        if unmapped or (failed and not codes):
            return "human_review", "R6"
    if "fail" in statuses or "no_record" in statuses:
        if attempts >= CODES["max_attempts"]:
            return "human_review", "R7"
        return "step_up", "R8"
    if case["risk_tier"] == "high":
        return "human_review", "R9"
    return "proceed", "R10"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cases", help="JSON file holding a list of cases")
    args = p.parse_args()
    with open(args.cases, encoding="utf-8") as f:
        cases = json.load(f)

    mismatches = 0
    counts = {}
    for case in cases:
        action, rule = decide(case)
        counts[action] = counts.get(action, 0) + 1
        expected = case.get("expected")
        note = ""
        if expected and expected != action:
            mismatches += 1
            note = f"  MISMATCH, expected {expected}"
        print(f"{case.get('case_id', '?'):6} {rule:4} {action}{note}")
    print("Totals:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"Mismatches: {mismatches} of {len(cases)}")
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
