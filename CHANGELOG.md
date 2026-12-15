# Changelog

Semua perubahan penting dicatat di sini. Format mengikuti [Keep a Changelog](https://keepachangelog.com/id-ID/1.1.0/), versi mengikuti [Semantic Versioning](https://semver.org/lang/id/). Yang terbaru di atas.

| Tanggal | Versi / PR | Perubahan | Spesifikasi / ADR |
| --- | --- | --- | --- |
| 2026-12-15 | — | Workflow rilis PyPI (Trusted Publishing), environment `pypi`, `docs/rilis.md` | [0004](docs/adr/0004-rilis-pypi-trusted-publishing.md) |
| 2026-12-15 | — | Repo dibuat publik (CI di repo privat tidak berjalan); CI lulus semua job | — |
| 2026-12-15 | — | CI GitHub Actions: lint, tes Python 3.10–3.13, build | — |
| 2026-12-15 | — | Repo GitHub privat `imam-db/waparse`; status di roadmap | — |
| 2026-12-15 | 0.1.0 | Rilis pertama (tag `v0.1.0`; terbit di PyPI menyusul): `parse`, `parse_file` (.txt/.zip), `detect_format`, `to_dicts`, `to_csv` | [v0.1](docs/specs/v0.1.md), [0001](docs/adr/0001-python-dulu-port-js-menyusul.md), [0002](docs/adr/0002-tanpa-dependensi-runtime.md), [0003](docs/adr/0003-lisensi-mit.md) |

## [0.1.0] - 2026-12-15

Rilis pertama, tag `v0.1.0`. Penerbitan ke PyPI tertunda: job publish ditolak PyPI (`invalid-publisher`, publisher yang cocok tidak ditemukan); job akan dijalankan ulang setelah pending publisher diperiksa.

### Ditambah

- `parse(text, date_order="auto")`: membaca isi ekspor menjadi daftar `Message` (`timestamp`, `author`, `text`, `kind`, `attachment`, `edited`, `line`) sesuai urutan file. Format Android dan iPhone, jam 12/24 jam dengan pemisah `:` atau `.`, detik opsional, `AM`/`pm`/`p.m.`, tanggal dengan `/`, `.`, atau `-`, tahun 2 atau 4 digit.
- Urutan hari/bulan ditebak dari seluruh file (bagian > 12, urutan kronologis, gaya jam, bawaan hari dulu), bisa dipaksa dengan `date_order`.
- Jenis pesan: `system` (tanpa `Nama:`, frasa sistem Inggris/Indonesia di bagian nama, atau penanda U+200E pada pesan sistem grup iPhone), `media` (pengganti media Inggris/Indonesia, lampiran `(file attached)`/`(file terlampir)` dan `<attached: …>`/`<terlampir: …>` dengan nama file di `attachment`), `deleted`; penanda `<This message was edited>`/`<Pesan ini diedit>` menjadi `edited=True`.
- `parse_file(source)`: path, `bytes`, atau file biner; ZIP dikenali dari byte awal (juga tanpa ekstensi `.zip`), transkrip dipilih yang namanya memuat `chat` lalu yang terbesar; `read_text` mengembalikan teks transkripnya. `WaParseError` untuk ZIP tanpa `.txt` atau ZIP rusak.
- `detect_format(text)`: platform, urutan tanggal beserta alasannya, jam, pemisah jam, jumlah baris bercap waktu.
- `to_dicts` (cap waktu ISO 8601, siap untuk pandas) dan `to_csv` (string, path dengan BOM UTF-8 untuk Excel, atau objek file).
- Fixture chat rekaan untuk tiap varian, tes tabel, tes ZIP, property test `hypothesis` (round trip empat format, tidak pernah melempar, invarian), dan doctest. Kasus dari tes parser Scrollback ikut dipindahkan.
- CI GitHub Actions (`.github/workflows/ci.yml`, sama seperti indoparse): `ruff check` dan `ruff format --check`, `pytest` di Python 3.10–3.13, dan `uv build`, di setiap push ke `main` dan PR. Lencana CI di README.
- Workflow rilis (`.github/workflows/release.yml`): saat tag `vX.Y.Z` di-push, cek tag sama dengan versi, lint, tes, build, lalu terbit ke PyPI lewat Trusted Publishing tanpa token ([ADR 0004](docs/adr/0004-rilis-pypi-trusted-publishing.md)). Environment GitHub `pypi` sudah dibuat; langkah rilis dan pengaturan pending publisher di `docs/rilis.md`.
- Dokumentasi: README dwibahasa, spesifikasi v0.1, ADR 0001–0003 (Python dulu, tanpa dependensi, MIT), roadmap, peta dokumen, `CLAUDE.md`.
