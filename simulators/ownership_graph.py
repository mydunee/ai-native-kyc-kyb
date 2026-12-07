#!/usr/bin/env python3
"""Resolve a made-up business ownership and control structure (test data only).

Traces every ownership path from the applicant to natural persons, adds up indirect
interests, applies the company's written threshold policy, and lists what a person
must resolve. It builds the analysis; the written policy decides who is verified.
"""
import argparse
import json
import sys

EPS = 1e-9
PERSON = "person"
ENTITY_TYPES = {"person", "company", "partnership", "trust", "foundation", "other_arrangement", "government"}
ARRANGEMENTS = {"trust", "foundation", "other_arrangement"}
RULES = {"at_least", "more_than"}


def validate(data):
    """Return a list of problems. Input is untrusted, so check before resolving."""
    if not isinstance(data, dict):
        return ["input must be a JSON object"]
    errors = []
    policy = data.get("policy")
    if not isinstance(policy, dict):
        errors.append("policy is missing")
    else:
        t = policy.get("ownership_threshold")
        if not isinstance(t, (int, float)) or isinstance(t, bool) or not 0 < t <= 1:
            errors.append("policy.ownership_threshold must be a number above 0 and at most 1")
        if policy.get("threshold_rule") not in RULES:
            errors.append("policy.threshold_rule must be 'at_least' or 'more_than'")
        if policy.get("control_prong") not in {"always", "when_no_owner_meets_threshold"}:
            errors.append("policy.control_prong must be 'always' or 'when_no_owner_meets_threshold'")
        for key in ("control_roles", "verify_roles"):
            if not isinstance(policy.get(key, []), list):
                errors.append(f"policy.{key} must be a list")
    entities = data.get("entities")
    if not isinstance(entities, list) or not entities:
        return errors + ["entities must be a non-empty list"]
    ids = set()
    for n in entities:
        if not isinstance(n, dict) or not isinstance(n.get("id"), str):
            errors.append("every entity needs a string id")
            continue
        if n["id"] in ids:
            errors.append(f"duplicate entity id {n['id']}")
        ids.add(n["id"])
        if n.get("type") not in ENTITY_TYPES:
            errors.append(f"{n['id']}: unknown type {n.get('type')!r}")
    if data.get("applicant") not in ids:
        errors.append("applicant must be one of the entity ids")
    for e in data.get("ownership", []) if isinstance(data.get("ownership", []), list) else [None]:
        if not isinstance(e, dict):
            errors.append("ownership entries must be objects")
            continue
        if e.get("owner") not in ids or e.get("owned") not in ids:
            errors.append(f"ownership edge refers to unknown id: {e.get('owner')} -> {e.get('owned')}")
        s = e.get("share")
        if not isinstance(s, (int, float)) or isinstance(s, bool) or not 0 < s <= 1:
            errors.append(f"ownership share must be above 0 and at most 1: {e.get('owner')} -> {e.get('owned')}")
    for c in data.get("control", []) if isinstance(data.get("control", []), list) else [None]:
        if not isinstance(c, dict) or c.get("person") not in ids or c.get("entity") not in ids:
            errors.append(f"control entry refers to unknown id: {c}")
        elif not isinstance(c.get("role"), str):
            errors.append(f"control entry needs a role: {c}")
    return errors


def meets(value, policy):
    t = policy["ownership_threshold"]
    return value >= t - EPS if policy["threshold_rule"] == "at_least" else value > t + EPS


