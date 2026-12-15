# Roadmap waparse

Cakupan sengaja kecil (perawatan best-effort). Fitur baru masuk bila ada permintaan nyata disertai contoh baris rekaan.

| Fitur | Status | Spesifikasi / ADR |
| --- | --- | --- |
| v0.1: `parse`, `parse_file` (.txt/.zip), `detect_format`, `to_dicts`, `to_csv` | Selesai (belum dirilis) | [v0.1](specs/v0.1.md) |
| Repo GitHub privat `imam-db/waparse` | Selesai (2026-12-15) | — |
| CI: lint, tes Python 3.10–3.13, build | Selesai (2026-12-15) | — |
| Repo dibuat publik | Menunggu persetujuan pemilik | — |
| Rilis PyPI lewat Trusted Publishing (seperti indoparse) | Menunggu persetujuan pemilik | — |
| `CONTRIBUTING.md` dan formulir issue (minta contoh baris rekaan) | Rencana | — |
| Port JavaScript/TypeScript (npm), memakai fixture yang sama | Rencana, bila ada permintaan | [0001](adr/0001-python-dulu-port-js-menyusul.md) |
| CLI `python -m waparse chat.zip --csv out.csv` | Ide | — |
| Pesan sistem dan pengganti media dalam bahasa lain (mis. Melayu, Jawa) | Ide, butuh contoh | — |
| Mengenali polling, lokasi, panggilan tak terjawab | Ide | — |
