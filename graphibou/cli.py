"""Command line: `uv run graphibou <command>`."""
import argparse
import sys

from graphibou import changed, listing, notations, requires, validate, viewer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="graphibou", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser(
        "check",
        help="check the nodes, the topics and the edges; or, with a name after it, print one report",
        description=(
            "Alone: check the nodes, the topics and the edges, and fail on any error. "
            "This is the check that a pull request must pass. "
            "With a name after it: print one report for a reader to judge. "
            "A report does not fail on what it lists."
        ),
    )
    reports = check.add_subparsers(dest="report")
    asks = reports.add_parser(
        "requires",
        help="say whether ideas are available to a node, through all that it requires",
    )
    asks.add_argument("node", help="the id of a node, such as the one being written")
    asks.add_argument(
        "idea", nargs="+",
        help="the id of a node that its text relies on; several can be given",
    )
    since = reports.add_parser(
        "diff",
        help="list the nodes whose ideas changed since another version, with their descriptions",
    )
    since.add_argument("ref", nargs="?", default="origin/main", help="a git revision to compare with (default: origin/main)")
    signs = reports.add_parser(
        "notations",
        help="list the texts that write a notation their node does not have below it",
    )
    signs.add_argument("node", nargs="*", help="keep to these nodes, such as those of a batch")
    index = commands.add_parser("list", help="list the nodes, one per line, by depth")
    index.add_argument("--topic", help="keep to the nodes of one topic, such as fractions")
    index.add_argument("--aliases", action="store_true", help="also give the other names of each node")
    build = commands.add_parser("build", help="build the HTML viewer in build/index.html")
    build.add_argument(
        "target", nargs="?", choices=["viewer"], default="viewer",
        help="what to build (default: viewer, the only one)",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "list":
        return listing.main(args.topic, args.aliases)
    if args.command == "build":
        return viewer.main()
    if args.report == "requires":
        return requires.main(args.node, args.idea)
    if args.report == "diff":
        return changed.main(args.ref)
    if args.report == "notations":
        return notations.main(args.node)
    return validate.main()


if __name__ == "__main__":
    sys.exit(main())
