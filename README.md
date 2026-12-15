# waparse

[![CI](https://github.com/imam-db/waparse/actions/workflows/ci.yml/badge.svg)](https://github.com/imam-db/waparse/actions/workflows/ci.yml)

Parse WhatsApp chat exports (`.txt`, or the `.zip` that holds one) into clean records: timestamp, author, text, and kind. Works with Android and iPhone exports, 12- and 24-hour clocks, and Indonesian-locale exports (`21.15.03`, `<Media tidak disertakan>`) that other parsers trip over. Zero dependencies, Python 3.10+, and your chats never leave your machine.

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

---

## English

### Install

> Not on PyPI yet. Until then: `pip install git+https://github.com/imam-db/waparse`

```bash
pip install waparse
# or
uv add waparse
```

### Examples

```python
from waparse import parse_file, detect_format, to_csv, to_dicts

msgs = parse_file("WhatsApp Chat with Sari.zip")   # .txt, .zip, bytes or a binary file
for m in msgs[:2]:
    print(m.timestamp, m.author, m.kind, m.text)
# 2023-05-12 09:02:00 None system Sari menambahkan Dimas
# 2023-05-12 10:05:00 Sari message Halo semua!

texts = [m for m in msgs if m.kind == "message"]

detect_format(open("_chat.txt", encoding="utf-8").read())
# ExportFormat(platform='ios', date_order='DMY', date_order_reason='unambiguous',
#              clock='24h', time_separator='.', header_lines=1234)

to_csv(msgs, "chat.csv")            # UTF-8 with BOM, opens cleanly in Excel

import pandas as pd                 # optional, not a dependency
df = pd.DataFrame(to_dicts(msgs))
```

Already have the text? `parse(text)` takes a string; a `str` is always treated as content, never as a path.

Each `Message` has:

| Field | Meaning |
| --- | --- |
| `timestamp` | naive `datetime` as written in the export (exports carry no time zone) |
| `author` | sender name, or `None` for system events |
| `text` | message text; multi-line messages keep their line breaks |
| `kind` | `"message"`, `"system"` (joined, left, changed subject, encryption notice), `"media"` (media omitted or attached file), `"deleted"` |
| `attachment` | file name in exports "with media" (`IMG-…jpg (file attached)`, `<attached: …>`), else `None` |
| `edited` | `True` if the message ended with `<This message was edited>`; the marker is removed from `text` |
| `line` | 1-based line number where the message starts |

Messages come back in file order.

### What it handles

- Android (`12/05/23, 21:15 - Name: text`) and iPhone (`[12/05/23, 21:15:03] Name: text`) lines
- 24-hour and 12-hour clocks (`9:15 PM`, `9:15 pm`, `9:15 p.m.`), `:` or `.` as the time separator, optional seconds
- Day-first vs month-first dates, decided from the **whole file**: first a date part above 12, then which reading keeps the chat in chronological order, then the clock style. Override with `parse(text, date_order="MDY")`
- The invisible marks iPhone adds (U+200E, U+202F before AM/PM, and others), multi-line messages, and a ZIP that arrives without its `.zip` extension
- English and Indonesian system messages, media placeholders, deleted and edited messages

### Limitations

- Year-first dates and month names are not supported.
- A contact whose name contains a system word ("left", "added", "keluar", …) is read as a system event.
- Polls, locations, contact cards and calls come through as ordinary messages.
- Only UTF-8 is detected; pass `encoding=` for anything else.

### Maintenance

waparse is maintained on a **best-effort** basis by one person. The scope is kept small on purpose so it rarely needs changes. If your export doesn't parse, open an issue with a few **made-up** lines in the same format (never paste a real chat). The logic comes from [Scrollback](https://chat.vvizh.com), a WhatsApp chat visualiser that runs entirely in the browser.

License: MIT.

---

## Bahasa Indonesia

### Pasang

> Belum ada di PyPI. Sementara itu: `pip install git+https://github.com/imam-db/waparse`

```bash
pip install waparse
# atau
uv add waparse
```

### Contoh

```python
from waparse import parse_file, to_csv

pesan = parse_file("WhatsApp Chat with Sari.zip")   # .txt, .zip, bytes, atau file biner
teks_saja = [p for p in pesan if p.kind == "message"]
to_csv(pesan, "chat.csv")    # UTF-8 dengan BOM, langsung rapi dibuka di Excel
```

Sudah punya teksnya? `parse(teks)` menerima string; `str` selalu dianggap isi, tidak pernah path.

Setiap `Message` berisi `timestamp` (waktu persis seperti di ekspor, tanpa zona waktu), `author` (`None` untuk pesan sistem), `text`, `kind` (`"message"`, `"system"`, `"media"`, `"deleted"`), `attachment` (nama file lampiran), `edited`, dan `line` (nomor baris awal pesan). Urutannya sama dengan urutan di file.

### Yang ditangani

- Format Android dan iPhone, termasuk lokal Indonesia: tanggal tanpa koma, jam bertitik (`21.15.03`)
- Jam 24 dan 12 jam (`PM`, `pm`, `p.m.`), detik opsional
- Urutan hari/bulan ditebak dari seluruh file (bagian > 12, lalu urutan kronologis, lalu gaya jam); bisa dipaksa dengan `date_order="DMY"` atau `"MDY"`
- Karakter tak terlihat dari iPhone (U+200E, U+202F), pesan multi-baris, ZIP tanpa ekstensi `.zip`
- Pesan sistem berbahasa Inggris dan Indonesia (`menambahkan`, `keluar`, `bergabung`, enkripsi end-to-end), `<Media tidak disertakan>`, `gambar tidak disertakan`, `Pesan ini telah dihapus`, `<Pesan ini diedit>`

### Keterbatasan

- Tanggal tahun-dulu dan nama bulan berupa kata belum didukung.
- Kontak yang namanya memuat kata sistem ("keluar", "left", …) terbaca sebagai pesan sistem.
- Polling, lokasi, kartu kontak, dan panggilan terbaca sebagai pesan biasa.
- Hanya UTF-8 yang dikenali otomatis; encoding lain lewat `encoding=`.

### Perawatan

waparse dirawat **sebisanya (best-effort)** oleh satu orang; cakupannya sengaja kecil supaya jarang perlu diubah. Bila ekspor Anda tidak terbaca, buka issue dengan beberapa baris **rekaan** berformat sama (jangan menempelkan chat sungguhan). Logikanya berasal dari [Scrollback](https://chat.vvizh.com), visualisasi chat WhatsApp yang berjalan sepenuhnya di browser.

Lisensi: MIT.
