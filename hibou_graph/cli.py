"""Command line: `uv run hibou-graph <command>`."""
import argparse
import sys

from hibou_graph import validate, viewer


def main() -> int:
    parser = argparse.ArgumentParser(prog="hibou-graph", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="check the nodes, the topics and the edges")
    commands.add_parser("viewer", help="build the HTML viewer in build/index.html")
    args = parser.parse_args()
    run = {"validate": validate.main, "viewer": viewer.main}[args.command]
    return run()


if __name__ == "__main__":
    sys.exit(main())
