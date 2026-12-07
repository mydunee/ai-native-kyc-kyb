#!/usr/bin/env python3
"""Estimate human review workload, compare operating scenarios, and bound error rates from QA samples.

Quick mode:     review_capacity.py --applications 2000 --manual-rate 0.05 --minutes 8 --alerts 150 --alert-minutes 12
Scenario mode:  review_capacity.py --scenarios FILE.json
QA bound:       review_capacity.py --zero-error-sample 300

Every rate in a scenario file must come from the company. The script supplies no defaults for
automation rates, and its results are projections until measured in production.
"""
import argparse
import json
import math
import sys

SCENARIO_KEYS = [
    "individual_manual_rate", "individual_minutes",
    "business_manual_rate", "business_minutes",
    "alert_suppression_rate", "alert_minutes",
    "escalation_rate", "escalation_minutes",
    "qa_sample_rate", "qa_minutes",
]
RATE_KEYS = {k for k in SCENARIO_KEYS if k.endswith("_rate")}


def people_for(hours_per_day, productive_hours, shifts_per_week):
    """Volumes arrive every calendar day; each person works shifts_per_week shifts."""
    return hours_per_day * 7 / (productive_hours * shifts_per_week)


def scenario_hours(volumes, s, governance_hours_per_week=0.0):
    ind = volumes["individual_applications"] * s["individual_manual_rate"]
    biz = volumes["business_applications"] * s["business_manual_rate"]
    alerts = volumes["alerts"] * (1 - s["alert_suppression_rate"])
    apps = volumes["individual_applications"] + volumes["business_applications"]
    rows = {
        "individual reviews": ind * s["individual_minutes"] / 60,
        "business (KYB) reviews": biz * s["business_minutes"] / 60,
        "alerts after suppression": alerts * s["alert_minutes"] / 60,
        "second-level approvals": (ind + biz) * s["escalation_rate"] * s["escalation_minutes"] / 60,
        "quality sampling": apps * s["qa_sample_rate"] * s["qa_minutes"] / 60,
        "AI and rule governance": governance_hours_per_week / 7,
    }
    return rows, sum(rows.values())


def check_scenarios(cfg):
    errors = []
    for key in ("productive_hours", "shifts_per_week", "available_people"):
        if not isinstance(cfg.get(key), (int, float)) or cfg[key] <= 0:
            errors.append(f"{key} must be a positive number")
    if isinstance(cfg.get("shifts_per_week"), (int, float)) and cfg["shifts_per_week"] > 7:
        errors.append("shifts_per_week cannot exceed 7")
    vols = cfg.get("volumes", {})
    for key in ("individual_applications", "business_applications", "alerts"):
        if not isinstance(vols.get(key), (int, float)) or vols[key] < 0:
            errors.append(f"volumes.{key} must be zero or more")
    scen = cfg.get("scenarios")
    if not isinstance(scen, dict) or not scen:
        errors.append("scenarios must be a non-empty object")
        return errors
    for name, s in scen.items():
        for key in SCENARIO_KEYS:
            v = s.get(key) if isinstance(s, dict) else None
            if not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0:
                errors.append(f"{name}.{key} is missing or negative (supply the company's own figure)")
            elif key in RATE_KEYS and v > 1:
                errors.append(f"{name}.{key} must be between 0 and 1")
        if isinstance(s, dict) and s.get("governance_hours_per_week", 0) < 0:
            errors.append(f"{name}.governance_hours_per_week cannot be negative")
    peak = cfg.get("peak_multiplier", 1)
    if not isinstance(peak, (int, float)) or peak < 1:
        errors.append("peak_multiplier must be 1 or more")
    return errors


def run_scenarios(cfg):
    ph, spw, avail = cfg["productive_hours"], cfg["shifts_per_week"], cfg["available_people"]
    coverage_days = cfg.get("coverage_days_per_week", 7)
    on_duty = cfg.get("minimum_on_duty", 1)
    peak = cfg.get("peak_multiplier", 1)
    available_hours = avail * ph * spw / 7
    min_for_coverage = math.ceil(coverage_days * on_duty / spw)
    results = []
    for name, s in cfg["scenarios"].items():
        rows, total = scenario_hours(cfg["volumes"], s, s.get("governance_hours_per_week", 0))
        need = max(people_for(total, ph, spw), min_for_coverage)
        need_peak = max(people_for(total * peak, ph, spw), min_for_coverage)
        results.append({"scenario": name, "description": s.get("description", ""), "rows": rows,
                        "hours_per_day": total, "people_needed": need, "people_needed_at_peak": need_peak,
                        "gap_people": need - avail})
    return {"label": cfg.get("label", "PROJECTION"), "available_people": avail,
            "available_review_hours_per_day": available_hours, "min_people_for_coverage": min_for_coverage,
            "coverage_days_per_week": coverage_days, "peak_multiplier": peak, "results": results}


