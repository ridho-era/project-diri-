# Integrasi Logo Resmi DIRI+

Logo resmi diambil dari aset yang disediakan pemilik proyek dan dipasang pada kerangka template bersama. Karena halaman publik, akun, Guru BK, Siswa, dan Admin memakai base template masing-masing, pemasangan dilakukan di titik kerangka tersebut agar mencakup seluruh halaman turunan.

## Aset

- `static/images/diri-plus-logo-horizontal.webp`: logo utama untuk navbar publik, halaman akun, dan footer publik.
- `static/images/diri-plus-logo-horizontal-light.webp`: variasi kontras untuk sidebar gelap Guru BK, Siswa, dan Admin.
- `static/images/diri-plus-logo-full.webp`: versi susunan vertikal untuk kebutuhan dokumen/halaman khusus.
- `static/images/diri-plus-symbol.webp`: simbol tanpa wordmark untuk penanda topbar/footer.
- `static/images/diri-plus-favicon.png`: favicon browser.

## Template yang menggunakan identitas

- `templates/base.html` dan partial navbar/footer: seluruh halaman publik dan halaman yang mewarisi base publik.
- `templates/accounts/auth_base.html`: login, persetujuan, dan halaman akun.
- `templates/guru/base.html`: seluruh dashboard Guru BK.
- `templates/siswa/base.html`: seluruh dashboard Siswa.
- `templates/admin_panel/base.html`: seluruh dashboard Admin.

## Catatan teknis

Aset disimpan lokal di `static/images/`; tidak ada CDN atau permintaan eksternal. Tidak ada perubahan model, migration, URL, atau hak akses. Setelah perubahan template/static, jalankan `collectstatic` hanya pada proses build/deployment produksi sesuai prosedur proyek.
