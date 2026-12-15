"""Turn messages into plain dicts or CSV."""

from __future__ import annotations

import csv
import io
import os
from collections.abc import Iterable
from typing import TextIO

from ._types import Message

FIELDS = ("timestamp", "author", "kind", "text", "attachment", "edited", "line")


def to_dicts(messages: Iterable[Message]) -> list[dict[str, object]]:
    """One dict per message, with an ISO 8601 ``timestamp``; ready for ``pandas.DataFrame``.

    >>> from waparse import parse
    >>> to_dicts(parse("12/05/23 21.15 - Andi: Halo"))
    [{'timestamp': '2023-05-12T21:15:00', 'author': 'Andi', 'kind': 'message', 'text': 'Halo', \
'attachment': None, 'edited': False, 'line': 1}]
    """
    return [
        {
            "timestamp": m.timestamp.isoformat(),
            "author": m.author,
            "kind": m.kind,
            "text": m.text,
            "attachment": m.attachment,
            "edited": m.edited,
            "line": m.line,
        }
        for m in messages
    ]


def _write(messages: Iterable[Message], fh: TextIO) -> None:
    writer = csv.DictWriter(fh, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(to_dicts(messages))


def to_csv(
    messages: Iterable[Message], file: str | os.PathLike[str] | TextIO | None = None
) -> str | None:
    """Write messages as CSV.

    Without ``file``, return the CSV as a string. With a path, write UTF-8 with
    a byte-order mark (so Excel shows emoji and accents correctly) and return
    ``None``. With a text file object, write to it as-is and return ``None``.
    """
    if file is None:
        buf = io.StringIO()
        _write(messages, buf)
        return buf.getvalue()
    if isinstance(file, (str, os.PathLike)):
        with open(file, "w", encoding="utf-8-sig", newline="") as fh:
            _write(messages, fh)
        return None
    _write(messages, file)
    return None
