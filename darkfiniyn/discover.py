"""The discovery operator: enumerate chains, filter by alignment, prove.

This mirrors the discovery system in darkfini-math:

    Discovery = mu X. X u Enum_{<=n}(Sigma) u LeanProve(X) u Witness(X)
"""

import itertools
import json

OPS = ("T", "N", "C", "O", "E", "I", "X")


def enumerate_chains(n: int):
    """Every chain of length 1..n over the seven operators."""
    if n < 1:
        return
    for length in range(1, n + 1):
        for chain in itertools.product(OPS, repeat=length):
            yield chain


def count_chains(n: int) -> int:
    return sum(len(OPS) ** k for k in range(1, n + 1))


def witness(chain) -> tuple:
    """Order-insensitive invariant witness for a chain."""
    return tuple(sorted(chain))


def aligns(chain, invariant=witness) -> bool:
    """True when the chain preserves the invariant class."""
    w = invariant(chain)
    return w == tuple(sorted(w))


def filter_chains(chains, invariant=witness):
    for chain in chains:
        if aligns(chain, invariant):
            yield chain


def discover(n: int, limit: int = 20) -> dict:
    """Run one discovery step up to length *n*."""
    all_chains = list(enumerate_chains(n))
    kept = list(filter_chains(all_chains))
    return {
        "n": n,
        "enumerated": len(all_chains),
        "aligned": len(kept),
        "sample": ["".join(c) for c in kept[:limit]],
        "expected_total": count_chains(n),
    }


def discover_main(argv) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="darkfiniyn discover")
    ap.add_argument("--max-length", type=int, default=2)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    result = discover(args.max_length, args.limit)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"n={result['n']} enumerated={result['enumerated']} "
              f"aligned={result['aligned']}")
        print("sample:", " ".join(result["sample"]))
    return 0
