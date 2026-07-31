"""Tests for the Trello card command-line interface."""

from __future__ import annotations

import pytest

from trello_card_cli.cli import build_parser, main


def test_add_parser_accepts_names_and_repeated_labels() -> None:
    """The add command accepts board/list names and multiple labels."""
    parser = build_parser()

    args = parser.parse_args(
        [
            "add",
            "--board",
            "Engineering",
            "--list",
            "To Do",
            "--name",
            "Investigate failure",
            "--label",
            "bug",
            "--label",
            "cloud",
            "--comment",
            "Investigation started.",
        ]
    )

    assert args.command == "add"
    assert args.board == "Engineering"
    assert args.board_id is None
    assert args.list_name == "To Do"
    assert args.list_id is None
    assert args.label == ["bug", "cloud"]


def test_add_parser_accepts_explicit_ids() -> None:
    """Board, list, and label IDs are valid alternatives."""
    parser = build_parser()

    args = parser.parse_args(
        [
            "add",
            "--board-id",
            "board-1",
            "--list-id",
            "list-1",
            "--name",
            "Test card",
            "--label-id",
            "label-1",
            "--comment",
            "Test comment",
        ]
    )

    assert args.board_id == "board-1"
    assert args.list_id == "list-1"
    assert args.label_id == ["label-1"]


def test_board_name_and_id_are_mutually_exclusive() -> None:
    """Users cannot provide both a board name and board ID."""
    parser = build_parser()

    with pytest.raises(SystemExit) as error:
        parser.parse_args(
            [
                "add",
                "--board",
                "Engineering",
                "--board-id",
                "board-1",
                "--list",
                "To Do",
                "--name",
                "Test card",
                "--comment",
                "Test comment",
            ]
        )

    assert error.value.code == 2


def test_blank_card_name_is_rejected() -> None:
    """Whitespace-only card names are invalid."""
    parser = build_parser()

    with pytest.raises(SystemExit) as error:
        parser.parse_args(
            [
                "add",
                "--board",
                "Engineering",
                "--list",
                "To Do",
                "--name",
                "   ",
                "--comment",
                "Test comment",
            ]
        )

    assert error.value.code == 2


def test_missing_credentials_return_exit_code_one(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Expected configuration failures do not produce tracebacks."""
    monkeypatch.delenv("TRELLO_API_KEY", raising=False)
    monkeypatch.delenv("TRELLO_API_TOKEN", raising=False)

    exit_code = main(
        [
            "add",
            "--board",
            "Engineering",
            "--list",
            "To Do",
            "--name",
            "Test card",
            "--label",
            "Bug",
            "--comment",
            "Test comment",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Missing required environment variable" in captured.err
    assert "Traceback" not in captured.err
    assert captured.out == ""


def test_at_least_one_label_is_required() -> None:
    """The CLI requires a label name or label ID."""

    with pytest.raises(SystemExit) as error:
        main(
            [
                "add",
                "--board",
                "Engineering",
                "--list",
                "To Do",
                "--name",
                "Test card",
                "--comment",
                "Test comment",
            ]
        )

    assert error.value.code == 2
