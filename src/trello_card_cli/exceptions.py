"""Application-specific exceptions for the Trello card CLI."""

from __future__ import annotations


class TrelloCLIError(Exception):
    """Base exception for errors that can be presented safely to CLI users."""


class ConfigurationError(TrelloCLIError):
    """Raised when required application configuration is missing or invalid."""


class TrelloAPIError(TrelloCLIError):
    """Raised when Trello returns an unsuccessful or malformed response."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
    ) -> None:
        """Initialize an API error without exposing credentials."""
        super().__init__(message)
        self.status_code = status_code


class ResourceNotFoundError(TrelloCLIError):
    """Raised when a requested board, list, or label cannot be found."""


class AmbiguousResourceError(TrelloCLIError):
    """Raised when a resource name matches more than one Trello object."""
