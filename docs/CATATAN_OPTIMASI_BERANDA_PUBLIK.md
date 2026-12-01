# Catatan Optimasi Beranda Publik DIRI+

## Perubahan

1. Beranda publik disusun ulang dengan hierarki yang lebih jelas: hero, panduan tiga langkah, panel Mode Latihan/akun sekolah, pilihan aktivitas, materi emosi pilihan, dan ajakan mencari dukungan.
2. Navbar diringkas dengan menu `Aktivitas` berbentuk dropdown. Kartu Situasi, Langkah Jeda, Refleksi Diri, dan Strategi tetap dapat diakses tanpa menumpuk semua tautan pada satu baris.
3. Navbar menggunakan titik collapse `xl` agar beralih ke menu hamburger sebelum item navigasi terlalu rapat atau membungkus.
4. Tautan dari dashboard Siswa, Guru BK, dan Admin menuju beranda publik sekarang membuka di tab yang sama. `target="_blank"` dihapus dari tautan internal tersebut.
5. Tautan ke sumber eksternal yang relevan di halaman bantuan tetap dapat dibuka di tab baru.
6. Ditambahkan tiga tes regresi untuk tautan same-tab pada dashboard Siswa/Guru BK dan struktur navbar beranda publik.

## File yang diubah

- `templates/partials/navbar.html`
- `templates/core/home.html`
- `templates/siswa/base.html`
- `templates/guru/base.html`
- `templates/admin_panel/base.html`
- `templates/admin_panel/home.html`
- `static/css/site.css`
- `apps/dashboard/tests.py`

## Pemasangan

Ekstrak patch ke folder induk proyek sehingga folder `diri+` bergabung dengan folder proyek yang ada. Tidak ada perubahan model, database, atau migration.

Jalankan di PowerShell:

```powershell
python manage.py check
python manage.py test
python manage.py runserver
```

Setelah menjalankan server, muat ulang halaman dengan `Ctrl + F5` untuk mengambil CSS terbaru.