def resolve(data):
    errors = validate(data)
    if errors:
        return {"status": "invalid_input", "errors": errors}

    policy = data["policy"]
    nodes = {n["id"]: n for n in data["entities"]}
    applicant = data["applicant"]
    flags = []

    def flag(code, where, detail):
        item = {"code": code, "where": where, "detail": detail}
        if item not in flags:
            flags.append(item)

    # Group edges. Two sources giving different shares for the same holding is a conflict;
    # use the higher share so the threshold test errs on the side of identifying the person.
    grouped = {}
    for e in data.get("ownership", []):
        grouped.setdefault((e["owner"], e["owned"]), []).append(e)
    owners_of = {}
    for (owner, owned), edges in grouped.items():
        shares = {round(e["share"], 6) for e in edges}
        edge = max(edges, key=lambda e: e["share"])
        if len(shares) > 1:
            flag("CONFLICTING_EVIDENCE", f"{owner} -> {owned}",
                 "sources disagree: " + ", ".join(f"{e['share']:.0%} ({e.get('evidence', 'no source')})" for e in edges)
                 + "; higher share used until resolved")
        if not all(e.get("evidence") for e in edges):
            flag("MISSING_EVIDENCE", f"{owner} -> {owned}", "no evidence source recorded for this holding")
        if any(e.get("nominee") for e in edges):
            flag("NOMINEE", f"{owner} -> {owned}", "recorded holder may act for someone else; identify who")
        owners_of.setdefault(owned, []).append(edge)

    for owned, edges in owners_of.items():
        total = sum(e["share"] for e in edges)
        if total > 1 + EPS:
            flag("SHARES_OVER_100", owned, f"recorded owners hold {total:.1%}; interests may be overstated")

    persons, unresolved = {}, []
    max_depth = policy.get("max_depth", 10)

    def label(node_id):
        return nodes[node_id].get("name", node_id)

    def walk(node_id, share, path):
        node = nodes[node_id]
        if node["type"] == PERSON:
            p = persons.setdefault(node_id, {"interest": 0.0, "paths": []})
            p["interest"] += share
            p["paths"].append({"path": [label(i) for i in path], "share": share})
            return
        if len(path) > max_depth:
            unresolved.append({"path": [label(i) for i in path], "share": share, "reason": "DEPTH_LIMIT"})
            return
        if node["type"] in ARRANGEMENTS:
            unresolved.append({"path": [label(i) for i in path], "share": share, "reason": "LEGAL_ARRANGEMENT"})
            flag("LEGAL_ARRANGEMENT", node_id,
                 "percentages do not pass through a trust or similar arrangement; the policy decides which "
                 "settlors, trustees, protectors, beneficiaries or controllers to identify")
            return
        if node.get("listed_exchange") and policy.get("listed_company_exemption"):
            flag("EXEMPTION_CLAIMED", node_id, f"listed on {node['listed_exchange']}; confirm the exemption applies")
            return
        if node.get("bearer_shares"):
            flag("BEARER_SHARES", node_id, "bearer shares can change hands without a record")
        if node["type"] == "government":
            flag("STATE_OWNED", node_id, "government or state body in the chain; the policy decides who to identify")
            return
        edges = owners_of.get(node_id, [])
        recorded = sum(e["share"] for e in edges)
        if recorded < 1 - EPS:
            reason = "NO_OWNERS_RECORDED" if not edges else "OWNERS_NOT_IDENTIFIED"
            unresolved.append({"path": [label(i) for i in path], "share": share * (1 - recorded), "reason": reason})
        for e in edges:
            if e["owner"] in path:
                unresolved.append({"path": [label(i) for i in path + [e["owner"]]],
                                   "share": share * e["share"], "reason": "CIRCULAR_OWNERSHIP"})
                flag("CIRCULAR_OWNERSHIP", f"{e['owner']} -> {node_id}", "ownership loops back on itself")
                continue
            walk(e["owner"], share * e["share"], path + [e["owner"]])

    walk(applicant, 1.0, [applicant])

    aggregate = policy.get("aggregate_paths", True)
    person_rows = []
    for pid, p in persons.items():
        value = p["interest"] if aggregate else max(x["share"] for x in p["paths"])
        person_rows.append({"id": pid, "name": label(pid), "interest": round(value, 6),
                            "meets_threshold": meets(value, policy), "paths": p["paths"]})
        if len(p["paths"]) > 1:
            flag("MULTIPLE_PATHS", pid, f"holds through {len(p['paths'])} paths; "
                 + ("added together" if aggregate else "not added together under this policy"))
    person_rows.sort(key=lambda r: -r["interest"])

    owners = [r for r in person_rows if r["meets_threshold"]]
    control_roles = set(policy.get("control_roles", []))
    controls = [c for c in data.get("control", []) if c["entity"] == applicant and c["role"] in control_roles]
    control_needed = policy["control_prong"] == "always" or not owners
    if control_needed and not controls:
        flag("NO_CONTROL_PERSON", applicant, "no person with a control role is recorded")
    for c in data.get("control", []):
        if c["entity"] != applicant and nodes[c["entity"]]["type"] not in ARRANGEMENTS and c["role"] in control_roles:
            flag("UPSTREAM_CONTROL", c["entity"], f"{label(c['person'])} is {c['role']} of a company in the chain")

    verify_roles = set(policy.get("verify_roles", []))
    people = {r["id"]: "beneficial owner by ownership" for r in owners}
    if control_needed:
        for c in controls:
            people.setdefault(c["person"], f"control ({c['role']})")
    for c in data.get("control", []):
        if c["entity"] == applicant and c["role"] in verify_roles:
            people.setdefault(c["person"], c["role"])
        if nodes[c["entity"]]["type"] in ARRANGEMENTS and c["role"] in verify_roles:
            people.setdefault(c["person"], f"{c['role']} of {label(c['entity'])}")

    traced = sum(r["interest"] for r in person_rows) if aggregate else None
    unresolved_share = sum(u["share"] for u in unresolved)
    blocking = {"CONFLICTING_EVIDENCE", "NOMINEE", "SHARES_OVER_100", "CIRCULAR_OWNERSHIP", "BEARER_SHARES",
                "NO_CONTROL_PERSON", "LEGAL_ARRANGEMENT", "MISSING_EVIDENCE", "EXEMPTION_CLAIMED", "STATE_OWNED"}
    # Unresolved ownership blocks only if it could hide a person who meets the threshold: either an
    # unknown holder of all the untraced share, or a known person who also holds the untraced share.
    largest_below = max([r["interest"] for r in person_rows if not r["meets_threshold"]], default=0.0)
    hidden_owner_possible = unresolved_share > EPS and meets(unresolved_share + largest_below, policy)
    needs_review = hidden_owner_possible or any(f["code"] in blocking for f in flags)
    if hidden_owner_possible:
        flag("UNRESOLVED_OWNERSHIP", applicant,
             f"{unresolved_share:.1%} of ownership not traced to a person; an unidentified owner could meet the threshold")

    return {
        "status": "needs_human_review" if needs_review else "resolved",
        "applicant": label(applicant),
        "policy": {k: policy[k] for k in ("ownership_threshold", "threshold_rule", "control_prong") if k in policy}
        | {"aggregate_paths": aggregate, "version": policy.get("version", "UNVERSIONED")},
        "traced_to_persons": round(traced, 6) if traced is not None else None,
        "unresolved_share": round(unresolved_share, 6),
        "persons": person_rows,
        "beneficial_owners_by_ownership": [r["name"] for r in owners],
        "control_prong_applies": control_needed,
        "control_persons": [{"name": label(c["person"]), "role": c["role"]} for c in controls],
        "to_verify_and_screen": {
            "people": [{"name": label(pid), "why": why} for pid, why in people.items()],
            "entities": [label(i) for i, n in nodes.items() if n["type"] != PERSON],
        },
        "unresolved": unresolved,
        "flags": flags,
    }


