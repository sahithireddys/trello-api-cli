"""Tests for the Trello card creation service."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from trello_card_cli.exceptions import (
    AmbiguousResourceError,
    ResourceNotFoundError,
)
from trello_card_cli.models import Board, BoardList, Card, Label
from trello_card_cli.service import CreateCardRequest, TrelloCardService


class FakeTrelloGateway:
    """In-memory gateway used to test service behavior."""

    def __init__(
        self,
        *,
        boards: list[Board] | None = None,
        board_lists: list[BoardList] | None = None,
        labels: list[Label] | None = None,
    ) -> None:
        self.boards = boards or []
        self.board_lists = board_lists or []
        self.labels = labels or []

        self.created_card_arguments: dict[str, object] | None = None
        self.added_comment: tuple[str, str] | None = None

    def list_boards(self) -> list[Board]:
        """Return configured boards."""
        return self.boards

    def list_board_lists(self, board_id: str) -> list[BoardList]:
        """Return configured board lists."""
        return self.board_lists

    def list_board_labels(self, board_id: str) -> list[Label]:
        """Return configured labels."""
        return self.labels

    def create_card(
        self,
        *,
        list_id: str,
        name: str,
        description: str | None = None,
        label_ids: Sequence[str] = (),
    ) -> Card:
        """Record card creation and return a fake card."""
        self.created_card_arguments = {
            "list_id": list_id,
            "name": name,
            "description": description,
            "label_ids": tuple(label_ids),
        }

        return Card(
            id="card-123",
            name=name,
            url="https://trello.com/c/example",
            list_id=list_id,
        )

    def add_comment(self, card_id: str, comment: str) -> None:
        """Record the comment operation."""
        self.added_comment = (card_id, comment)


def test_create_card_resolves_names_case_insensitively() -> None:
    """The service resolves board, list, and label names."""
    gateway = FakeTrelloGateway(
        boards=[
            Board(id="board-1", name="Engineering"),
        ],
        board_lists=[
            BoardList(id="list-1", name="To Do"),
        ],
        labels=[
            Label(id="label-1", name="Bug", color="red"),
            Label(id="label-2", name="Cloud", color="blue"),
        ],
    )
    service = TrelloCardService(gateway)

    request = CreateCardRequest(
        board_name="engineering",
        list_name="to do",
        card_name="Investigate deployment failure",
        description="Reproduce the issue.",
        label_names=("bug", "CLOUD"),
        comment="Investigation started.",
    )

    card = service.create_card(request)

    assert card.id == "card-123"
    assert gateway.created_card_arguments == {
        "list_id": "list-1",
        "name": "Investigate deployment failure",
        "description": "Reproduce the issue.",
        "label_ids": ("label-1", "label-2"),
    }
    assert gateway.added_comment == (
        "card-123",
        "Investigation started.",
    )


def test_create_card_uses_explicit_ids() -> None:
    """Explicit resource IDs can be used without name resolution."""
    gateway = FakeTrelloGateway()
    service = TrelloCardService(gateway)

    request = CreateCardRequest(
        board_id="board-1",
        list_id="list-1",
        card_name="Test card",
        label_ids=("label-1", "label-1", "label-2"),
        comment="Test comment",
    )

    service.create_card(request)

    assert gateway.created_card_arguments == {
        "list_id": "list-1",
        "name": "Test card",
        "description": None,
        "label_ids": ("label-1", "label-2"),
    }


def test_missing_board_name_raises_resource_not_found() -> None:
    """A missing named board produces a useful application error."""
    gateway = FakeTrelloGateway(
        boards=[
            Board(id="board-1", name="Engineering"),
        ]
    )
    service = TrelloCardService(gateway)

    request = CreateCardRequest(
        board_name="Unknown",
        list_name="To Do",
        card_name="Test card",
        comment="Test comment",
    )

    with pytest.raises(
        ResourceNotFoundError,
        match="No board named 'Unknown' was found",
    ):
        service.create_card(request)


def test_duplicate_board_names_raise_ambiguous_resource_error() -> None:
    """Duplicate board names require users to provide an explicit ID."""
    gateway = FakeTrelloGateway(
        boards=[
            Board(id="board-1", name="Engineering"),
            Board(id="board-2", name="Engineering"),
        ]
    )
    service = TrelloCardService(gateway)

    request = CreateCardRequest(
        board_name="Engineering",
        list_name="To Do",
        card_name="Test card",
        comment="Test comment",
    )

    with pytest.raises(
        AmbiguousResourceError,
        match="More than one board is named 'Engineering'",
    ):
        service.create_card(request)


def test_missing_label_raises_resource_not_found() -> None:
    """An unknown label is reported before the card is created."""
    gateway = FakeTrelloGateway(
        boards=[
            Board(id="board-1", name="Engineering"),
        ],
        board_lists=[
            BoardList(id="list-1", name="To Do"),
        ],
        labels=[
            Label(id="label-1", name="Bug"),
        ],
    )
    service = TrelloCardService(gateway)

    request = CreateCardRequest(
        board_name="Engineering",
        list_name="To Do",
        card_name="Test card",
        label_names=("Missing Label",),
        comment="Test comment",
    )

    with pytest.raises(
        ResourceNotFoundError,
        match="No label named 'Missing Label' was found",
    ):
        service.create_card(request)

    assert gateway.created_card_arguments is None
