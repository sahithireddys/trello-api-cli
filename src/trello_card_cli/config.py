"""Configuration loading for the Trello card CLI."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

from trello_card_cli.exceptions import ConfigurationError


@dataclass(frozen=True, slots=True)
class TrelloConfig:
    """Credentials and connection settings required by the Trello client."""

    api_key: str
    api_token: str
    base_url: str = "https://api.trello.com/1"
    timeout_seconds: float = 10.0

    @classmethod
    def from_environment(
        cls,
        environment: Mapping[str, str] | None = None,
    ) -> TrelloConfig:
        """Create configuration from environment variables.

        Args:
            environment: Optional mapping used instead of ``os.environ``.
                Passing a mapping makes configuration behavior easy to test.

        Returns:
            A validated Trello configuration object.

        Raises:
            ConfigurationError: If the API key or token is missing.
        """
        values = os.environ if environment is None else environment

        api_key = values.get("TRELLO_API_KEY", "").strip()
        api_token = values.get("TRELLO_API_TOKEN", "").strip()

        missing_variables: list[str] = []

        if not api_key:
            missing_variables.append("TRELLO_API_KEY")

        if not api_token:
            missing_variables.append("TRELLO_API_TOKEN")

        if missing_variables:
            missing = ", ".join(missing_variables)
            raise ConfigurationError(
                f"Missing required environment variable(s): {missing}. "
                "Set them before running the command."
            )

        return cls(
            api_key=api_key,
            api_token=api_token,
        )
