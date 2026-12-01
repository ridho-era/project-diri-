# Catatan Perbaikan Dashboard Guru BK

## Tujuan

Memisahkan tampilan kerja Guru BK dari navigasi website publik dan merapikan pengelolaan siswa, kelas, konten, serta pendampingan. Perubahan berfokus pada antarmuka dan filter daftar; tidak mengubah model data, skema database, atau migration.

## Perubahan

1. Menambahkan `templates/guru/base.html` sebagai layout dashboard dengan sidebar per kategori, topbar, profil, logout POST, tombol bantuan permanen, dan navigasi sidebar untuk layar kecil.
2. Seluruh halaman khusus Guru BK menggunakan layout baru, termasuk dashboard ringkasan, kelas, siswa, jurnal dibagikan, permintaan bantuan, konten, observasi, ringkasan, audit, dan halaman konfirmasi/formulir.
3. Memisahkan template CRUD konten Guru BK (`guru/content_list.html`, `guru/form.html`, `guru/confirm_delete.html`) dari template generik yang masih digunakan Dashboard Admin dan halaman Siswa.
4. Memperbaiki halaman Data Siswa dengan kartu jumlah siswa, pencarian alias, filter kelas/status, dan menu `Kelola` yang memuat reset password, aktivasi akun, pindah kelas, serta penghapusan.
5. Merapikan daftar kelas, permintaan bantuan, jurnal yang dibagikan, ringkasan agregat, observasi, dan audit aktivitas.
6. Menambahkan stylesheet dan JavaScript khusus dashboard Guru BK:
   - `static/css/guru-dashboard.css`
   - `static/js/guru-dashboard.js`
7. Menyelaraskan partial tombol bantuan permanen dengan class CSS yang sudah tersedia.

## File yang diubah atau ditambahkan

- `apps/dashboard/views.py`
- `apps/feedback/views.py`
- `templates/partials/help_button.html`
- `templates/guru/base.html`
- `templates/guru/*.html`
- `static/css/guru-dashboard.css`
- `static/js/guru-dashboard.js`

## Yang tidak diubah

- Model dan migration database.
- URL CRUD yang sudah ada.
- Pemeriksaan RBAC dan filter kepemilikan kelas di sisi server.
- Aturan privasi jurnal: Guru BK hanya dapat membaca jurnal yang dibagikan siswa di kelas yang dikelolanya.
- Template Dashboard Admin dan halaman publik, selain partial tombol bantuan bersama.

## Penerapan di Windows/Laragon

1. Cadangkan folder proyek saat ini.
2. Ekstrak ZIP perbaikan ke `D:\laragon\www` dan izinkan penggantian file di folder `diri+`.
3. Jangan mengganti `.env`, folder `venv`, atau database.
4. Jalankan:

```powershell
cd "D:\laragon\www\diri+"
.\venv\Scripts\Activate.ps1
python manage.py check
python manage.py test
python manage.py runserver
```

5. Login sebagai Guru BK dan periksa `/guru/`, `/guru/siswa/`, `/guru/kelas/`, halaman konten, jurnal dibagikan, permintaan bantuan, ringkasan kelas, observasi, dan audit.

## Catatan verifikasi

Pemeriksaan sintaks Python (`py_compile`) dan parsing HTML statis berhasil di lingkungan pembuatan paket. Django tidak tersedia dan paket tidak dapat dipasang pada lingkungan ini, sehingga suite tes Django belum dijalankan ulang setelah perubahan dashboard. Jalankan `python manage.py check` dan `python manage.py test` di lingkungan Laragon sebelum menggunakan perubahan.

## Perbaikan lanjutan: halaman Profil Guru BK

Masalah yang ditemukan: tautan `Profil` pada topbar Guru BK membuka URL `accounts:profile`, tetapi view selalu menggunakan `templates/accounts/profile.html` yang memperluas layout publik `base.html`. Akibatnya sidebar dan topbar dashboard Guru BK hilang ketika halaman Profil dibuka.

Perbaikan:

1. `apps/accounts/views.py` kini memilih `templates/guru/profile.html` khusus untuk peran Guru BK; peran lain tetap memakai template profil sebelumnya.
2. Menambahkan `templates/guru/profile.html` dengan layout `guru/base.html`, formulir alias, tautan kembali ke ringkasan, dan bagian keamanan akun.
3. Menambahkan `templates/guru/password_change.html` serta pemilihan template khusus Guru BK agar alur dari Profil ke Ganti Password tetap berada di dashboard yang sama.
4. Tautan Profil pada topbar diberi penanda halaman aktif.
5. Menambahkan dua tes regresi pada `apps/dashboard/tests.py` untuk memastikan halaman Profil dan Ganti Password Guru BK memakai layout dashboard.

Tidak ada perubahan model, URL, migration, atau skema database.

Verifikasi pada paket perbaikan ini: `py_compile` untuk file Python berhasil. Django tidak tersedia pada lingkungan pembuatan arsip ini sehingga dua tes regresi baru belum dapat dijalankan di sini. Jalankan suite tes pada virtual environment proyek di Windows/Laragon.
