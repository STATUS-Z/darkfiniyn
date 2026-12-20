"""Bridge to the vendored Jacobian checkout.

Jacobian is vendored under ``vendor/jacobian`` via an unrelated-histories
subtree merge. This module is the only place that reaches into it, so the rest
of the package never depends on Jacobian's import layout directly.

If Jacobian is not vendored, every call raises a clear error rather than
silently degrading.
"""

import sys
from pathlib import Path

VENDOR = Path(__file__).resolve().parents[1] / "vendor" / "jacobian"
# Jacobian uses a src/ layout: the importable package is src/jacobian, not
# jacobian/ at the repo root. Both are tried so the bridge survives either.
VENDOR_SRC = VENDOR / "src"

_import_error = None
_jacobian = None


def _load():
    """Import the vendored jacobian package once, caching the result."""
    global _jacobian, _import_error
    if _jacobian is not None or _import_error is not None:
        return _jacobian
    if not VENDOR.exists():
        _import_error = RuntimeError(
            f"Jacobian is not vendored at {VENDOR}. Run: "
            "git subtree add --prefix vendor/jacobian jacobian main --squash"
        )
        return None
    for candidate in (VENDOR_SRC, VENDOR):
        if candidate.is_dir() and (candidate / "jacobian").is_dir():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            break
    else:
        _import_error = RuntimeError(
            f"no jacobian package under {VENDOR_SRC} or {VENDOR}"
        )
        return None
    try:
        import jacobian  # type: ignore
    except Exception as exc:  # pragma: no cover - depends on vendor state
        _import_error = RuntimeError(f"could not import vendored jacobian: {exc}")
        _import_error.__cause__ = exc
        return None
    _jacobian = jacobian
    return _jacobian


def available() -> bool:
    """True when the vendored Jacobian package imports cleanly."""
    return _load() is not None


def status() -> dict:
    """Report the vendoring state without raising."""
    mod = _load()
    return {
        "vendor_path": str(VENDOR),
        "vendored": VENDOR.exists(),
        "importable": mod is not None,
        "error": str(_import_error) if _import_error else None,
        "exports": sorted(n for n in dir(mod) if not n.startswith("_"))[:40]
        if mod is not None
        else [],
    }


def _workspace():
    mod = _load()
    if mod is None:
        raise _import_error  # type: ignore[misc]
    ws = getattr(mod, "workspace", None)
    if ws is None:
        raise RuntimeError(
            "vendored jacobian exposes no `workspace` attribute; "
            "inspect vendor/jacobian and adjust jacobian_bridge"
        )
    return ws


def workspace_open(path: str):
    ws = _workspace()
    if not hasattr(ws, "open"):
        raise RuntimeError("jacobian workspace.open not found")
    return ws.open(path)


def workspace_write(path: str, data: str):
    ws = _workspace()
    if not hasattr(ws, "write"):
        raise RuntimeError("jacobian workspace.write not found")
    return ws.write(path, data)


def workspace_query(path: str, query: str):
    ws = _workspace()
    if not hasattr(ws, "query"):
        raise RuntimeError("jacobian workspace.query not found")
    return ws.query(path, query)
