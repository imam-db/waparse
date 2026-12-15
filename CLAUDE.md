# waparse

Library Python kecil untuk membaca ekspor chat WhatsApp (`.txt` atau `.zip`) menjadi daftar `Message`. Nol dependensi runtime, Python ≥ 3.10. Dirawat best-effort: jaga cakupan tetap kecil. Logikanya diangkat dari parser Scrollback (`../viz-wa/src/utils/parser.js`).

## Perintah

- `uv run pytest` — tes tabel, fixture, property test `hypothesis`, dan doctest di `src/`
- `uv run ruff check` dan `uv run ruff format --check` — lint dan format
- `uv build` — membuat sdist dan wheel di `dist/`
- Rilis: `.github/workflows/release.yml` membangun dan menerbitkan ke PyPI saat tag `vX.Y.Z` di-push
- CI: `.github/workflows/ci.yml` menjalankan lint, tes (Python 3.10–3.13), dan build di setiap push ke `main` dan PR

## Struktur

- `src/waparse/` — `parser.py` (`parse`, `detect_format`, semua regex), `files.py` (`parse_file`, `read_text`, ZIP), `export.py` (`to_dicts`, `to_csv`), `_types.py` (`Message`, `ExportFormat`, `WaParseError`); API publik diekspor dari `__init__.py`
- `tests/fixtures/*.txt` — chat rekaan per varian format, dengan byte asli (U+200E, U+202F); jangan dirapikan
- `docs/specs/` — spesifikasi; `docs/adr/` — keputusan; `docs/roadmap.md` — status

## Aturan

- **Privasi**: semua fixture dan contoh harus rekaan. Jangan pernah commit ekspor chat sungguhan (`chat.txt`, `*.zip`). Library tidak boleh mengirim apa pun ke jaringan.
- **Jangan menambah dependensi runtime** (ADR 0002).
- `parse` tidak pernah melempar untuk string apa pun; teks bukan ekspor → `[]`. Argumen opsi tidak dikenal → `ValueError`.
- Frasa sistem hanya dicocokkan ke bagian nama, tidak ke isi pesan.
- Karakter tak terlihat di kode sumber ditulis sebagai escape `\uXXXX`, bukan karakter asli (ruff RUF001).
- Setiap format atau frasa baru punya fixture/kasus tabel; round trip tulis → baca dijaga property test.
- Mengubah perilaku yang sudah dirilis berarti perubahan versi sesuai SemVer dan dicatat di CHANGELOG.

## Aturan dokumentasi

- Setiap perubahan yang di-commit memperbarui `CHANGELOG.md` di commit yang sama.
- Keputusan yang sulit diubah dicatat sebagai ADR baru di `docs/adr/` (ADR yang diterima tidak diubah; buat yang baru dan tandai yang lama "Digantikan oleh NNNN").
- Fitur menengah ke atas punya spesifikasi di `docs/specs/` sebelum dikerjakan; status di `docs/roadmap.md`.
- Bahasa dokumen: Indonesia, kecuali `README.md` yang dwibahasa (Inggris lalu Indonesia). Pesan error dan docstring kode dalam bahasa Inggris. Peta dokumen: `docs/README.md`.
- Repo: github.com/imam-db/waparse (publik). Rilis lewat tag `vX.Y.Z` (lihat `docs/rilis.md`, ADR 0004); membuat tag rilis hanya setelah pemilik setuju.
- Commit tanpa baris `Co-Authored-By: Claude` (permintaan pemilik).
