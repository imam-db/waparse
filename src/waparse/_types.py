"""Public record types and the library's exception."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

Kind = Literal["message", "system", "media", "deleted"]
DateOrder = Literal["DMY", "MDY"]


class WaParseError(ValueError):
    """Raised when a file cannot be read as a WhatsApp export (e.g. a ZIP with no .txt)."""


@dataclass(frozen=True, slots=True)
class Message:
    """One entry of a chat export.

    ``timestamp`` is naive: exports carry no time zone. ``author`` is ``None``
    exactly when ``kind == "system"``. ``line`` is the 1-based line number
    where the entry starts in the export.
    """

    timestamp: datetime
    author: str | None
    text: str
    kind: Kind
    attachment: str | None = None
    edited: bool = False
    line: int = 0


@dataclass(frozen=True, slots=True)
class ExportFormat:
    """What :func:`waparse.detect_format` inferred about an export."""

    platform: Literal["android", "ios"]
    date_order: DateOrder
    date_order_reason: Literal["unambiguous", "chronology", "clock", "default"]
    clock: Literal["12h", "24h"]
    time_separator: Literal[":", "."]
    header_lines: int
