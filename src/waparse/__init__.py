"""Parse WhatsApp chat exports (.txt or .zip) into clean records.

>>> from waparse import parse
>>> [(m.author, m.text) for m in parse("[12/05/23 21.15.03] Andi: Halo")]
[('Andi', 'Halo')]
"""

from ._types import ExportFormat, Message, WaParseError
from .export import to_csv, to_dicts
from .files import parse_file, read_text
from .parser import detect_format, parse

__all__ = [
    "ExportFormat",
    "Message",
    "WaParseError",
    "detect_format",
    "parse",
    "parse_file",
    "read_text",
    "to_csv",
    "to_dicts",
]

__version__ = "0.1.0"
