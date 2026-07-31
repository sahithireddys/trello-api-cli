"""Tests for Trello configuration loading."""

from __future__ import annotations

import pytest

from trello_card_cli.config import TrelloConfig
from trello_card_cli.exceptions import ConfigurationError


def test_configuration_loads_from_environment_mapping() -> None:
    """Credentials are loaded and whitespace is removed."""
    config = TrelloConfig.from_environment(
        {
            "TRELLO_API_KEY": " test-key ",
            "TRELLO_API_TOKEN": " test-token ",
        }
    )

    assert config.api_key == "test-key"
    assert config.api_token == "test-token"
    assert config.base_url == "https://api.trello.com/1"
    assert config.timeout_seconds == 10.0


@pytest.mark.parametrize(
    ("environment", "missing_names"),
    [
        ({}, "TRELLO_API_KEY, TRELLO_API_TOKEN"),
        (
            {"TRELLO_API_KEY": "key"},
            "TRELLO_API_TOKEN",
        ),
        (
            {"TRELLO_API_TOKEN": "token"},
            "TRELLO_API_KEY",
        ),
        (
            {
                "TRELLO_API_KEY": "   ",
                "TRELLO_API_TOKEN": "token",
            },
            "TRELLO_API_KEY",
        ),
    ],
)
def test_missing_credentials_raise_configuration_error(
    environment: dict[str, str],
    missing_names: str,
) -> None:
    """Missing and blank credentials are rejected."""
    with pytest.raises(
        ConfigurationError,
        match=missing_names,
    ):
        TrelloConfig.from_environment(environment)
