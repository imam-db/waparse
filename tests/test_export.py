import csv
import io

from waparse import parse, to_csv, to_dicts

from .conftest import FIXTURES

MSGS = parse((FIXTURES / "android_24h_id.txt").read_text(encoding="utf-8"))
COLUMNS = ["timestamp", "author", "kind", "text", "attachment", "edited", "line"]


def test_to_dicts():
    rows = to_dicts(MSGS)
    assert len(rows) == len(MSGS)
    assert list(rows[0]) == COLUMNS
    assert rows[3] == {
        "timestamp": "2023-05-12T10:05:00",
        "author": "Sari",
        "kind": "message",
        "text": "Halo semua!",
        "attachment": None,
        "edited": False,
        "line": 4,
    }


def test_to_csv_string_round_trips_multiline_text():
    out = to_csv(MSGS)
    assert out is not None
    rows = list(csv.DictReader(io.StringIO(out)))
    assert list(rows[0]) == COLUMNS
    assert [r["text"] for r in rows] == [m.text for m in MSGS]
    assert rows[0]["author"] == ""


def test_to_csv_path_writes_bom(tmp_path):
    target = tmp_path / "chat.csv"
    assert to_csv(MSGS, target) is None
    raw = target.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    assert len(rows) == len(MSGS)


def test_to_csv_file_object_has_no_bom():
    buf = io.StringIO()
    assert to_csv(MSGS, buf) is None
    assert buf.getvalue().startswith("timestamp,author")


def test_empty():
    assert to_dicts([]) == []
    assert to_csv([]) == "timestamp,author,kind,text,attachment,edited,line\r\n"
