# Catatan Optimasi Dashboard Admin dan Siswa

Tanggal: 1 Desember 2026

## Ringkasan

Dashboard Admin dan Siswa dipisahkan dari navigasi publik. Sebelumnya halaman-halaman tersebut mewarisi `templates/base.html`, sehingga navbar Beranda, Kenali Emosi, Kartu Situasi, Jeda, Refleksi, Strategi, dan Tentang tampil di area akun yang sudah login.

Sekarang masing-masing peran memiliki shell dashboard tersendiri:

- Admin: `templates/admin_panel/base.html`
- Siswa: `templates/siswa/base.html`
- CSS bersama: `static/css/role-dashboard.css`
- Interaksi sidebar responsif: `static/js/role-dashboard.js`

## Dashboard Admin

Navigasi dikelompokkan menjadi:

1. Ringkasan
2. Pengelolaan Pengguna: Akun Guru BK, Akun Siswa, Semua Kelas
3. Konten Edukasi: emosi, situasi, strategi, jeda, pertanyaan refleksi, kontak BK, rujukan bantuan, halaman informasi
4. Sistem dan Evaluasi: Pengaturan Situs, Log Audit, Umpan Balik, Observasi Tugas

Halaman ringkasan menampilkan jumlah akun, retensi jurnal, jumlah permintaan bantuan menurut status, akses cepat, dan kontrol pembersihan data kedaluwarsa. Admin tetap tidak memperoleh akses ke isi jurnal atau catatan tindak lanjut Guru BK.

Semua halaman turunan Admin, termasuk form, konfirmasi penghapusan, pengelolaan konten, profil, dan ganti password, menggunakan layout Admin.

## Dashboard Siswa

Navigasi dibatasi pada:

1. Beranda
2. Jurnal Saya
3. Tulis Refleksi
4. Permintaan Bantuan
5. Profil Saya

Beranda menampilkan jumlah jurnal dan permintaan bantuan, akses cepat, jurnal terbaru milik siswa yang sedang login, riwayat permintaan milik siswa tersebut, serta pengingat privasi.

Siswa tetap dapat membuka materi publik melalui tautan terpisah. Tombol bantuan permanen tetap tersedia. Seluruh data jurnal dan permintaan bantuan tetap difilter berdasarkan akun siswa yang sedang login pada view yang sudah ada.

## Halaman akun

Template Profil dan Ganti Password sekarang dipilih berdasarkan role:

- Guru BK: `templates/guru/`
- Admin: `templates/admin_panel/`
- Siswa: `templates/siswa/`

Halaman konfirmasi penghapusan jurnal dan penarikan permintaan bantuan Siswa juga memakai layout Siswa. Form dan konfirmasi pengelolaan Admin memakai layout Admin.

## Perubahan backend

Tidak ada perubahan model, skema database, ataupun migration. `apps/dashboard/views.py` hanya diarahkan ke template yang sesuai role. `apps/accounts/views.py` memilih template profil dan ganti password berdasarkan role.

## Pemeriksaan

Tes regresi ditambahkan untuk memastikan:

- Dashboard Admin menggunakan layout Admin.
- Profil dan Ganti Password Admin tetap berada dalam layout Admin.
- Dashboard Siswa menggunakan layout Siswa.
- Profil dan Ganti Password Siswa tetap berada dalam layout Siswa.
- Pengelolaan konten Admin menggunakan layout Admin.

Setelah memasang patch pada lingkungan Laragon, jalankan:

```powershell
python manage.py check
python manage.py test
```

Tes Django belum dapat dijalankan pada lingkungan pembuat ZIP karena dependensi proyek tidak tersedia dan instalasi paket tidak dapat mengakses jaringan. Kompilasi Python (`compileall`) dan pemeriksaan sintaks JavaScript telah dijalankan.
