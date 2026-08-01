"""Tests for the Trello REST API client."""

from __future__ import annotations

from unittest.mock import Mock

import pytest
from requests import Response, Session
from requests.exceptions import ConnectionError

from trello_card_cli.client import TrelloClient
from trello_card_cli.config import TrelloConfig
from trello_card_cli.exceptions import TrelloAPIError


@pytest.fixture
def config() -> TrelloConfig:
    """Return test credentials that are never used over the network."""
    return TrelloConfig(
        api_key="test-key",
        api_token="test-token",
    )


def make_response(
    *,
    status_code: int = 200,
    payload: object | None = None,
    text: str = "",
) -> Mock:
    """Create a requests-compatible mocked response."""
    response = Mock(spec=Response)
    response.status_code = status_code
    response.ok = 200 <= status_code < 400
    response.text = text
    response.json.return_value = payload
    return response


def test_list_boards_maps_api_response(config: TrelloConfig) -> None:
    """Board JSON is converted into typed Board objects."""
    session = Mock(spec=Session)
    session.request.return_value = make_response(
        payload=[
            {
                "id": "board-1",
                "name": "Engineering",
                "closed": False,
            }
        ]
    )

    client = TrelloClient(config, session=session)
    boards = client.list_boards()

    assert len(boards) == 1
    assert boards[0].id == "board-1"
    assert boards[0].name == "Engineering"

    session.request.assert_called_once_with(
        method="GET",
        url="https://api.trello.com/1/members/me/boards",
        params={
            "key": "test-key",
            "token": "test-token",
            "fields": "id,name,closed",
            "filter": "open",
        },
        headers={"Accept": "application/json"},
        timeout=10.0,
    )


def test_create_card_sends_labels_and_description(
    config: TrelloConfig,
) -> None:
    """Card creation sends the expected Trello parameters."""
    session = Mock(spec=Session)
    session.request.return_value = make_response(
        payload={
            "id": "card-1",
            "name": "Investigate failure",
            "url": "https://trello.com/c/example",
            "idList": "list-1",
        }
    )

    client = TrelloClient(config, session=session)
    card = client.create_card(
        list_id="list-1",
        name="Investigate failure",
        description="Reproduce the problem.",
        label_ids=("label-1", "label-2"),
    )

    assert card.id == "card-1"
    assert card.list_id == "list-1"

    session.request.assert_called_once_with(
        method="POST",
        url="https://api.trello.com/1/cards",
        params={
            "key": "test-key",
            "token": "test-token",
            "idList": "list-1",
            "name": "Investigate failure",
            "desc": "Reproduce the problem.",
            "idLabels": "label-1,label-2",
        },
        headers={"Accept": "application/json"},
        timeout=10.0,
    )


def test_add_comment_calls_comment_endpoint(
    config: TrelloConfig,
) -> None:
    """Comment creation uses the newly created card ID."""
    session = Mock(spec=Session)
    session.request.return_value = make_response(
        payload={
            "id": "action-1",
            "type": "commentCard",
        }
    )

    client = TrelloClient(config, session=session)
    client.add_comment("card-1", "Investigation started.")

    session.request.assert_called_once_with(
        method="POST",
        url="https://api.trello.com/1/cards/card-1/actions/comments",
        params={
            "key": "test-key",
            "token": "test-token",
            "text": "Investigation started.",
        },
        headers={"Accept": "application/json"},
        timeout=10.0,
    )


def test_authentication_error_has_safe_message(
    config: TrelloConfig,
) -> None:
    """Authentication failures do not expose credentials."""
    session = Mock(spec=Session)
    session.request.return_value = make_response(
        status_code=401,
        payload={"message": "invalid token"},
    )

    client = TrelloClient(config, session=session)

    with pytest.raises(TrelloAPIError) as error:
        client.list_boards()

    message = str(error.value)

    assert "authentication failed" in message.lower()
    assert "test-key" not in message
    assert "test-token" not in message
    assert error.value.status_code == 401


def test_network_error_is_converted_to_application_error(
    config: TrelloConfig,
) -> None:
    """Requests exceptions become safe CLI errors."""
    session = Mock(spec=Session)
    session.request.side_effect = ConnectionError("network unavailable")

    client = TrelloClient(config, session=session)

    with pytest.raises(
        TrelloAPIError,
        match="Unable to communicate with Trello",
    ):
        client.list_boards()


def test_invalid_collection_response_is_rejected(
    config: TrelloConfig,
) -> None:
    """Unexpected API structures fail with a meaningful error."""
    session = Mock(spec=Session)
    session.request.return_value = make_response(payload={"unexpected": "object"})

    client = TrelloClient(config, session=session)

    with pytest.raises(
        TrelloAPIError,
        match="invalid boards response",
    ):
        client.list_boards()


def test_list_board_labels_accepts_unnamed_labels(
    config: TrelloConfig,
) -> None:
    """Trello may return valid labels with an empty name."""
    session = Mock(spec=Session)
    session.request.return_value = make_response(
        payload=[
            {
                "id": "label-unnamed",
                "name": "",
                "color": "green",
            },
            {
                "id": "label-bug",
                "name": "Bug",
                "color": "red",
            },
        ]
    )

    client = TrelloClient(config, session=session)
    labels = client.list_board_labels("board-1")

    assert len(labels) == 2
    assert labels[0].name == ""
    assert labels[1].name == "Bug"
