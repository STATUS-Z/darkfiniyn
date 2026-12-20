"""Find Darkfini-math repositories under a directory tree."""

from pathlib import Path

from .detect import detect


def find(root, min_score: float = 0.5, max_depth: int = 6):
    """Yield detection reports for repositories scoring at least *min_score*."""
    root = Path(root).resolve()
    seen = set()
    for candidate in _walk(root, max_depth):
        if candidate in seen:
            continue
        seen.add(candidate)
        report = detect(candidate)
        if report["score"] >= min_score:
            yield report


def _walk(root: Path, max_depth: int):
    """Yield directories that look like repository roots."""
    if not root.is_dir():
        return
    stack = [(root, 0)]
    while stack:
        current, depth = stack.pop()
        if depth > max_depth:
            continue
        if (current / "spec" / "registry.yaml").exists() or (
            current / "gates" / "status.json"
        ).exists():
            yield current
        try:
            children = [
                c
                for c in current.iterdir()
                if c.is_dir() and not c.name.startswith(".") and c.name != "vendor"
            ]
        except OSError:
            continue
        for child in children:
            stack.append((child, depth + 1))


def find_main(argv) -> int:
    import argparse
    import json

    ap = argparse.ArgumentParser(prog="darkfinity find")
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--min-score", type=float, default=0.5)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    results = list(find(args.path, args.min_score))
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"{r['class']:11} {r['score']:.2f}  {r['root']}")
        if not results:
            print("no Darkfini-math repositories found")
    return 0
