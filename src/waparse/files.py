"""Read an export from disk, bytes or a file object, unpacking a ZIP when needed.

Ported from Scrollback's ``src/utils/readExport.js``: a ZIP is recognised by
its first bytes, not its name, because Android can deliver the archive with
no ``.zip`` extension.
"""

from __future__ import annotations

import io
import os
import zipfile
from typing import BinaryIO, Literal

from ._types import Message, WaParseError
from .parser import parse

_ZIP_SIGNATURES = (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")

Source = str | os.PathLike[str] | bytes | bytearray | memoryview | BinaryIO


def is_zip(data: bytes) -> bool:
    """True when ``data`` starts with a ZIP signature.

    >>> is_zip(b"PK\\x03\\x04rest"), is_zip(b"[12/05/23")
    (True, False)
    """
    return data[:4] in _ZIP_SIGNATURES


def _pick_transcript(archive: zipfile.ZipFile) -> zipfile.ZipInfo | None:
    texts = [
        info
        for info in archive.infolist()
        if not info.is_dir()
        and info.filename.lower().endswith(".txt")
        and not info.filename.startswith("__MACOSX/")
    ]
    if not texts:
        return None
    # Prefer WhatsApp's "_chat.txt" / "WhatsApp Chat with X.txt", then the largest.
    texts.sort(key=lambda i: ("chat" not in i.filename.lower(), -i.file_size, i.filename))
    return texts[0]


def read_text(source: Source, *, encoding: str = "utf-8") -> str:
    """Return the export's transcript as text, from a ``.txt`` or a ``.zip``."""
    if isinstance(source, (str, os.PathLike)):
        with open(source, "rb") as fh:
            data = fh.read()
    elif isinstance(source, (bytes, bytearray, memoryview)):
        data = bytes(source)
    elif hasattr(source, "read"):
        data = source.read()
        if isinstance(data, str):
            return data
    else:
        raise TypeError(f"cannot read an export from {type(source).__name__}")

    if is_zip(data):
        try:
            archive = zipfile.ZipFile(io.BytesIO(data))
        except zipfile.BadZipFile as exc:
            raise WaParseError(f"not a readable ZIP archive: {exc}") from exc
        with archive:
            info = _pick_transcript(archive)
            if info is None:
                raise WaParseError("the ZIP archive has no .txt transcript inside it")
            data = archive.read(info)
    return data.decode("utf-8-sig" if encoding.lower().replace("_", "-") == "utf-8" else encoding)


def parse_file(
    source: Source,
    *,
    date_order: Literal["auto", "DMY", "MDY"] = "auto",
    encoding: str = "utf-8",
) -> list[Message]:
    """Parse a WhatsApp export from a path, bytes or binary file: ``.txt`` or ``.zip``."""
    return parse(read_text(source, encoding=encoding), date_order=date_order)
