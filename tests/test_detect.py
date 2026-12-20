"""Tests for darkfinity detection and gate reading."""

import json
from pathlib import Path

from darkfinity.detect import classify, detect
from darkfinity.discover import count_chains, discover, enumerate_chains
from darkfinity.gate import accounting


def test_classify_thresholds():
    assert classify(0.0) == "NONE"
    assert classify(0.25) == "PARTIAL"
    assert classify(0.60) == "STRUCTURAL"
    assert classify(0.80) == "STRATIFIED"
    assert classify(0.96) == "VERIFIED"


def test_detect_empty_dir_is_none(tmp_path):
    report = detect(tmp_path)
    assert report["class"] == "NONE"
    assert report["score"] == 0.0


def test_detect_missing_dir_is_none(tmp_path):
    report = detect(tmp_path / "nope")
    assert report["class"] == "NONE"
    assert "error" in report


def test_detect_full_layout_is_verified(tmp_path):
    """A repo with every predicate satisfied scores VERIFIED."""
    (tmp_path / "spec").mkdir()
    (tmp_path / "spec" / "registry.yaml").write_text("version: 2\n")
    (tmp_path / "gates").mkdir()
    (tmp_path / "gates" / "status.json").write_text(
        json.dumps({"schema": 2, "rows": {"F-001": {"value": None, "reason": "proof missing"}}})
    )
    for layer in ("syntax", "semantics", "metamathematics", "applications", "alignment"):
        (tmp_path / layer).mkdir()
    lean = tmp_path / "metamathematics" / "lean"
    lean.mkdir(parents=True)
    (lean / "Closure.lean").write_text("theorem closure : True := trivial\n")
    (tmp_path / "alignment" / "dnd.yaml").write_text("version: 1\n")

    report = detect(tmp_path)
    assert report["class"] == "VERIFIED"
    assert report["score"] == 1.0
    assert all(v == 1.0 for v in report["predicates"].values())


def test_detect_missing_proof_caps_below_verified(tmp_path):
    """Without Lean sources the score cannot reach VERIFIED."""
    (tmp_path / "spec").mkdir()
    (tmp_path / "spec" / "registry.yaml").write_text("version: 2\n")
    (tmp_path / "gates").mkdir()
    (tmp_path / "gates" / "status.json").write_text(
        json.dumps({"rows": {"F-001": {"value": 1, "reason": None}}})
    )
    for layer in ("syntax", "semantics", "metamathematics", "applications", "alignment"):
        (tmp_path / layer).mkdir()
    (tmp_path / "alignment" / "dnd.yaml").write_text("version: 1\n")

    report = detect(tmp_path)
    assert report["predicates"]["proof"] == 0.0
    assert report["class"] != "VERIFIED"


def test_accounting_flags_silent_rows():
    gate = {
        "rows": {
            "a": {"value": 1, "reason": None},
            "b": {"value": None, "reason": "refused"},
            "c": {"value": None, "reason": None},
        }
    }
    summary = accounting(gate)
    assert summary["no_silent_defaults"] is False
    assert summary["unaccounted"] == ["c"]
    assert summary["measured"] == 1
    assert summary["refused"] == 1


def test_accounting_clean():
    gate = {"rows": {"a": {"value": 1, "reason": None},
                     "b": {"value": None, "reason": "proof missing"}}}
    summary = accounting(gate)
    assert summary["no_silent_defaults"] is True


def test_enumerate_chain_counts():
    assert count_chains(1) == 7
    assert count_chains(2) == 7 + 49
    assert len(list(enumerate_chains(2))) == 56


def test_discover_is_deterministic():
    a = discover(2)
    b = discover(2)
    assert a == b
    assert a["enumerated"] == a["expected_total"]


def test_cli_detect_runs(tmp_path, capsys):
    from darkfinity.cli import main

    (tmp_path / "spec").mkdir()
    (tmp_path / "spec" / "registry.yaml").write_text("version: 2\n")
    rc = main(["detect", str(tmp_path), "--json"])
    out = capsys.readouterr().out
    assert rc == 0
    assert json.loads(out)["predicates"]["registry"] == 1.0


def test_cli_unknown_command(capsys):
    from darkfinity.cli import main

    rc = main(["bogus"])
    assert rc == 2
    assert "unknown command" in capsys.readouterr().err


def test_accounting_counts_proof_as_measured():
    """E=4 rows carry proof, not value. They must count as accounted for."""
    gate = {
        "rows": {
            "F-001": {"value": None, "reason": None, "proof": "Darkfini.closure"},
            "F-050": {"value": None, "reason": "proof missing", "proof": None},
        }
    }
    summary = accounting(gate)
    assert summary["proved"] == 1
    assert summary["no_silent_defaults"] is True
    assert summary["unaccounted"] == []


def test_accounting_still_flags_row_with_nothing():
    gate = {"rows": {"bad": {"value": None, "reason": None, "proof": None}}}
    summary = accounting(gate)
    assert summary["no_silent_defaults"] is False
    assert summary["unaccounted"] == ["bad"]


def test_mcp_server_builds_with_tools():
    """The MCP server must build and register its tools on mcp 1.x or 2.x."""
    import asyncio

    from darkfinity.mcp_server import build

    mcp = build()
    names = [t.name for t in asyncio.run(mcp.list_tools())]
    assert "darkfinity_detect" in names
    assert "darkfinity_gate" in names
    assert "darkfinity_jacobian_status" in names


def test_jacobian_bridge_reports_state():
    """The bridge must report honestly whether the vendor imports."""
    from darkfinity import jacobian_bridge

    st = jacobian_bridge.status()
    assert st["vendored"] is True
    assert isinstance(st["importable"], bool)
    # When it is importable there is no error; when not, there is one.
    assert (st["error"] is None) == st["importable"]
