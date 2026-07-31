"""HTTP client for the subset of the Trello REST API used by the CLI."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, TypeAlias, cast

import requests
from requests import Response, Session
from requests.exceptions import RequestException

from trello_card_cli.config import TrelloConfig
from trello_card_cli.exceptions import TrelloAPIError
from trello_card_cli.models import Board, BoardList, Card, Label

_JSON = dict[str, Any]

_QueryScalar: TypeAlias = str | bytes | int | float

_QueryValue: TypeAlias = _QueryScalar | Sequence[_QueryScalar] | None

_QueryParams: TypeAlias = Mapping[str, _QueryValue]


class TrelloClient:
    """A small Trello REST API client.

    This class intentionally uses a general-purpose HTTP library rather than
    an existing Trello SDK, as required by the assessment.
    """

    def __init__(
        self,
        config: TrelloConfig,
        *,
        session: Session | None = None,
    ) -> None:
        """Initialize the client.

        Args:
            config: Validated Trello credentials and connection settings.
            session: Optional requests session, primarily for testing and
                connection reuse.
        """
        self._config = config
        self._session = session or requests.Session()

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: _QueryParams | None = None,
    ) -> Any:
        """Send an authenticated request and decode its JSON response."""
        request_params: dict[str, _QueryValue] = {
            "key": self._config.api_key,
            "token": self._config.api_token,
        }

        if params is not None:
            request_params.update(params)

        url = f"{self._config.base_url.rstrip('/')}/{path.lstrip('/')}"

        try:
            response = self._session.request(
                method=method,
                url=url,
                params=request_params,
                headers={"Accept": "application/json"},
                timeout=self._config.timeout_seconds,
            )
        except RequestException as exc:
            raise TrelloAPIError(
                "Unable to communicate with Trello. Check your internet connection and try again."
            ) from exc

        self._raise_for_status(response)

        try:
            return response.json()
        except requests.exceptions.JSONDecodeError as exc:
            raise TrelloAPIError(
                "Trello returned a response that was not valid JSON.",
                status_code=response.status_code,
            ) from exc

    @staticmethod
    def _raise_for_status(response: Response) -> None:
        """Convert unsuccessful HTTP responses into safe application errors."""
        if response.ok:
            return

        status_code = response.status_code
        detail = TrelloClient._extract_error_detail(response)

        if status_code == 400:
            message = f"Trello rejected the request: {detail}"
        elif status_code == 401:
            message = "Trello authentication failed. Check TRELLO_API_KEY and TRELLO_API_TOKEN."
        elif status_code == 403:
            message = f"Trello denied permission for this operation: {detail}"
        elif status_code == 404:
            message = f"The requested Trello resource was not found: {detail}"
        elif status_code == 429:
            message = "Trello's rate limit was reached. Wait and try again."
        elif status_code >= 500:
            message = f"Trello is temporarily unavailable (HTTP {status_code}). Try again later."
        else:
            message = f"Trello request failed with HTTP {status_code}: {detail}"

        raise TrelloAPIError(message, status_code=status_code)

    @staticmethod
    def _extract_error_detail(response: Response) -> str:
        """Extract a useful error description without exposing request secrets."""
        try:
            payload = response.json()
        except requests.exceptions.JSONDecodeError:
            payload = None

        if isinstance(payload, dict):
            for field_name in ("message", "error"):
                field_value = payload.get(field_name)
                if isinstance(field_value, str) and field_value.strip():
                    return field_value.strip()

        body = response.text.strip()

        if body:
            return body[:200]

        return "No additional details were provided."

    @staticmethod
    def _require_object(payload: Any, resource_name: str) -> _JSON:
        """Validate that a response payload is a JSON object."""
        if not isinstance(payload, dict):
            raise TrelloAPIError(f"Trello returned an invalid {resource_name} response.")

        return cast(_JSON, payload)

    @staticmethod
    def _require_object_list(payload: Any, resource_name: str) -> list[_JSON]:
        """Validate that a response payload is a list of JSON objects."""
        if not isinstance(payload, list):
            raise TrelloAPIError(f"Trello returned an invalid {resource_name} response.")

        objects: list[_JSON] = []

        for item in payload:
            if not isinstance(item, dict):
                raise TrelloAPIError(
                    f"Trello returned an invalid item in the {resource_name} response."
                )
            objects.append(cast(_JSON, item))

        return objects

    def list_boards(self) -> list[Board]:
        """Return open boards belonging to the authenticated Trello member."""
        payload = self._request(
            "GET",
            "/members/me/boards",
            params={
                "fields": "id,name,closed",
                "filter": "open",
            },
        )

        return [Board.from_api(item) for item in self._require_object_list(payload, "boards")]

    def list_board_lists(self, board_id: str) -> list[BoardList]:
        """Return open lists belonging to a board."""
        payload = self._request(
            "GET",
            f"/boards/{board_id}/lists",
            params={
                "fields": "id,name,closed",
                "filter": "open",
            },
        )

        return [
            BoardList.from_api(item) for item in self._require_object_list(payload, "board lists")
        ]

    def list_board_labels(self, board_id: str) -> list[Label]:
        """Return labels available on a board."""
        payload = self._request(
            "GET",
            f"/boards/{board_id}/labels",
            params={
                "fields": "id,name,color",
                "limit": 1000,
            },
        )

        return [Label.from_api(item) for item in self._require_object_list(payload, "board labels")]

    def create_card(
        self,
        *,
        list_id: str,
        name: str,
        description: str | None = None,
        label_ids: Sequence[str] = (),
    ) -> Card:
        """Create a Trello card in the specified list."""
        params: dict[str, _QueryValue] = {
            "idList": list_id,
            "name": name,
        }

        if description:
            params["desc"] = description

        if label_ids:
            params["idLabels"] = ",".join(label_ids)

        payload = self._request(
            "POST",
            "/cards",
            params=params,
        )

        return Card.from_api(self._require_object(payload, "card creation"))

    def add_comment(self, card_id: str, comment: str) -> None:
        """Add a comment to an existing card."""
        payload = self._request(
            "POST",
            f"/cards/{card_id}/actions/comments",
            params={"text": comment},
        )

        self._require_object(payload, "comment creation")
