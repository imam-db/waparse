# 0001. Python dulu, port JavaScript/TypeScript menyusul

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

Parser asalnya ada di Scrollback (chat.vvizh.com) dan ditulis dalam JavaScript, berjalan di browser. Library saudara, `indoparse`, ditulis dalam Python. Pemilik proyek merawat sendiri secara best-effort, jadi setiap bahasa tambahan berarti beban perawatan ganda (dua paket, dua registry, dua set rilis). Pengguna yang paling mungkin ingin menganalisis ekspor chat secara terprogram adalah analis data, yang umumnya memakai Python dan pandas.

## Keputusan

v0.1 hanya dirilis sebagai **paket Python** (`waparse` di PyPI), dengan konvensi yang sama seperti `indoparse` (`src/`, `uv`, `ruff`, `pytest` + `hypothesis`). Port JavaScript/TypeScript dicatat di `docs/roadmap.md` dan baru dikerjakan bila ada permintaan nyata. Bila port dibuat, fixture `tests/fixtures/*.txt` dipakai bersama sebagai acuan perilaku.

## Pilihan lain yang ditimbang

- **Python dan JS/TS sekaligus**: menjangkau dua ekosistem, tapi beban rilis dan tes dua kali lipat sejak hari pertama. Ditolak untuk v0.1.
- **JS/TS saja** (mengemas kode Scrollback apa adanya): paling cepat, tapi tidak melayani analis data, dan Scrollback sendiri tidak membutuhkan paket npm. Ditolak.

## Akibat

- Scrollback tetap memakai parsernya sendiri; perbaikan di salah satu sisi perlu disalin manual ke sisi lain. Fixture bersama memudahkan pengecekan.
- Nama `waparse` di npm belum dipesan; dicek ulang saat port dimulai.
