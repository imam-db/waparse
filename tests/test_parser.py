from datetime import datetime

import pytest

from waparse import detect_format, parse

# ── Header variants ────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        # Android, Indonesian locale: no comma, dotted time
        ("12/05/23 21.15 - Andi: Halo", datetime(2023, 5, 12, 21, 15)),
        # Android with comma and colon
        ("12/05/23, 21:15 - Andi: Halo", datetime(2023, 5, 12, 21, 15)),
        # four-digit year, dotted date (German-style)
        ("12.05.2023, 21:15 - Andi: Halo", datetime(2023, 5, 12, 21, 15)),
        # dashed date, en dash separator
        ("12-05-2023 21:15 \u2013 Andi: Halo", datetime(2023, 5, 12, 21, 15)),
        # iPhone, Indonesian locale, seconds
        ("[12/05/23 21.15.03] Andi: Halo", datetime(2023, 5, 12, 21, 15, 3)),
        # iPhone, bracketed with comma
        ("[12/05/2023, 21:15:03] Andi: Halo", datetime(2023, 5, 12, 21, 15, 3)),
        # iPhone, 12-hour, narrow no-break space and LRM
        ("\u200e[5/13/23, 9:15:03\u202fPM] Andi: Halo", datetime(2023, 5, 13, 21, 15, 3)),
        # Android, 12-hour variants
        ("5/13/23, 9:15 pm - Andi: Halo", datetime(2023, 5, 13, 21, 15)),
        ("5/13/23, 9:15 p.m. - Andi: Halo", datetime(2023, 5, 13, 21, 15)),
        ("5/13/23, 9:15 AM - Andi: Halo", datetime(2023, 5, 13, 9, 15)),
    ],
)
def test_header_variants(line, expected):
    [msg] = parse(line)
    assert msg.timestamp == expected
    assert msg.author == "Andi"
    assert msg.text == "Halo"
    assert msg.kind == "message"


@pytest.mark.parametrize(
    ("clock", "hour"),
    [("12:30 AM", 0), ("12:30 PM", 12), ("1:30 AM", 1), ("11:30 PM", 23)],
)
def test_twelve_hour_edges(clock, hour):
    [msg] = parse(f"5/13/23, {clock} - Andi: x")
    assert msg.timestamp.hour == hour


def test_meridiem_is_not_swallowed_into_the_name():
    msgs = parse("12/05/2023, 9:05 pm - Alex: Evening\n12/05/2023, 10:15 am - Jordan: Morning")
    assert [m.author for m in msgs] == ["Alex", "Jordan"]
    assert [m.timestamp.hour for m in msgs] == [21, 10]


def test_impossible_twelve_hour_reading_is_a_continuation():
    msgs = parse("5/13/23, 9:15 PM - Andi: Halo\n5/13/23, 13:15 PM - Andi: not a header")
    assert len(msgs) == 1
    assert msgs[0].text == "Halo\n5/13/23, 13:15 PM - Andi: not a header"


# ── Date order ─────────────────────────────────────────────────────────────


def test_date_order_from_unambiguous_day(fixture_text):
    fmt = detect_format(fixture_text("ios_12h_en"))
    assert fmt is not None
    assert (fmt.date_order, fmt.date_order_reason) == ("MDY", "unambiguous")


def test_date_order_from_chronology(fixture_text):
    text = fixture_text("ambiguous_dates")
    fmt = detect_format(text)
    assert fmt is not None
    assert (fmt.date_order, fmt.date_order_reason) == ("DMY", "chronology")
    assert [m.timestamp.date().isoformat() for m in parse(text)] == [
        "2023-03-05",
        "2023-04-04",
        "2023-05-03",
    ]


def test_date_order_from_clock():
    fmt = detect_format("5/6/23, 9:15 PM - Andi: x")
    assert fmt is not None
    assert (fmt.date_order, fmt.date_order_reason) == ("MDY", "clock")


