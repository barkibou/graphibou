"""Command line: `uv run graphibou <command>`."""
import argparse
import sys

from graphibou import build, check, diff, lang_drift, listing, notations, requires


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="graphibou", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "check",
        help="check the nodes, the topics and the edges, and fail on any error",
    )
    shows = commands.add_parser(
        "show",
        help="print one report for a reader to judge (does not fail on what it lists)",
    )
    reports = shows.add_subparsers(dest="report", required=True)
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
        help="say what changed since another version: nodes, edges, flags, texts and depths, then the nodes whose ideas changed",
    )
    since.add_argument("ref", nargs="?", default="origin/main", help="a git revision to compare with (default: origin/main)")
    signs = reports.add_parser(
        "notations",
        help="list the texts that write a notation their node does not have below it",
    )
    signs.add_argument("node", nargs="*", help="keep to these nodes, such as those of a batch")
    digits = reports.add_parser(
        "lang-drift",
        help="list the texts whose numbers in digits are not the same in the two languages",
    )
    digits.add_argument("node", nargs="*", help="keep to these nodes, such as those of a batch")
    index = commands.add_parser("list", help="list the nodes, one per line, by depth")
    index.add_argument("--topic", help="keep to the nodes of one topic, such as fractions")
    index.add_argument("--aliases", action="store_true", help="also give the other names of each node")
    builds = commands.add_parser("build", help="build the HTML explorer in build/index.html")
    builds.add_argument(
        "target", nargs="?", choices=["explorer"], default="explorer",
        help="what to build (default: explorer, the only one)",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "check":
        return check.main()
    if args.command == "list":
        return listing.main(args.topic, args.aliases)
    if args.command == "build":
        return build.main()
    if args.report == "requires":
        return requires.main(args.node, args.idea)
    if args.report == "diff":
        return diff.main(args.ref)
    if args.report == "lang-drift":
        return lang_drift.main(args.node)
    return notations.main(args.node)


if __name__ == "__main__":
    sys.exit(main())
