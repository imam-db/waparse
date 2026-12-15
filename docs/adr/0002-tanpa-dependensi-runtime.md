# 0002. Tanpa dependensi runtime (tidak memakai indoparse)

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

`indoparse` milik pemilik yang sama sudah bisa membaca tanggal Indonesia, sehingga sempat ditimbang untuk dipakai. Namun cap waktu di ekspor WhatsApp selalu berupa angka (`12/05/23 21.15`); kesulitannya ada pada menebak urutan hari/bulan dari seluruh file dan jam 12 jam, bukan pada nama bulan. Membaca ZIP, CSV, dan tanggal sudah tersedia di pustaka standar Python.

## Keputusan

waparse **tidak punya dependensi runtime** (`dependencies = []`). Semua memakai pustaka standar: `re`, `datetime`, `zipfile`, `csv`. Integrasi dengan pandas cukup lewat `to_dicts`, tanpa mengimpor pandas. Dependensi pengembangan (`pytest`, `hypothesis`, `ruff`) hanya di grup `dev`.

## Pilihan lain yang ditimbang

- **Bergantung pada indoparse**: berbagi kode tanggal, tapi fungsi yang dibutuhkan hampir tidak ada di sana, dan dua jadwal rilis jadi terikat. Ditolak.
- **Dependensi opsional pandas** (`waparse[pandas]` dengan `to_dataframe`): nyaman, tapi menambah permukaan API dan tes. Ditunda; `to_dicts` sudah cukup.

## Akibat

- Pemasangan ringan dan tidak bentrok dengan versi paket lain.
- Menambah dependensi runtime nanti butuh ADR baru yang menggantikan ini.
