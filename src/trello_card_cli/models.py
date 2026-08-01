"""Typed application models for selected Trello resources."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from trello_card_cli.exceptions import TrelloAPIError


def _required_string(
    payload: Mapping[str, Any],
    field_name: str,
    resource_name: str,
) -> str:
    """Read and validate a required string field from an API response."""
    value = payload.get(field_name)

    if not isinstance(value, str) or not value.strip():
        raise TrelloAPIError(
            f"Trello returned an invalid {resource_name}: missing string field '{field_name}'."
        )

    return value


def _optional_string(
    payload: Mapping[str, Any],
    field_name: str,
) -> str:
    """Read an optional string field from an API response."""
    value = payload.get(field_name)

    if value is None:
        return ""

    if not isinstance(value, str):
        raise TrelloAPIError(f"Trello returned an invalid field '{field_name}': expected a string.")

    return value


@dataclass(frozen=True, slots=True)
class Board:
    """A Trello board used by the current member."""

    id: str
    name: str
    closed: bool = False

    @classmethod
    def from_api(cls, payload: Mapping[str, Any]) -> Board:
        """Create a board from a Trello API response."""
        return cls(
            id=_required_string(payload, "id", "board"),
            name=_required_string(payload, "name", "board"),
            closed=bool(payload.get("closed", False)),
        )


@dataclass(frozen=True, slots=True)
class BoardList:
    """A column/list belonging to a Trello board."""

    id: str
    name: str
    closed: bool = False

    @classmethod
    def from_api(cls, payload: Mapping[str, Any]) -> BoardList:
        """Create a board list from a Trello API response."""
        return cls(
            id=_required_string(payload, "id", "list"),
            name=_required_string(payload, "name", "list"),
            closed=bool(payload.get("closed", False)),
        )


@dataclass(frozen=True, slots=True)
class Label:
    """A label available on a Trello board."""

    id: str
    name: str
    color: str | None = None

    @classmethod
    def from_api(cls, payload: Mapping[str, Any]) -> Label:
        """Create a label from a Trello API response."""
        color_value = payload.get("color")

        return cls(
            id=_required_string(payload, "id", "label"),
            name=_optional_string(payload, "name"),
            color=color_value if isinstance(color_value, str) else None,
        )


@dataclass(frozen=True, slots=True)
class Card:
    """A Trello card created by the application."""

    id: str
    name: str
    url: str
    list_id: str

    @classmethod
    def from_api(cls, payload: Mapping[str, Any]) -> Card:
        """Create a card from a Trello API response."""
        return cls(
            id=_required_string(payload, "id", "card"),
            name=_required_string(payload, "name", "card"),
            url=_required_string(payload, "url", "card"),
            list_id=_required_string(payload, "idList", "card"),
        )
