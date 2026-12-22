"""Command line: `uv run graphibou <command>`."""
import argparse
import sys
from typing import TypeAlias

from graphibou import changed, listing, notations, requires, validate, viewer

# The names the commands had before, each with the one that replaces it. They
# still run, after a line on the standard error that names the new command.
FORMER = {
    "validate": "check",
    "requires": "check requires",
    "changed": "check diff",
    "notations": "check notations",
    "viewer": "build",
}


Commands: TypeAlias = "argparse._SubParsersAction[argparse.ArgumentParser]"


def add_command(commands: Commands, name: str, help: str | None) -> argparse.ArgumentParser:
    """Add a command, without a line in the help when `help` is None: argparse
    lists a command there as soon as it is given a help, even None."""
    if help is None:
        return commands.add_parser(name)
    return commands.add_parser(name, help=help)


def add_requires(commands: Commands, name: str, help: str | None = None) -> None:
    asks = add_command(commands, name, help)
    asks.add_argument("node", help="the id of a node, such as the one being written")
    asks.add_argument(
        "idea", nargs="+",
        help="the id of a node that its text relies on; several can be given",
    )


def add_diff(commands: Commands, name: str, help: str | None = None) -> None:
    since = add_command(commands, name, help)
    since.add_argument("ref", nargs="?", default="origin/main", help="a git revision to compare with (default: origin/main)")


def add_notations(commands: Commands, name: str, help: str | None = None) -> None:
    signs = add_command(commands, name, help)
    signs.add_argument("node", nargs="*", help="keep to these nodes, such as those of a batch")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="graphibou", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True, metavar="{check,list,build}")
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
    reports = check.add_subparsers(dest="report", metavar="{requires,diff,notations}")
    add_requires(
        reports, "requires",
        help="say whether ideas are available to a node, through all that it requires",
    )
    add_diff(
        reports, "diff",
        help="list the nodes whose ideas changed since another version, with their descriptions",
    )
    add_notations(
        reports, "notations",
        help="list the texts that write a notation their node does not have below it",
    )
    index = commands.add_parser("list", help="list the nodes, one per line, by depth")
    index.add_argument("--topic", help="keep to the nodes of one topic, such as fractions")
    index.add_argument("--aliases", action="store_true", help="also give the other names of each node")
    build = commands.add_parser("build", help="build the HTML viewer in build/index.html")
    build.add_argument(
        "target", nargs="?", choices=["viewer"], default="viewer",
        help="what to build (default: viewer, the only one)",
    )
    # The former names are given no help, so the help does not list them.
    commands.add_parser("validate")
    commands.add_parser("viewer")
    add_requires(commands, "requires")
    add_diff(commands, "changed")
    add_notations(commands, "notations")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    command: str = args.command
    if command in FORMER:
        print(f"`graphibou {command}` is now `graphibou {FORMER[command]}`.", file=sys.stderr)
        command = FORMER[command]
    elif command == "check" and args.report:
        command = f"check {args.report}"
    if command == "list":
        return listing.main(args.topic, args.aliases)
    if command == "check diff":
        return changed.main(args.ref)
    if command == "check notations":
        return notations.main(args.node)
    if command == "check requires":
        return requires.main(args.node, args.idea)
    if command == "build":
        return viewer.main()
    return validate.main()


if __name__ == "__main__":
    sys.exit(main())
