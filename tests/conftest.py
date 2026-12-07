import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "kyc-kyb-program-design"
sys.path.insert(0, str(SKILL / "scripts"))


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
