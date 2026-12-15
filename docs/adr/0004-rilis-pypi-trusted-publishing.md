# 0004. Rilis ke PyPI lewat Trusted Publishing

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

waparse diterbitkan di PyPI. Rilis harus bisa diulang dengan mudah oleh satu orang, aman, dan tidak bergantung pada laptop tertentu. Di laptop pemilik tidak ada token PyPI, dan token yang disimpan (di laptop atau sebagai secret GitHub) bisa bocor dan harus dirotasi.

## Keputusan

- Rilis berjalan di GitHub Actions (`.github/workflows/release.yml`) saat tag `vX.Y.Z` di-push.
- Workflow memeriksa tag sama dengan `version` di `pyproject.toml`, menjalankan lint dan tes, membangun sdist dan wheel, lalu menerbitkannya dengan `uv publish --trusted-publishing always`.
- Otentikasi ke PyPI memakai **Trusted Publishing (OIDC)**: PyPI hanya menerima unggahan dari workflow `release.yml` di repo `imam-db/waparse` dengan environment GitHub `pypi`. Tidak ada token API yang dibuat atau disimpan.
- Membuat tag rilis hanya dilakukan setelah pemilik setuju.

## Pilihan lain yang ditimbang

- **Token API PyPI di laptop** (`uv publish` lokal): cepat, tapi token tersimpan di mesin dan rilis bergantung pada laptop itu. Ditolak.
- **Token API sebagai secret GitHub**: tidak bergantung laptop, tapi tetap ada rahasia berumur panjang yang bisa bocor. Ditolak.
- **`pypa/gh-action-pypi-publish`**: action resmi PyPA dan juga mendukung Trusted Publishing; ditolak hanya supaya seluruh alur memakai satu alat (`uv`). Bisa dipakai bila `uv publish` bermasalah.

## Akibat

- Rilis cukup dengan menaikkan versi, memperbarui CHANGELOG, lalu push tag (lihat `docs/rilis.md`).
- Bila nama repo, nama workflow, atau nama environment berubah, publisher di PyPI harus diperbarui, kalau tidak rilis gagal.
- Versi yang sudah terbit di PyPI tidak bisa ditimpa; kesalahan diperbaiki dengan versi baru (atau *yank*).