def print_scenarios(out, cfg):
    print(f"{out['label']}")
    print("Projection from the company's assumptions, not a measurement. Replace with production data when live.")
    print(f"Team: {out['available_people']:g} people = {out['available_review_hours_per_day']:.1f} review hours per "
          f"calendar day. Coverage {out['coverage_days_per_week']} days a week needs at least "
          f"{out['min_people_for_coverage']} people.\n")
    names = [r["scenario"] for r in out["results"]]
    width = max(26, *(len(n) + 2 for n in names))
    print("Hours per day".ljust(28) + "".join(n.rjust(width) for n in names))
    for row in out["results"][0]["rows"]:
        print(row.ljust(28) + "".join(f"{r['rows'][row]:.1f}".rjust(width) for r in out["results"]))
    print("TOTAL".ljust(28) + "".join(f"{r['hours_per_day']:.1f}".rjust(width) for r in out["results"]))
    print("People needed".ljust(28) + "".join(f"{r['people_needed']:.1f}".rjust(width) for r in out["results"]))
    print(f"People at peak (x{out['peak_multiplier']:g})".ljust(28)
          + "".join(f"{r['people_needed_at_peak']:.1f}".rjust(width) for r in out["results"]))
    print("Gap vs team".ljust(28) + "".join(f"{r['gap_people']:+.1f}".rjust(width) for r in out["results"]))
    print("\nExcludes leave, training, management, regulatory work and investigations outside these queues.")
    for r in out["results"]:
        if r["gap_people"] > 0:
            print(f"{r['scenario']}: short by {r['gap_people']:.1f} people. Options: lower manual rates with measured "
                  f"evidence, change limits or launch scope, add staff or supervised outsourced review.")


def zero_error_bound(n):
    return 1 - 0.05 ** (1 / n)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenarios", help="JSON file comparing operating scenarios")
    p.add_argument("--json", action="store_true", help="with --scenarios, print results as JSON")
    p.add_argument("--applications", type=float, default=0, help="applications per calendar day")
    p.add_argument("--manual-rate", type=float, default=0, help="share sent to a person, 0 to 1")
    p.add_argument("--minutes", type=float, default=0, help="minutes per manual application review")
    p.add_argument("--alerts", type=float, default=0, help="other alerts per calendar day")
    p.add_argument("--alert-minutes", type=float, default=0, help="minutes per alert")
    p.add_argument("--productive-hours", type=float, default=6, help="review hours per person per shift")
    p.add_argument("--shifts-per-week", type=float, default=5, help="shifts each person works per week")
    p.add_argument("--zero-error-sample", type=int, help="size of a QA sample with no errors found")
    a = p.parse_args()

    if a.scenarios:
        try:
            with open(a.scenarios, encoding="utf-8") as f:
                cfg = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            p.error(f"could not read {a.scenarios}: {exc}")
        errors = check_scenarios(cfg) if isinstance(cfg, dict) else ["scenario file must be a JSON object"]
        if errors:
            print("INVALID SCENARIO FILE\n" + "\n".join(f"- {e}" for e in errors))
            sys.exit(2)
        out = run_scenarios(cfg)
        if a.json:
            print(json.dumps(out, indent=2))
        else:
            print_scenarios(out, cfg)
        return

    if not 0 <= a.manual_rate <= 1:
        p.error("--manual-rate must be between 0 and 1")
    values = (a.applications, a.minutes, a.alerts, a.alert_minutes)
    if min(values) < 0 or a.productive_hours <= 0 or not 0 < a.shifts_per_week <= 7:
        p.error("volumes and minutes cannot be negative; hours and shifts must be positive")

    onboarding = a.applications * a.manual_rate * a.minutes / 60
    alerts = a.alerts * a.alert_minutes / 60
    total = onboarding + alerts
    if not total and a.zero_error_sample is None:
        p.error("nothing to calculate: give volumes and minutes, --scenarios, or --zero-error-sample")
    if total:
        print(f"Onboarding review hours per day: {onboarding:.1f}")
        print(f"Alert review hours per day:      {alerts:.1f}")
        print(f"Total review hours per day:      {total:.1f}")
        print(f"People needed for 7-day coverage: {people_for(total, a.productive_hours, a.shifts_per_week):.1f}")
        print("Excludes leave, training, quality review, management and peak days.")

    if a.zero_error_sample is not None:
        if a.zero_error_sample <= 0:
            p.error("--zero-error-sample must be positive")
        print(f"Zero errors in {a.zero_error_sample}: 95% one-sided upper bound on error rate "
              f"is {zero_error_bound(a.zero_error_sample):.2%} (assumes a random, independent sample).")


if __name__ == "__main__":
    main()
