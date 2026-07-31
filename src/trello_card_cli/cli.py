"""Command-line interface for the Trello card application."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from trello_card_cli.client import TrelloClient
from trello_card_cli.config import TrelloConfig
from trello_card_cli.exceptions import TrelloCLIError
from trello_card_cli.service import CreateCardRequest, TrelloCardService


def _non_empty(value: str) -> str:
    """Validate that a command-line value is not empty or whitespace."""
    cleaned_value = value.strip()

    if not cleaned_value:
        raise argparse.ArgumentTypeError("value must not be empty")

    return cleaned_value


def build_parser() -> argparse.ArgumentParser:
    """Build and return the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="trello-card",
        description="Create a Trello card with labels and a comment.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser(
        "add",
        help="Create a new Trello card.",
        description=(
            "Create a Trello card in a specified board list, attach labels, and add a comment."
        ),
    )

    board_group = add_parser.add_mutually_exclusive_group(required=True)
    board_group.add_argument(
        "--board",
        type=_non_empty,
        help="Exact board name, matched case-insensitively.",
    )
    board_group.add_argument(
        "--board-id",
        type=_non_empty,
        help="Trello board ID.",
    )

    list_group = add_parser.add_mutually_exclusive_group(required=True)
    list_group.add_argument(
        "--list",
        dest="list_name",
        type=_non_empty,
        help="Exact board-list/column name, matched case-insensitively.",
    )
    list_group.add_argument(
        "--list-id",
        type=_non_empty,
        help="Trello list/column ID.",
    )

    add_parser.add_argument(
        "--name",
        required=True,
        type=_non_empty,
        help="Card name.",
    )
    add_parser.add_argument(
        "--description",
        type=str,
        help="Optional card description.",
    )
    add_parser.add_argument(
        "--label",
        action="append",
        default=[],
        type=_non_empty,
        help="Existing board label name. May be supplied multiple times.",
    )
    add_parser.add_argument(
        "--label-id",
        action="append",
        default=[],
        type=_non_empty,
        help="Existing Trello label ID. May be supplied multiple times.",
    )
    add_parser.add_argument(
        "--comment",
        required=True,
        type=_non_empty,
        help="Comment to add after creating the card.",
    )

    return parser


def _run_add_command(args: argparse.Namespace) -> int:
    """Execute the add-card command."""
    config = TrelloConfig.from_environment()
    client = TrelloClient(config)
    service = TrelloCardService(client)

    request = CreateCardRequest(
        board_name=args.board,
        board_id=args.board_id,
        list_name=args.list_name,
        list_id=args.list_id,
        card_name=args.name,
        description=args.description,
        label_names=tuple(args.label),
        label_ids=tuple(args.label_id),
        comment=args.comment,
    )

    card = service.create_card(request)

    print(f"Created card: {card.name}")
    print(f"URL: {card.url}")

    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line application."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "add" and not args.label and not args.label_id:
        parser.error("the add command requires at least one --label or --label-id")

    try:
        if args.command == "add":
            return _run_add_command(args)
    except TrelloCLIError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.error(f"Unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
