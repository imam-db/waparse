# Dokumentasi waparse

## Peta dokumen

| Dokumen | Isi |
| --- | --- |
| [`../README.md`](../README.md) | Pengenalan dan contoh pemakaian (Inggris lalu Indonesia) |
| [`../CHANGELOG.md`](../CHANGELOG.md) | **Apa** yang berubah, per perubahan; yang terbaru di atas |
| [`adr/`](adr/README.md) | **Kenapa** keputusan besar diambil (bahasa, dependensi, lisensi) |
| [`specs/`](specs/) | Rincian teknis fitur: tujuan, desain, tes, kriteria selesai. Ditulis sebelum implementasi |
| [`roadmap.md`](roadmap.md) | Rencana dan status fitur |
| [`rilis.md`](rilis.md) | Langkah merilis versi baru ke PyPI |
| [`../CLAUDE.md`](../CLAUDE.md) | Aturan kerja untuk asisten AI di repo ini |

## Alur kerja

1. Fitur menengah ke atas: tulis spesifikasi di `specs/`, minta persetujuan, catat di `roadmap.md`.
2. Keputusan yang sulit diubah: tulis ADR baru dari `adr/templat.md`.
3. Implementasi dengan tes: fixture chat rekaan di `tests/fixtures/`, tabel kasus `pytest`, property test `hypothesis`.
4. Sebelum commit: `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`.
5. Setiap commit yang mengubah sesuatu memperbarui `CHANGELOG.md` di commit yang sama.

## Asal aturan

Aturan v0.1 diangkat dari Scrollback (chat.vvizh.com, repo `imam-db/wa-viz`): `src/utils/parser.js` (header, urutan hari/bulan, jam 12 jam, multi-baris, sistem, media, terhapus) dan `src/utils/readExport.js` (deteksi ZIP dari byte awal, pemilihan transkrip). Kasus dari `parser.test.js` dan `readExport.test.js`-nya ikut di `tests/`. Yang baru di waparse: pesan sistem disimpan (bukan dibuang), penanda U+200E iPhone untuk sistem grup, lampiran, pesan diedit, padanan Indonesia, dan baris kosong di dalam pesan dipertahankan.
