"""The one error type for bad input (PL-09): it names the file and the key."""

from __future__ import annotations


class InputError(Exception):
    """An input file is invalid. Prints as ``<path>: <key>: <message>``."""

    def __init__(self, path: str, key: str, message: str) -> None:
        super().__init__(f"{path}: {key}: {message}")
        self.path = path
        self.key = key
        self.message = message
