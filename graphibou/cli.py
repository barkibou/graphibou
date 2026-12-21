"""Command line: `uv run graphibou <command>`."""
import argparse
import sys

from graphibou import changed, listing, notations, requires, validate, viewer


def main() -> int:
    parser = argparse.ArgumentParser(prog="graphibou", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="check the nodes, the topics and the edges")
    commands.add_parser("viewer", help="build the HTML viewer in build/index.html")
    index = commands.add_parser("list", help="list the nodes, one per line, by depth")
    index.add_argument("--topic", help="keep to the nodes of one topic, such as fractions")
    index.add_argument("--aliases", action="store_true", help="also give the other names of each node")
    asks = commands.add_parser(
        "requires",
        help="say whether ideas are available to a node, through what it requires",
    )
    asks.add_argument("node", help="the id of a node, such as the one being written")
    asks.add_argument(
        "idea", nargs="+",
        help="the id of a node that its text relies on; several can be given",
    )
    since = commands.add_parser(
        "changed",
        help="list the nodes whose ideas changed since another version, with their descriptions",
    )
    since.add_argument("ref", nargs="?", default="origin/main", help="a git revision to compare with (default: origin/main)")
    signs = commands.add_parser(
        "notations",
        help="list the texts that write a notation their node does not have below it",
    )
    signs.add_argument("node", nargs="*", help="keep to these nodes, such as those of a batch")
    args = parser.parse_args()
    if args.command == "list":
        return listing.main(args.topic, args.aliases)
    if args.command == "changed":
        return changed.main(args.ref)
    if args.command == "notations":
        return notations.main(args.node)
    if args.command == "requires":
        return requires.main(args.node, args.idea)
    run = {"validate": validate.main, "viewer": viewer.main}[args.command]
    return run()


if __name__ == "__main__":
    sys.exit(main())