def pct(x):
    return f"{x * 100:.1f}%"


def report(r):
    if r["status"] == "invalid_input":
        return "INVALID INPUT\n" + "\n".join(f"- {e}" for e in r["errors"])
    p = r["policy"]
    rule = "or more" if p["threshold_rule"] == "at_least" else "exclusive (more than)"
    out = [f"Applicant: {r['applicant']}",
           f"Policy {p['version']}: threshold {pct(p['ownership_threshold'])} {rule}; "
           f"paths {'added together' if p['aggregate_paths'] else 'not added'}; control prong {p['control_prong']}",
           f"Status: {r['status'].upper()}", "", "People reached through ownership:"]
    for row in r["persons"]:
        mark = "MEETS THRESHOLD" if row["meets_threshold"] else "below threshold"
        out.append(f"  {row['name']}: {pct(row['interest'])} ({mark})")
        for path in row["paths"]:
            out.append(f"    via {' <- '.join(path['path'])} = {pct(path['share'])}")
    if r["traced_to_persons"] is not None:
        out.append(f"Traced to people: {pct(r['traced_to_persons'])}. Not traced: {pct(r['unresolved_share'])}.")
    for u in r["unresolved"]:
        out.append(f"  not traced: {' <- '.join(u['path'])} = {pct(u['share'])} [{u['reason']}]")
    out += ["", "Beneficial owners by ownership: " + (", ".join(r["beneficial_owners_by_ownership"]) or "none"),
            f"Control prong applies: {'yes' if r['control_prong_applies'] else 'no'}"]
    for c in r["control_persons"]:
        out.append(f"  control: {c['name']} ({c['role']})")
    out.append("")
    out.append("Verify and screen (people): " + "; ".join(f"{x['name']} [{x['why']}]" for x in r["to_verify_and_screen"]["people"]))
    out.append("Screen (entities): " + ", ".join(r["to_verify_and_screen"]["entities"]))
    if r["flags"]:
        out.append("")
        out.append("Flags for a person to resolve:")
        for f in r["flags"]:
            out.append(f"  {f['code']} at {f['where']}: {f['detail']}")
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("structure", help="JSON file with applicant, policy, entities, ownership and control")
    p.add_argument("--json", action="store_true", help="print the full result as JSON")
    p.add_argument("--expect", choices=["resolved", "needs_human_review", "invalid_input"],
                   help="exit with an error if the status differs (for tests)")
    a = p.parse_args()
    try:
        with open(a.structure, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not read {a.structure}: {exc}")
        sys.exit(2)
    result = resolve(data)
    print(json.dumps(result, indent=2, ensure_ascii=False) if a.json else report(result))
    if a.expect and result["status"] != a.expect:
        print(f"MISMATCH: expected {a.expect}")
        sys.exit(1)


if __name__ == "__main__":
    main()
