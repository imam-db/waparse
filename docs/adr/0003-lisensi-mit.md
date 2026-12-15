# 0003. Lisensi MIT

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

waparse dimaksudkan sebagai library publik yang bebas dipakai siapa saja, termasuk di proyek komersial dan di produk pemilik sendiri (Scrollback). Pemilik ingin beban hukum dan perawatan seminimal mungkin, dan library saudaranya (`indoparse`) sudah memakai MIT.

## Keputusan

Kode dirilis di bawah **lisensi MIT** (`LICENSE`), dicantumkan di `pyproject.toml` sebagai `license = "MIT"`.

## Pilihan lain yang ditimbang

- **Apache-2.0**: ada klausul paten eksplisit, tapi teks lebih panjang dan perlu `NOTICE`; risiko paten untuk parser teks sangat kecil. Ditolak.
- **GPL/LGPL**: mewajibkan turunan ikut terbuka, menghalangi pemakaian di proyek tertutup. Ditolak.
- **Tanpa lisensi**: secara hukum orang lain tidak boleh memakai. Ditolak.

## Akibat

- Siapa pun boleh memakai, mengubah, dan menjual ulang, asal menyertakan pemberitahuan hak cipta dan lisensi.
- Tanpa jaminan apa pun, sejalan dengan perawatan best-effort.
- Konsisten dengan indoparse, sehingga keduanya bisa dipakai bersama tanpa pertimbangan lisensi.
