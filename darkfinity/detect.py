"""Detect the Darkfini-math class of a repository.

Detection is a weighted sum of six predicates, each answering one question
about whether a repository is a stratified object:

    registry  does spec/registry.yaml exist
    gate      does gates/status.json exist
    layers    how many of the five content layers exist
    proof     does metamathematics/lean contain Lean sources
    align     does alignment/dnd.yaml exist
    refusal   is every gate row measured or explicitly refused

The score maps to a class. Only VERIFIED means the repository carries proofs
for its claims; STRUCTURAL means the claims are well-formed but unproved.
"""

import json
from pathlib import Path

WEIGHTS = {
    "registry": 0.20,
    "gate": 0.20,
    "layers": 0.20,
    "proof": 0.20,
    "align": 0.10,
    "refusal": 0.10,
}

LAYERS = ("syntax", "semantics", "metamathematics", "applications", "alignment")


def _predicates(root: Path) -> dict:
    spec = root / "spec"
    gate = root / "gates" / "status.json"
    lean = root / "metamathematics" / "lean"
    dnd = root / "alignment" / "dnd.yaml"

    p = {
        "registry": 1.0 if (spec / "registry.yaml").exists() else 0.0,
        "gate": 1.0 if gate.exists() else 0.0,
        "layers": sum((root / layer).is_dir() for layer in LAYERS) / len(LAYERS),
        "proof": 1.0 if (lean.is_dir() and any(lean.glob("*.lean"))) else 0.0,
        "align": 1.0 if dnd.exists() else 0.0,
        "refusal": 0.0,
    }

    if gate.exists():
        try:
            data = json.loads(gate.read_text())
            rows = data.get("rows") or {}
            # A row is accounted for when it has a measured value or a reason.
            p["refusal"] = (
                1.0
                if rows
                and all(
                    (r.get("value") is not None)
                    or (r.get("reason") is not None)
                    or r.get("verified")
                    for r in rows.values()
                )
                else 0.0
            )
        except (json.JSONDecodeError, OSError):
            p["refusal"] = 0.0

    return p


def classify(score: float) -> str:
    if score == 0:
        return "NONE"
    if score < 0.50:
        return "PARTIAL"
    if score < 0.75:
        return "STRUCTURAL"
    if score < 0.95:
        return "STRATIFIED"
    return "VERIFIED"


def detect(root) -> dict:
    """Return the detection report for the repository at *root*."""
    root = Path(root).resolve()
    if not root.is_dir():
        return {
            "root": str(root),
            "error": "not a directory",
            "score": 0.0,
            "class": "NONE",
            "predicates": {k: 0.0 for k in WEIGHTS},
            "weights": WEIGHTS,
        }

    p = _predicates(root)
    score = sum(WEIGHTS[k] * p[k] for k in WEIGHTS)
    return {
        "root": str(root),
        "score": round(score, 4),
        "class": classify(score),
        "predicates": p,
        "weights": WEIGHTS,
    }


def detect_main(argv) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="darkfinity detect")
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    result = detect(args.path)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['class']}  score={result['score']}")
        for k, v in result["predicates"].items():
            print(f"  {k:9} {v}")
    return 0 if result.get("class") != "NONE" else 1
