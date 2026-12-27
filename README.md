# darkfiniyn

Federated Darkfini tooling stacked on [Jacobian](https://github.com/morluto/jacobian).

## What it does

`darkfiniyn` classifies repositories as Darkfini-math objects and reads their
gate tables. Detection is a weighted sum of six predicates:

| Predicate | Weight | Question |
|---|---|---|
| `registry` | 0.20 | does `spec/registry.yaml` exist |
| `gate` | 0.20 | does `gates/status.json` exist |
| `layers` | 0.20 | how many of the five content layers exist |
| `proof` | 0.20 | does `metamathematics/lean` contain Lean sources |
| `align` | 0.10 | does `alignment/dnd.yaml` exist |
| `refusal` | 0.10 | is every gate row measured or explicitly refused |

The score maps to a class:

| Class | Range |
|---|---|
| `NONE` | score = 0 |
| `PARTIAL` | 0 < score < 0.50 |
| `STRUCTURAL` | 0.50 ≤ score < 0.75 |
| `STRATIFIED` | 0.75 ≤ score < 0.95 |
| `VERIFIED` | score ≥ 0.95 |

## Commands

```sh
darkfiniyn detect <repo> --json     # classify a repository
darkfiniyn gate <repo> --json       # read its gate table
darkfiniyn gate <repo> --claim F-001
darkfiniyn find <path> --json       # find Darkfini-math repos under a directory
darkfiniyn discover --max-length 2  # run the discovery operator
darkfiniyn jacobian                 # report the vendored Jacobian status
darkfiniyn mcp                      # start the MCP server
```

## MCP server

`darkfiniyn mcp` exposes three tools:

- `darkfiniyn_detect(path)` — classify a repository
- `darkfiniyn_gate(repo, claim="")` — read gate rows or one claim
- `darkfiniyn_jacobian_status()` — report the vendor state

It runs on both mcp 1.x (`FastMCP`) and 2.x (`MCPServer`).

## Vendor

Jacobian is vendored under `vendor/jacobian` via an unrelated-histories subtree
merge. Its own history is preserved; future updates arrive as subtree pulls.

Pull updates with:

```sh
git fetch jacobian
git subtree pull --prefix vendor/jacobian jacobian main --squash
```

Jacobian uses a `src/` layout, so the importable package is
`vendor/jacobian/src/jacobian`. `darkfiniyn/jacobian_bridge.py` handles that and
reports honestly when the vendor is absent or exposes no `workspace` API.

## Test

```sh
python3 -m venv .venv
.venv/bin/pip install pytest pyyaml "mcp>=1.0"
.venv/bin/python -m pytest tests -q
```

## License

darkfiniyn's own work is under the Na'at Keystone License in `LICENSE`, the same
license used by [Digitalplanets/hos](https://github.com/Digitalplanets/hos).

The vendored Jacobian engine keeps its MIT license. See `vendor/jacobian/LICENSE`,
`licenses/jacobian-MIT.txt`, and `NOTICE`.
