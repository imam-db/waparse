"""Parse the text of a WhatsApp chat export.

An export has no header saying which format it uses: that depends on the
phone (Android or iPhone) and on its locale. Everything is inferred from the
lines themselves. Ported from Scrollback's ``src/utils/parser.js``.

>>> msgs = parse("12/05/23 21.15 - Andi: Halo\\nsemua")
>>> msgs[0].author, msgs[0].text, msgs[0].timestamp.isoformat()
('Andi', 'Halo\\nsemua', '2023-05-12T21:15:00')
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

from ._types import DateOrder, ExportFormat, Kind, Message

# Bidi and zero-width marks that iPhone exports sprinkle through every line.
_INVISIBLE = re.compile("[\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
# No-break spaces; iPhone puts U+202F before AM/PM. Folded only in headers and names.
_ODD_SPACES = re.compile("[\u00a0\u202f\u2007\u2009]")

# A timestamped line. iPhone: "[12/05/23 21.15.03] rest", Android: "12/05/23, 21.15 - rest".
# The bracket and the dash are mutually exclusive (conditional group), so a
# continuation line that merely starts with a date is not mistaken for a header.
_HEADER = re.compile(
    r"^(?P<open>\[)?\s*"
    r"(?P<a>\d{1,2})[/.-](?P<b>\d{1,2})[/.-](?P<year>\d{4}|\d{2})"
    r"(?:,\s*|\s+)"
    r"(?P<hour>\d{1,2})(?P<sep>[:.])(?P<minute>\d{2})(?:[:.](?P<second>\d{2}))?"
    r"(?:\s*(?P<ap>[ap])\.?\s?m\.?)?"
    r"\s*(?(open)\]\s*|[-\u2013\u2014]\s?)"
    r"(?P<rest>.*)$",
    re.IGNORECASE,
)

# "Name: body". Names never contain a colon.
_SENDER = re.compile(r"^([^:]{1,120}):\s?(.*)$", re.DOTALL)

# Phrases that turn the "name" slot into a system event. Matched against the
# name part only, never the body, so "I left my keys" stays a message.
_SYSTEM_NAME = re.compile(
    r"\b(?:added|removed|joined|left|created|changed|pinned|deleted|"
    r"turned on|turned off|menambahkan|mengeluarkan|keluar|bergabung|membuat|"
    r"mengubah|menghapus|menyematkan)\b|end-to-end|group link|security code|"
    r"kode keamanan|tautan undangan",
    re.IGNORECASE,
)

_MEDIA = re.compile(
    r"^(?:<media omitted>|<media tidak disertakan>|"
    r"(?:image|video|audio|sticker|document|gif|contact card|photo)\s+omitted|"
    r"(?:gambar|video|audio|stiker|dokumen|gif|kartu kontak|foto)\s+tidak disertakan)\.?$",
    re.IGNORECASE,
)
_ATTACHED_ANDROID = re.compile(r"^(.+?)\s+\((?:file attached|file terlampir)\)$", re.IGNORECASE)
_ATTACHED_IOS = re.compile(r"^<(?:attached|terlampir):\s*(.+?)>$", re.IGNORECASE)
_DELETED = re.compile(
    r"^(?:this message was deleted|you deleted this message|"
    r"pesan ini telah dihapus|anda menghapus pesan ini)\.?$",
    re.IGNORECASE,
)
_EDITED = re.compile(r"\s*<(?:this message was edited|pesan ini diedit)>\s*$", re.IGNORECASE)

_LINE_BREAK = re.compile(r"\r\n|\n|\r")


@dataclass(slots=True)
class _Header:
    a: int
    b: int
    year: int
    hour: int  # 24-hour, or -1 when the 12-hour reading is impossible
    minute: int
    second: int
    bracketed: bool
    separator: str
    meridiem: bool
    rest_raw: str  # remainder of the raw line, invisible marks kept


@dataclass(slots=True)
class _Draft:
    timestamp: datetime
    line: int
    author: str | None
    system: bool
    lines: list[str] = field(default_factory=list)


def _raw_offset(raw: str, clean_index: int) -> int:
    """Index in ``raw`` that follows its ``clean_index``-th visible character."""
    if clean_index == 0:
        return 0
    seen = 0
    for i, ch in enumerate(raw):
        if not _INVISIBLE.match(ch):
            seen += 1
            if seen == clean_index:
                return i + 1
    return len(raw)


def _read_header(raw_line: str) -> _Header | None:
    folded = _ODD_SPACES.sub(" ", raw_line)
    clean = _INVISIBLE.sub("", folded)
    m = _HEADER.match(clean)
    if not m:
        return None
    year = int(m["year"])
    if year < 100:
        year += 2000
    hour = int(m["hour"])
    ap = m["ap"]
    if ap:
        if not 1 <= hour <= 12:
            hour = -1
        elif ap.lower() == "p":
            hour = 12 if hour == 12 else hour + 12
        else:
            hour = 0 if hour == 12 else hour
    # Odd spaces were folded one-for-one, so offsets into ``folded`` hold for ``raw_line``.
    rest_raw = raw_line[_raw_offset(folded, m.start("rest")) :]
    return _Header(
        a=int(m["a"]),
        b=int(m["b"]),
        year=year,
        hour=hour,
        minute=int(m["minute"]),
        second=int(m["second"] or 0),
        bracketed=m["open"] is not None,
        separator=m["sep"],
        meridiem=ap is not None,
        rest_raw=rest_raw,
    )


def _to_datetime(h: _Header, order: DateOrder) -> datetime | None:
    day, month = (h.a, h.b) if order == "DMY" else (h.b, h.a)
    if h.hour < 0:
        return None
    try:
        return datetime(h.year, month, day, h.hour, h.minute, h.second)
    except ValueError:
        return None


def _inversions(headers: list[_Header], order: DateOrder) -> int:
    """Count lines that are invalid or run backwards under ``order``."""
    count = 0
    previous: datetime | None = None
    for h in headers:
        ts = _to_datetime(h, order)
        if ts is None:
            count += 1
            continue
        if previous is not None and ts < previous:
            count += 1
        previous = ts
    return count


def _date_order(
    headers: list[_Header],
) -> tuple[DateOrder, Literal["unambiguous", "chronology", "clock", "default"]]:
    """Decide DMY vs MDY from the whole file, in order of signal strength."""
    day_first = sum(1 for h in headers if h.a > 12)
    month_first = sum(1 for h in headers if h.a <= 12 and h.b > 12)
    if day_first != month_first:
        return ("MDY" if month_first > day_first else "DMY"), "unambiguous"
    dmy, mdy = _inversions(headers, "DMY"), _inversions(headers, "MDY")
    if dmy != mdy:
        return ("MDY" if mdy < dmy else "DMY"), "chronology"
    if any(h.meridiem for h in headers):
        return "MDY", "clock"
    return "DMY", "default"


def _split_lines(text: str) -> list[str]:
    if text.startswith("\ufeff"):
        text = text[1:]
    return _LINE_BREAK.split(text)


def detect_format(text: str) -> ExportFormat | None:
    """Infer the export's platform, date order and clock, or ``None`` if it has no timestamps.

    >>> fmt = detect_format("[5/13/23, 9:15:03\\u202fPM] Andi: Halo")
    >>> fmt.platform, fmt.date_order, fmt.date_order_reason, fmt.clock
    ('ios', 'MDY', 'unambiguous', '12h')
    """
    if not isinstance(text, str):
        raise TypeError(f"detect_format() expects str, got {type(text).__name__}")
    headers = [h for line in _split_lines(text) if (h := _read_header(line))]
    if not headers:
        return None
    order, reason = _date_order(headers)
    bracketed = sum(h.bracketed for h in headers)
    separators = Counter(h.separator for h in headers)
    return ExportFormat(
        platform="ios" if bracketed * 2 > len(headers) else "android",
        date_order=order,
        date_order_reason=reason,
        clock="12h" if any(h.meridiem for h in headers) else "24h",
        time_separator="." if separators["."] > separators[":"] else ":",
        header_lines=len(headers),
    )


def _start(h: _Header, ts: datetime, line_no: int) -> _Draft:
    rest = h.rest_raw
    m = _SENDER.match(rest)
    if not m:
        return _Draft(ts, line_no, None, True, [_INVISIBLE.sub("", rest).strip()])
    name = _INVISIBLE.sub("", _ODD_SPACES.sub(" ", m[1])).strip()
    if not name or _SYSTEM_NAME.search(name):
        return _Draft(ts, line_no, None, True, [_INVISIBLE.sub("", rest).strip()])
    body_raw = m[2]
    body = _INVISIBLE.sub("", body_raw)
    # iPhone writes group events as "Group: \u200eAndi added Budi". The same mark
    # also precedes media and deleted placeholders, which _finish checks first.
    marked = h.bracketed and bool(body_raw) and _INVISIBLE.match(body_raw[0]) is not None
    if marked and not _placeholder(body.strip()):
        return _Draft(ts, line_no, None, True, [body.strip()])
    return _Draft(ts, line_no, name, False, [body])


def _placeholder(first_line: str) -> bool:
    return bool(
        _DELETED.match(first_line)
        or _MEDIA.match(first_line)
        or _ATTACHED_IOS.match(first_line)
        or _ATTACHED_ANDROID.match(first_line)
    )


def _finish(d: _Draft) -> Message:
    text = "\n".join(d.lines).rstrip("\n")
    if d.system:
        return Message(d.timestamp, None, text, "system", line=d.line)
    edited = False
    if m := _EDITED.search(text):
        edited = True
        text = text[: m.start()]
    first = text.split("\n", 1)[0].strip()
    kind: Kind = "message"
    attachment: str | None = None
    if _DELETED.match(first):
        kind = "deleted"
    elif _MEDIA.match(first):
        kind = "media"
    elif m := (_ATTACHED_IOS.match(first) or _ATTACHED_ANDROID.match(first)):
        kind = "media"
        attachment = m[1].strip()
    return Message(d.timestamp, d.author, text, kind, attachment, edited, d.line)


def parse(text: str, *, date_order: Literal["auto", "DMY", "MDY"] = "auto") -> list[Message]:
    """Parse the text of a WhatsApp export into messages, in file order.

    Never raises for any string: text that is not an export gives ``[]``.

    >>> [m.kind for m in parse('''[12/05/23 09.00.00] Trip: \\u200eAndi menambahkan Budi
    ... [12/05/23 09.01.00] Budi: <Media tidak disertakan>
    ... [12/05/23 09.02.00] Andi: Pesan ini telah dihapus''')]
    ['system', 'media', 'deleted']
    """
    if not isinstance(text, str):
        raise TypeError(f"parse() expects str, got {type(text).__name__}")
    if date_order not in ("auto", "DMY", "MDY"):
        raise ValueError(f"date_order must be 'auto', 'DMY' or 'MDY', got {date_order!r}")

    lines = _split_lines(text)
    parsed = [_read_header(line) for line in lines]
    order: DateOrder
    if date_order == "auto":
        headers = [h for h in parsed if h]
        order = _date_order(headers)[0] if headers else "DMY"
    else:
        order = date_order

    out: list[Message] = []
    draft: _Draft | None = None
    for index, (raw, header) in enumerate(zip(lines, parsed, strict=True), start=1):
        ts = _to_datetime(header, order) if header else None
        if header and ts:
            if draft:
                out.append(_finish(draft))
            draft = _start(header, ts, index)
        elif draft:
            # Only the first line of a message is timestamped; the rest belong to it.
            draft.lines.append(_INVISIBLE.sub("", raw))
    if draft:
        out.append(_finish(draft))
    return out
