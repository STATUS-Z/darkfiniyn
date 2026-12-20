"""Read gate rows from a repository's gates/status.json."""

import json
from pathlib import Path


def load_gate(repo) -> dict:
    path = Path(repo) / "gates" / "status.json"
    if not path.exists():
        return {"ok": False, "reason": f"no gates/status.json in {repo}"}
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        return {"ok": False, "reason": f"invalid JSON: {exc}"}


def accounting(gate: dict) -> dict:
    """Summarize whether every row is measured or explicitly refused.

    A row is accounted for when it carries any of:
      - a measured ``value``
      - an explicit ``reason`` (a named refusal)
      - a ``proof`` (an E=4 row is measured by its Lean declaration, and its
        value stays null by design)

    Missing all three is a silent default and fails the gate.
    """
    rows = gate.get("rows") or {}

    def accounted(r) -> bool:
        return (
            r.get("value") is not None
            or r.get("reason") is not None
            or r.get("proof") is not None
        )

    measured = [k for k, r in rows.items() if r.get("value") is not None]
    proved = [k for k, r in rows.items() if r.get("proof") is not None]
    refused = [
        k
        for k, r in rows.items()
        if r.get("reason") is not None and r.get("value") is None
    ]
    unaccounted = [k for k, r in rows.items() if not accounted(r)]
    return {
        "rows": len(rows),
        "measured": len(measured),
        "proved": len(proved),
        "refused": len(refused),
        "unaccounted": unaccounted,
        "no_silent_defaults": not unaccounted,
        "schema": gate.get("schema"),
        "gate": gate.get("gate"),
        "gate_plus": gate.get("gate_plus"),
        "evidence_histogram": gate.get("evidence_histogram"),
    }


def gate_main(argv) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="darkfinity gate")
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--claim", default=None, help="print a single row by id")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    gate = load_gate(args.repo)
    if gate.get("ok") is False:
        print(json.dumps(gate))
        return 1

    rows = gate.get("rows") or {}

    if args.claim:
        row = rows.get(args.claim)
        if row is None:
            print(json.dumps({"reason": "missing", "claim": args.claim}))
            return 1
        print(json.dumps(row, indent=2, sort_keys=True))
        return 0 if row.get("verified") or row.get("reason") else 1

    summary = accounting(gate)
    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print(f"rows={summary['rows']} measured={summary['measured']} "
              f"refused={summary['refused']}")
        print(f"no_silent_defaults={summary['no_silent_defaults']}")
        if summary["unaccounted"]:
            print("unaccounted:", ", ".join(summary["unaccounted"][:10]))
    return 0 if summary["no_silent_defaults"] else 1
