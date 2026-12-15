# Merilis versi baru

Rilis diterbitkan otomatis oleh `.github/workflows/release.yml` saat tag `vX.Y.Z` di-push ([ADR 0004](adr/0004-rilis-pypi-trusted-publishing.md)).

## Langkah

1. Pastikan `main` bersih dan CI hijau.
2. Naikkan `version` di `pyproject.toml` dan `__version__` di `src/waparse/__init__.py` sesuai [SemVer](https://semver.org/lang/id/):
   - patch (`0.1.1`): perbaikan bug tanpa mengubah perilaku yang benar;
   - minor (`0.2.0`): fungsi atau opsi baru; selama `0.x`, perubahan perilaku juga di sini dan dicatat jelas;
   - mayor (`1.0.0`): saat API dianggap stabil.
3. Jalankan `uv lock`, lalu di `CHANGELOG.md` ubah bagian "Belum dirilis" menjadi `## [X.Y.Z] - YYYY-MM-DD` dan tambahkan barisnya di tabel ringkasan.
4. Commit (`release: vX.Y.Z`) dan push ke `main`.
5. Buat dan push tag:

   ```bash
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   ```
6. Pantau workflow Release di tab Actions. Setelah selesai, cek https://pypi.org/project/waparse/ dan buat GitHub Release dari tag itu (`gh release create vX.Y.Z --notes-file ...`).

## Bila gagal

- **Job publish gagal tapi build lulus**: setelah penyebabnya diperbaiki, jalankan ulang job yang gagal saja (`gh run rerun <id> --failed`); tag tidak perlu dibuat ulang.

- **Tag tidak sama dengan versi**: hapus tag (`git push --delete origin vX.Y.Z`, `git tag -d vX.Y.Z`), perbaiki versi, ulangi.
- **Ditolak PyPI (Trusted Publishing)**: periksa publisher di https://pypi.org/manage/project/waparse/settings/publishing/: owner `imam-db`, repo `waparse`, workflow `release.yml`, environment `pypi`.
- **Versi yang salah sudah terbit**: versi di PyPI tidak bisa ditimpa. Terbitkan versi patch baru, dan *yank* versi yang salah di PyPI bila perlu.

## Pengaturan awal (sekali saja)

- [x] Environment GitHub `pypi` di repo (Settings → Environments), dibuat 2026-12-15.
- [ ] **Pending publisher di PyPI** (ditambahkan 2026-12-15, tapi rilis 0.1.0 ditolak `invalid-publisher`: periksa ulang), dilakukan pemilik sendiri di https://pypi.org/manage/account/publishing/ (bagian "Add a new pending publisher" → GitHub), dengan nilai persis:
  - PyPI Project Name: `waparse`
  - Owner: `imam-db`
  - Repository name: `waparse`
  - Workflow name: `release.yml`
  - Environment name: `pypi`

  Nilai yang tidak persis sama membuat job publish ditolak (kejadian di rilis pertama indoparse). Setelah rilis pertama berhasil, pending publisher otomatis menjadi publisher tetap proyek.
