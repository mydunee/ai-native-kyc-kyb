#!/usr/bin/env python3
"""Simulate failed verification, document follow-up and recheck on made-up cases."""
import argparse
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vendor_decision import CODES, REQUIRED, STATUSES, decide  # noqa: E402


def plan(case):
    """Documents to request, and the checks they are meant to resolve."""
    documents, checks = set(), set()
    for r in case["results"]:
        if r.get("status") in {"fail", "no_record"}:
            checks.add(r["check_type"])
            for code in r.get("reason_codes", []):
                documents.update(CODES["eligible"][code]["request"])
    return documents, checks


def replace_results(case, new_results, must_rerun):
    new = {r.get("check_type"): r for r in new_results}
    kept = [r for r in case["results"] if r["check_type"] not in must_rerun]
    # A check that had to be rerun but returned nothing counts as an error.
    case["results"] = kept + [new.get(t, {"check_type": t, "status": "error"}) for t in sorted(must_rerun)]


def run(original):
    case = copy.deepcopy(original)
    case.setdefault("step_up_attempts", 0)
    log = []
    wanted, affected, received, pending = set(), set(), set(), set()

    def evaluate():
        nonlocal wanted, affected, received
        action, rule = decide(case)
        if action == "step_up":
            wanted, affected = plan(case)
            received = set()
            log.append(f"{rule}: request {', '.join(sorted(wanted))}")
            return "awaiting_documents"
        log.append(f"{rule}: {action}")
        return action

    state = evaluate()
    for event in case.get("events", []):
        kind = event.get("type")
        if kind == "documents_received" and state == "awaiting_documents":
            good = set(event.get("documents", [])) - set(event.get("failed_intake", []))
            received |= good & wanted
            if wanted - received:
                log.append(f"waiting for {', '.join(sorted(wanted - received))}")
                continue
            log.append("all items received: recheck triggered")
            case["step_up_attempts"] += 1
            pending = affected | {"watchlist"}
            replace_results(case, event.get("recheck", []), pending)
            state = evaluate()
        elif kind == "retry" and state == "hold_retry":
            present = {r["check_type"] for r in case["results"]}
            errored = {r["check_type"] for r in case["results"] if r.get("status") == "error" or r.get("status") not in STATUSES}
            errored |= REQUIRED[case["customer_type"]] - present
            replace_results(case, event.get("recheck", []), errored | pending)
            state = evaluate()
        elif kind == "expired" and state == "awaiting_documents":
            log.append("T1: request expired: human_review")
            state = "human_review"
        else:
            log.append(f"ignored event '{kind}' in state {state}")
    return state, log


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cases", help="JSON file holding a list of cases with events")
    args = p.parse_args()
    with open(args.cases, encoding="utf-8") as f:
        cases = json.load(f)

    mismatches = 0
    for case in cases:
        state, log = run(case)
        expected = case.get("expected")
        bad = bool(expected) and expected != state
        mismatches += bad
        print(f"{case['case_id']} {case.get('note', '')} -> {state}" + (f"  MISMATCH, expected {expected}" if bad else ""))
        for line in log:
            print(f"    {line}")
    print(f"Mismatches: {mismatches} of {len(cases)}")
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