def test_date_order_default():
    fmt = detect_format("5/6/23 21.15 - Andi: x")
    assert fmt is not None
    assert (fmt.date_order, fmt.date_order_reason) == ("DMY", "default")


def test_date_order_override():
    [msg] = parse("5/6/23 21.15 - Andi: x", date_order="MDY")
    assert msg.timestamp.date().isoformat() == "2023-05-06"


def test_impossible_date_becomes_continuation():
    msgs = parse("28/02/23 10.00 - Andi: a\n31/02/23 10.01 - Andi: b")
    assert len(msgs) == 1
    assert msgs[0].text == "a\n31/02/23 10.01 - Andi: b"


# ── detect_format ──────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("name", "platform", "clock", "sep"),
    [
        ("android_24h_id", "android", "24h", "."),
        ("android_12h_en", "android", "12h", ":"),
        ("ios_24h_id", "ios", "24h", "."),
        ("ios_12h_en", "ios", "12h", ":"),
    ],
)
def test_detect_format(fixture_text, name, platform, clock, sep):
    fmt = detect_format(fixture_text(name))
    assert fmt is not None
    assert (fmt.platform, fmt.clock, fmt.time_separator) == (platform, clock, sep)


def test_detect_format_none_for_non_export(fixture_text):
    assert detect_format(fixture_text("not_an_export")) is None
    assert detect_format("") is None


# ── Multi-line, kinds ──────────────────────────────────────────────────────


def test_multiline_keeps_blank_lines_inside_and_drops_trailing(fixture_text):
    msgs = parse(fixture_text("android_24h_id"))
    shopping = next(m for m in msgs if m.text.startswith("Daftar"))
    assert shopping.text == "Daftar belanja:\n- gula 2 kg\n- kopi\n\njangan lupa ya"
    assert shopping.line == 5


def test_continuation_before_first_header_is_dropped():
    msgs = parse("stray line\n12/05/23 10.00 - Andi: Halo")
    assert [(m.text, m.line) for m in msgs] == [("Halo", 2)]


def test_android_indonesian_kinds(fixture_text):
    msgs = parse(fixture_text("android_24h_id"))
    assert [m.kind for m in msgs] == [
        "system",
        "system",
        "system",
        "message",
        "message",
        "media",
        "deleted",
        "message",
        "message",
        "system",
    ]
    assert all((m.author is None) == (m.kind == "system") for m in msgs)
    # "keluar" in a message body is not a system event
    assert msgs[8].text == "aku keluar dulu, nanti balik lagi"
    assert msgs[9].text == "Dimas keluar"


def test_system_phrase_only_matches_the_name(fixture_text):
    msgs = parse(fixture_text("android_12h_en"))
    assert msgs[2].kind == "message"
    assert msgs[2].text == "I left my keys at home"
    # A colon inside the subject does not split it into a fake author.
    assert msgs[5].kind == "system"
    assert msgs[5].text == 'Jordan changed the subject from "Trip" to "Trip: Bali"'


def test_ios_lrm_marks_system_but_not_placeholders(fixture_text):
    msgs = parse(fixture_text("ios_24h_id"))
    assert [m.kind for m in msgs] == [
        "system",
        "system",
        "message",
        "media",
        "media",
        "deleted",
        "message",
    ]
    assert msgs[1].text == "Sari menambahkan Dimas"
    assert msgs[4].attachment == "00000012-PHOTO-2023-05-12-21-17-00.jpg"
    assert msgs[6].text == "Pagi!\ndua baris"
    assert "\u200e" not in "".join(m.text for m in msgs)


def test_lrm_in_android_body_is_not_system():
    [msg] = parse("12/05/23 10.00 - Andi: \u200eHalo")
    assert (msg.kind, msg.author, msg.text) == ("message", "Andi", "Halo")


