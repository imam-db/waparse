import io
import zipfile

import pytest

from waparse import WaParseError, parse, parse_file, read_text
from waparse.files import is_zip

from .conftest import FIXTURES


def make_zip(files: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, text in files.items():
            zf.writestr(name, text)
    return buf.getvalue()


CHAT = (FIXTURES / "android_24h_id.txt").read_text(encoding="utf-8")


def test_txt_path_and_str_path():
    path = FIXTURES / "android_24h_id.txt"
    assert parse_file(path) == parse(CHAT)
    assert parse_file(str(path)) == parse(CHAT)


def test_zip_without_extension(tmp_path):
    # Android can hand over the archive with no .zip extension.
    target = tmp_path / "WhatsApp Chat"
    target.write_bytes(make_zip({"WhatsApp Chat with Sari.txt": CHAT}))
    assert parse_file(target) == parse(CHAT)


def test_zip_bytes_and_file_object():
    data = make_zip({"_chat.txt": CHAT, "00000012-PHOTO.jpg": "not really a photo"})
    assert parse_file(data) == parse(CHAT)
    assert parse_file(io.BytesIO(data)) == parse(CHAT)


def test_zip_prefers_chat_transcript_then_largest():
    data = make_zip(
        {
            "notes.txt": "x" * 5000,
            "small_chat.txt": "12/05/23 10.00 - Andi: kecil",
            "_chat.txt": CHAT,
        }
    )
    assert parse_file(data) == parse(CHAT)


def test_zip_ignores_macos_metadata():
    data = make_zip({"__MACOSX/._chat.txt": "junk" * 1000, "_chat.txt": CHAT})
    assert parse_file(data) == parse(CHAT)


def test_zip_without_transcript():
    with pytest.raises(WaParseError, match=r"no \.txt"):
        parse_file(make_zip({"photo.jpg": "x"}))


def test_broken_zip():
    with pytest.raises(WaParseError):
        parse_file(b"PK\x03\x04 truncated")


def test_utf8_bom_is_dropped():
    assert read_text(b"\xef\xbb\xbf12/05/23 10.00 - Andi: a").startswith("12/")


def test_text_file_object_is_passed_through():
    assert parse_file(io.StringIO(CHAT)) == parse(CHAT)


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        parse_file(FIXTURES / "does-not-exist.txt")


def test_unsupported_source():
    with pytest.raises(TypeError):
        parse_file(42)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (b"PK\x03\x04", True),
        (b"PK\x05\x06", True),
        (b"PK\x07\x08", True),
        (b"PK", False),
        (b"[12/05/23", False),
        (b"", False),
    ],
)
def test_is_zip(data, expected):
    assert is_zip(data) is expected
