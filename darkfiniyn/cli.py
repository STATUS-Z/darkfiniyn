"""Command line interface for darkfiniyn."""

import sys

USAGE = """usage: darkfiniyn <command> [options]

commands:
  detect <repo>     classify a repository as a Darkfini-math object
  gate <repo>       read its gate table
  find <path>       find Darkfini-math repositories under a directory
  discover          run the discovery operator
  jacobian          report the vendored Jacobian status
  mcp               start the MCP server
"""


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(USAGE)
        return 0

    cmd, rest = argv[0], argv[1:]

    if cmd == "detect":
        from .detect import detect_main

        return detect_main(rest)
    if cmd == "gate":
        from .gate import gate_main

        return gate_main(rest)
    if cmd == "find":
        from .find import find_main

        return find_main(rest)
    if cmd == "discover":
        from .discover import discover_main

        return discover_main(rest)
    if cmd == "jacobian":
        from . import jacobian_bridge

        import json

        print(json.dumps(jacobian_bridge.status(), indent=2))
        return 0
    if cmd == "mcp":
        from .mcp_server import run

        return run()

    print(f"unknown command: {cmd}", file=sys.stderr)
    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