@pytest.mark.parametrize(
    "body",
    [
        "<Media omitted>",
        "<Media tidak disertakan>",
        "image omitted",
        "GIF omitted",
        "Contact card omitted",
        "gambar tidak disertakan",
        "stiker tidak disertakan",
        "dokumen tidak disertakan",
        "kartu kontak tidak disertakan",
    ],
)
def test_media_placeholders(body):
    [msg] = parse(f"12/05/23 10.00 - Andi: {body}")
    assert msg.kind == "media"
    assert msg.attachment is None
    assert msg.text == body


@pytest.mark.parametrize(
    ("body", "attachment"),
    [
        ("IMG-20230512-WA0001.jpg (file attached)", "IMG-20230512-WA0001.jpg"),
        ("DOC-20230512-WA0003.pdf (file terlampir)", "DOC-20230512-WA0003.pdf"),
        (
            "<attached: 00000013-PHOTO-2023-05-13-12-31-00.jpg>",
            "00000013-PHOTO-2023-05-13-12-31-00.jpg",
        ),
        (
            "<terlampir: 00000014-AUDIO-2023-05-13-12-31-00.opus>",
            "00000014-AUDIO-2023-05-13-12-31-00.opus",
        ),
    ],
)
def test_attachments(body, attachment):
    [msg] = parse(f"12/05/23 10.00 - Andi: {body}")
    assert (msg.kind, msg.attachment) == ("media", attachment)


def test_attachment_caption_stays_in_text(fixture_text):
    msgs = parse(fixture_text("android_with_media"))
    assert msgs[0].text == "IMG-20230512-WA0001.jpg (file terlampir)\nFoto pantai kemarin"
    assert [m.kind for m in msgs] == ["media", "media", "message"]


@pytest.mark.parametrize(
    "body",
    [
        "This message was deleted",
        "You deleted this message",
        "Pesan ini telah dihapus",
        "Anda menghapus pesan ini.",
    ],
)
def test_deleted(body):
    [msg] = parse(f"12/05/23 10.00 - Andi: {body}")
    assert msg.kind == "deleted"


@pytest.mark.parametrize("marker", ["<This message was edited>", "<Pesan ini diedit>"])
def test_edited(marker):
    [msg] = parse(f"12/05/23 10.00 - Andi: Rapat jam 7 {marker}")
    assert msg.edited is True
    assert msg.text == "Rapat jam 7"


def test_edited_multiline():
    [msg] = parse("12/05/23 10.00 - Andi: baris satu\nbaris dua <This message was edited>")
    assert msg.edited is True
    assert msg.text == "baris satu\nbaris dua"


def test_emoji_survive():
    [msg] = parse("[12/05/23 10.05.00] Dewi 🌸: 👨\u200d👩\u200d👧 dan 👍🏽 🇮🇩")
    assert msg.author == "Dewi 🌸"
    assert msg.text == "👨\u200d👩\u200d👧 dan 👍🏽 🇮🇩"


def test_phone_number_author_and_odd_spaces():
    [msg] = parse("\u200e[12/05/23 10.05.00] \u202a+62\u00a0812-3456-7890\u202c: Halo")
    assert msg.author == "+62 812-3456-7890"


# ── Robustness ─────────────────────────────────────────────────────────────


@pytest.mark.parametrize("text", ["", "\n\n", "Dear diary,\nnothing here"])
def test_non_exports_give_nothing(text):
    assert parse(text) == []


def test_line_endings_and_bom():
    text = "\ufeff12/05/23 10.00 - Andi: a\r\nlanjut\r12/05/23 10.01 - Budi: b\n"
    msgs = parse(text)
    assert [(m.author, m.text, m.line) for m in msgs] == [
        ("Andi", "a\nlanjut", 1),
        ("Budi", "b", 3),
    ]


def test_file_order_is_kept():
    msgs = parse("13/05/23 10.00 - Andi: later\n12/05/23 10.00 - Budi: earlier")
    assert [m.text for m in msgs] == ["later", "earlier"]


def test_bad_arguments():
    with pytest.raises(TypeError):
        parse(b"bytes")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        parse("", date_order="YMD")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        detect_format(None)  # type: ignore[arg-type]
