"""Application service for creating Trello cards."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol, TypeVar

from trello_card_cli.exceptions import (
    AmbiguousResourceError,
    ResourceNotFoundError,
)
from trello_card_cli.models import Board, BoardList, Card, Label


class TrelloGateway(Protocol):
    """Operations required by the card-creation service."""

    def list_boards(self) -> list[Board]:
        """Return boards accessible to the authenticated member."""

    def list_board_lists(self, board_id: str) -> list[BoardList]:
        """Return open lists on a board."""

    def list_board_labels(self, board_id: str) -> list[Label]:
        """Return labels available on a board."""

    def create_card(
        self,
        *,
        list_id: str,
        name: str,
        description: str | None = None,
        label_ids: Sequence[str] = (),
    ) -> Card:
        """Create a card."""

    def add_comment(self, card_id: str, comment: str) -> None:
        """Add a comment to a card."""


@dataclass(frozen=True, slots=True)
class CreateCardRequest:
    """Validated input required to create a Trello card."""

    card_name: str
    comment: str
    board_name: str | None = None
    board_id: str | None = None
    list_name: str | None = None
    list_id: str | None = None
    description: str | None = None
    label_names: tuple[str, ...] = ()
    label_ids: tuple[str, ...] = ()


_ResourceT = TypeVar("_ResourceT", Board, BoardList, Label)


def _resolve_by_name(
    resources: Sequence[_ResourceT],
    requested_name: str,
    resource_type: str,
) -> _ResourceT:
    """Resolve a resource by case-insensitive exact name."""
    normalized_name = requested_name.casefold().strip()

    matches = [
        resource for resource in resources if resource.name.casefold().strip() == normalized_name
    ]

    if not matches:
        raise ResourceNotFoundError(f"No {resource_type} named '{requested_name}' was found.")

    if len(matches) > 1:
        matching_ids = ", ".join(resource.id for resource in matches)
        raise AmbiguousResourceError(
            f"More than one {resource_type} is named '{requested_name}'. "
            f"Use an ID instead. Matching IDs: {matching_ids}"
        )

    return matches[0]


class TrelloCardService:
    """Coordinate resource resolution and Trello card creation."""

    def __init__(self, gateway: TrelloGateway) -> None:
        """Initialize the service with a Trello API gateway."""
        self._gateway = gateway

    def create_card(self, request: CreateCardRequest) -> Card:
        """Create a card with labels and a comment."""
        board_id = self._resolve_board_id(request)
        list_id = self._resolve_list_id(request, board_id)
        label_ids = self._resolve_label_ids(request, board_id)

        card = self._gateway.create_card(
            list_id=list_id,
            name=request.card_name,
            description=request.description,
            label_ids=label_ids,
        )

        self._gateway.add_comment(card.id, request.comment)

        return card

    def _resolve_board_id(self, request: CreateCardRequest) -> str:
        """Resolve the requested board to an ID."""
        if request.board_id:
            return request.board_id

        if request.board_name is None:
            raise ValueError("A board name or board ID is required.")

        board = _resolve_by_name(
            self._gateway.list_boards(),
            request.board_name,
            "board",
        )
        return board.id

    def _resolve_list_id(
        self,
        request: CreateCardRequest,
        board_id: str,
    ) -> str:
        """Resolve the requested board list to an ID."""
        if request.list_id:
            return request.list_id

        if request.list_name is None:
            raise ValueError("A list name or list ID is required.")

        board_list = _resolve_by_name(
            self._gateway.list_board_lists(board_id),
            request.list_name,
            "list",
        )
        return board_list.id

    def _resolve_label_ids(
        self,
        request: CreateCardRequest,
        board_id: str,
    ) -> tuple[str, ...]:
        """Resolve label names and combine them with explicit label IDs."""
        resolved_ids = list(request.label_ids)

        if request.label_names:
            available_labels = self._gateway.list_board_labels(board_id)

            for label_name in request.label_names:
                label = _resolve_by_name(
                    available_labels,
                    label_name,
                    "label",
                )
                resolved_ids.append(label.id)

        return tuple(dict.fromkeys(resolved_ids))
