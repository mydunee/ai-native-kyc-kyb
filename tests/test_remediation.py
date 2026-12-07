import pytest

from conftest import ROOT, load
from remediation import run

CASES = load(ROOT / "examples" / "remediation-cases.json")


@pytest.mark.parametrize("case", CASES, ids=[c["case_id"] for c in CASES])
def test_remediation_cases(case):
    state, _ = run(case)
    assert state == case["expected"]
