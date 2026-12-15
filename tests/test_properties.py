"""Property tests: write random chats in every format, read them back."""

from collections.abc import Callable
from datetime import datetime, timedelta

from hypothesis import given
from hypothesis import strategies as st

from waparse import parse
from waparse.parser import _placeholder

AUTHORS = ["Andi", "Sari Dewi", "Alex", "+62 812-3456-7890", "Dewi 🌸", "J. Doe"]

# Body text: no line breaks, no invisible marks, nothing that starts a header
# ("[" or a date with "/") or an edited marker ("<").
_ALPHABET = st.characters(
    codec="utf-8",
    categories=["L", "N", "P", "S", "Zs"],
    exclude_characters="\r\n\u0085\u2028\u2029[/<\u00a0\u202f\u2007\u2009",
)
_line = st.text(_ALPHABET, max_size=40)
_body = st.lists(_line, min_size=1, max_size=4).filter(
    lambda ls: ls[-1].strip() != "" and not _placeholder(ls[0].strip())
)


def _h12(ts: datetime) -> tuple[int, str]:
    return (ts.hour % 12 or 12), ("AM" if ts.hour < 12 else "PM")


def android_id(ts: datetime) -> str:
    return f"{ts:%d/%m/%y} {ts:%H.%M} - "


def android_en(ts: datetime) -> str:
    h, ap = _h12(ts)
    return f"{ts.month}/{ts.day}/{ts:%y}, {h}:{ts:%M} {ap.lower()} - "


def ios_id(ts: datetime) -> str:
    return f"[{ts:%d/%m/%y} {ts:%H.%M.%S}] "


def ios_en(ts: datetime) -> str:
    h, ap = _h12(ts)
    return f"\u200e[{ts.month}/{ts.day}/{ts:%y}, {h}:{ts:%M:%S}\u202f{ap}] "


FORMATS: list[tuple[Callable[[datetime], str], bool]] = [
    (android_id, False),
    (android_en, False),
    (ios_id, True),
    (ios_en, True),
]


@st.composite
def chats(draw):
    start = draw(st.datetimes(min_value=datetime(2000, 1, 1), max_value=datetime(2090, 1, 1)))
    n = draw(st.integers(min_value=1, max_value=12))
    gaps = draw(st.lists(st.integers(min_value=1, max_value=10**7), min_size=n, max_size=n))
    out, ts = [], start
    for gap in gaps:
        ts = ts + timedelta(seconds=gap)
        out.append((ts, draw(st.sampled_from(AUTHORS)), draw(_body)))
    return out


@given(chats(), st.sampled_from(FORMATS))
def test_round_trip(chat, fmt):
    render, has_seconds = fmt
    text = "\n".join(render(ts) + f"{author}: " + "\n".join(body) for ts, author, body in chat)
    msgs = parse(text)
    assert len(msgs) == len(chat)
    for msg, (ts, author, body) in zip(msgs, chat, strict=True):
        expected_ts = (
            ts.replace(microsecond=0) if has_seconds else ts.replace(second=0, microsecond=0)
        )
        assert msg.timestamp == expected_ts
        assert msg.author == author
        assert msg.text == "\n".join(body)
        assert msg.kind == "message"


@given(st.text())
def test_parse_never_raises(text):
    parse(text)


_header_ish = st.sampled_from(
    [
        "12/05/23 10.00 - Andi: ",
        "[12/05/23 10.00.00] ",
        "\u200e[5/13/23, 9:15:03\u202fPM] Trip: \u200e",
        "5/13/23, 9:15 pm - ",
        "31/02/23 10.00 - Budi: ",
        "",
    ]
)


@given(st.lists(st.tuples(_header_ish, st.text(max_size=30)), max_size=10))
def test_invariants(parts):
    msgs = parse("\n".join(h + t for h, t in parts))
    lines = [m.line for m in msgs]
    assert lines == sorted(set(lines))
    for m in msgs:
        assert (m.author is None) == (m.kind == "system")
        assert (m.attachment is not None) <= (m.kind == "media")
