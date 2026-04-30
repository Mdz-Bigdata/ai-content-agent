"""Simple in-memory history store for generated content."""

from __future__ import annotations


class Memory:
    """Keep generated records during one agent run."""

    def __init__(self) -> None:
        self.history: list[dict[str, str]] = []

    def add(self, item: dict[str, str]) -> None:
        """Append one generated content item to memory."""
        self.history.append(item.copy())

    def all(self) -> list[dict[str, str]]:
        """Return a copy of all remembered content items."""
        return [item.copy() for item in self.history]
