# Roadmap waparse

Cakupan sengaja kecil (perawatan best-effort). Fitur baru masuk bila ada permintaan nyata disertai contoh baris rekaan.

| Fitur | Status | Spesifikasi / ADR |
| --- | --- | --- |
| v0.1: `parse`, `parse_file` (.txt/.zip), `detect_format`, `to_dicts`, `to_csv` | Selesai, rilis 0.1.0 | [v0.1](specs/v0.1.md) |
| Repo GitHub `imam-db/waparse` (publik) | Selesai (2026-12-15) | — |
| CI: lint, tes Python 3.10–3.13, build | Selesai (2026-12-15), lulus | — |
| Workflow rilis PyPI (Trusted Publishing, seperti indoparse) | Selesai (2026-12-15) | [0004](adr/0004-rilis-pypi-trusted-publishing.md), [rilis](rilis.md) |
| Pending publisher di PyPI | Ditambahkan pemilik, tapi ditolak PyPI saat publish; perlu diperiksa | [rilis](rilis.md) |
| Rilis 0.1.0 ke PyPI (tag `v0.1.0` sudah ada) | Tertunda: job publish gagal `invalid-publisher` | — |
| `CONTRIBUTING.md` dan formulir issue (minta contoh baris rekaan) | Rencana | — |
| Port JavaScript/TypeScript (npm), memakai fixture yang sama | Rencana, bila ada permintaan | [0001](adr/0001-python-dulu-port-js-menyusul.md) |
| CLI `python -m waparse chat.zip --csv out.csv` | Ide | — |
| Pesan sistem dan pengganti media dalam bahasa lain (mis. Melayu, Jawa) | Ide, butuh contoh | — |
| Mengenali polling, lokasi, panggilan tak terjawab | Ide | — |
