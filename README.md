# DIRI+ — Website Pengenalan Emosi dan Refleksi Diri

DIRI+ adalah media psikoedukasi dan latihan awal untuk siswa kelas X SMA. Aplikasi membantu pengguna mengenali emosi, memikirkan situasi, mengambil jeda, dan melakukan refleksi. DIRI+ **bukan alat diagnosis, bukan layanan konseling darurat, dan bukan pengganti Guru BK**.

Versi kebutuhan: PRD v2.1, 1 Desember 2026  
Stack: Django 5.2.x · MySQL 8 · Laragon · Django Templates · Bootstrap 5 lokal · JavaScript ringan. Gunakan interpreter pada virtual environment yang sudah tervalidasi; periksa dengan `python --version`.

## Fitur yang tersedia dalam paket

> **Kebijakan akun sesuai PRD v2.1:** pendaftaran mandiri siswa ditutup. Admin sekolah membuat akun siswa melalui panel Admin. Siswa menerima kredensial, mengganti password sementara, lalu memberikan persetujuan penggunaan data pada login pertama. Persetujuan sekolah/wali tetap diperoleh di luar sistem.


- Tiga peran: Siswa, Guru BK, dan Admin, menggunakan `accounts.User` dengan field peran.
- **Akun siswa tidak dibuat melalui registrasi mandiri.** Admin membuat akun dari `/admin-panel/siswa/`, memilih kelas, lalu memberikan alias dan password sementara kepada siswa. Siswa wajib mengganti password saat login pertama dan menyetujui informasi penggunaan data sebelum memakai fitur jurnal. Model `accounts.User` menghapus field bawaan Django `first_name`, `last_name`, dan `email`.
- Halaman publik: beranda, kenali emosi, kartu situasi, jeda, strategi, refleksi, bantuan, dan halaman informasi.
- Mode Latihan: jawaban refleksi hanya berada di memori halaman browser. Tidak memakai `fetch`, XHR, `localStorage`, atau `sessionStorage`; unduh/cetak diproses di browser.
- Mode Jurnal: siswa login dapat menyimpan secara eksplisit; jurnal pribadi secara bawaan, dapat dibagikan per entri dan dicabut kembali.
- Catatan jurnal dan catatan tindak lanjut Guru BK dienkripsi dengan Fernet di level aplikasi.
- Siswa mengelola jurnal, permintaan bantuan, alias, password, dan penghapusan akun sendiri.
- Guru BK mengelola konten dan kelas miliknya, reset/nonaktifkan siswa kelasnya, membaca jurnal yang dibagikan saja, dan menindaklanjuti permintaan bantuan.
- Admin mengelola akun Guru BK/siswa, kelas, pengaturan, audit, retensi, feedback, dan moderasi konten. Panel Admin tidak menampilkan isi jurnal atau catatan tindak lanjut.
- Statistik halaman agregat menggunakan nama rute dan tanggal, tanpa merekam IP, user-agent, atau URL yang mengandung ID objek.
- Bootstrap di-host lokal; tidak ada CDN, font eksternal, atau pelacak pihak ketiga.

## 1. Persiapan Windows dan Laragon

1. Pasang Laragon Full, Python 3.12, dan Git. Jalankan Laragon dengan **Start All**.
2. Buka HeidiSQL dari Laragon dan buat database kosong:

   ```sql
   CREATE DATABASE diri_plus
     CHARACTER SET utf8mb4
     COLLATE utf8mb4_unicode_ci;
   ```

3. Buka Terminal/PowerShell pada direktori `C:\laragon\www`:

   ```powershell
   cd C:\laragon\www
   mkdir diri_plus
   cd diri_plus
   ```

4. Ekstrak seluruh isi ZIP proyek ke folder tersebut. Pastikan `manage.py`, folder `apps`, `config`, `templates`, dan `static` berada langsung di root `diri_plus`.

## 2. Virtual environment dan paket

Jalankan perintah secara berurutan:

```powershell
python --version
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Jika memakai Command Prompt, aktivasi venv menggunakan:

```bat
venv\Scripts\activate
```

### Jika `mysqlclient` gagal dipasang di Windows

Alternatif PyMySQL:

```powershell
pip uninstall mysqlclient -y
pip install PyMySQL
```

`config/__init__.py` sudah mencoba mengaktifkan PyMySQL sebagai pengganti MySQLdb. Pastikan hanya satu driver yang digunakan dalam satu environment.

## 3. Membuat `.env` dan kunci enkripsi

Salin contoh konfigurasi:

```powershell
Copy-Item .env.example .env
```

Buat `SECRET_KEY` Django dan `FIELD_ENCRYPTION_KEY` Fernet:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Buka `.env` dan isi nilai yang dihasilkan. Untuk MySQL Laragon lokal standar, `DB_USER=root` dan `DB_PASSWORD=` sering digunakan; sesuaikan dengan konfigurasi MySQL milikmu. Ganti `DJANGO_ADMIN_PATH` dengan satu segmen URL acak yang tidak mudah ditebak.

**Penting:** jangan mengunggah `.env` ke Git atau membagikannya di chat. Simpan salinan aman `FIELD_ENCRYPTION_KEY` di lokasi terpisah dari backup database. Jika kunci ini hilang atau berubah, catatan terenkripsi lama tidak dapat didekripsi.

## 4. Migrasi database — urutan wajib

`AUTH_USER_MODEL = "accounts.User"` sudah ditetapkan dalam `config/settings.py`. Model pengguna kustom harus masuk ke migrasi pertama.

Jalankan:

```powershell
python manage.py makemigrations accounts school core emotions situations reflection feedback
python manage.py migrate
```

> Untuk database baru, jalankan dua perintah tersebut sebelum membuat akun atau memasukkan data. Jangan pernah lebih dahulu melakukan `migrate` dengan model `auth.User` bawaan lalu mencoba menggantinya. Jika database lokal lama sudah dimigrasikan memakai model pengguna lain, backup terlebih dahulu dan buat database kosong baru sesuai PRD.

Folder migrasi aplikasi baru sengaja disiapkan agar migrasi awal dibuat dari model yang sekarang pada environment Django 5.2 milikmu. Setelah `makemigrations`, commit semua file `apps/*/migrations/` yang dihasilkan ke Git.

## 5. Membuat Admin dan data dummy

Buat akun Admin utama:

```powershell
python manage.py createsuperuser
```

Kemudian isi konten edukasi dan akun uji:

```powershell
python manage.py seed_dummy
python manage.py seed_users
```

`seed_dummy` mengisi 8 emosi, 6 kartu situasi, 5 strategi, 4 langkah jeda, 4 pertanyaan refleksi, halaman Privasi/Batas Layanan/Tentang/Aksesibilitas, dan satu kontak BK placeholder. Data kontak dan rujukan resmi tidak dibuat-buat; sekolah perlu mengisinya dan memverifikasinya sebelum dipublikasikan.

`seed_users` membuat akun dummy lokal bila belum tersedia. Untuk akun nyata, Admin membuat akun siswa lewat menu Akun siswa pada dashboard Admin:

| Peran | Alias | Password awal |
|---|---|---|
| Admin dummy (superuser) | `admin_dummy` | `DemoAdmin2026!` |
| Guru BK dummy | `guru_dummy` | `DemoGuru2026!` |
| Siswa A | `siswa_a_dummy` | `DemoSiswa2026!` |
| Siswa B | `siswa_b_dummy` | `DemoSiswa2026!` |

Guru BK dummy diwajibkan mengganti password pada login pertama. Siswa dummy perlu membaca dan menyetujui informasi penggunaan data sebelum membuka area siswa. Akun dummy hanya untuk uji lokal. Jangan menggunakannya pada server atau data siswa nyata.

## 6. Menjalankan aplikasi

```powershell
python manage.py check
python manage.py runserver
```

Buka `http://127.0.0.1:8000/`.

Jalankan tes otomatis:

```powershell
python manage.py test
```

Sebelum produksi:

```powershell
python manage.py collectstatic --noinput
python manage.py check --deploy
```

Untuk produksi, tetapkan `DEBUG=False`, `ALLOWED_HOSTS` sesuai domain, HTTPS, `SECURE_SSL_REDIRECT=True`, cookie Secure, password rahasia yang kuat, user database khusus dengan hak terbatas, dan URL Django Admin rahasia. Pengaturan pengembangan dalam `.env.example` bukan pengaturan produksi siap pakai.

## 7. Retensi dan backup pada Windows

### Pembersihan retensi

Perintah manual (Admin juga memiliki tombol di dashboard):

```powershell
python manage.py purge_expired
```

Perintah menghapus jurnal yang melewati `journal_retention_days` sejak `updated_at`, dan menghapus akun siswa nonaktif yang sudah lebih dari 12 bulan. Penghapusan bersifat permanen.

Untuk menjadwalkannya melalui **Windows Task Scheduler**:

- Program: `D:\laragon\www\diri+\venv\Scripts\python.exe`
- Arguments: `manage.py purge_expired`
- Start in: `D:\laragon\www\diri+`
- Jadwal: harian pada waktu administrasi sekolah yang disepakati.

### Backup MySQL terenkripsi

Script tersedia di `scripts/backup_mysql.py` dan `scripts/restore_mysql.py`. Backup membutuhkan `mysqldump.exe` dan `mysql.exe` dari folder `bin` MySQL Laragon serta `BACKUP_ENCRYPTION_KEY` yang berisi kunci Fernet **berbeda dari** `FIELD_ENCRYPTION_KEY`. Kunci dapat disimpan di `.env` atau environment variable Windows; jangan mencetak nilainya ke terminal atau log.

Buat kunci backup terpisah:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Masukkan hasilnya ke `.env` pada `BACKUP_ENCRYPTION_KEY=` atau atur sebagai environment variable Windows dengan nama yang sama. Environment variable Windows akan diprioritaskan jika keduanya tersedia. Script membaca `.env` menggunakan `python-decouple`; kunci backup wajib berbeda dari `FIELD_ENCRYPTION_KEY`. Simpan salinan kunci di tempat aman yang terpisah dari folder backup. Jangan pernah memasukkan kunci ke Git atau membagikannya melalui chat.

Contoh backup:

```powershell
python scripts/backup_mysql.py --mysqldump "C:\laragon\bin\mysql\mysql-8.0.xx-winx64\bin\mysqldump.exe" --output-dir "D:\DIRIPlusBackups"
```

Contoh restore (akan menimpa data pada database target; lakukan hanya setelah memastikan target dan backup):

```powershell
python scripts/restore_mysql.py "D:\DIRIPlusBackups\diri_plus_YYYYMMDD_HHMMSS.sql.fernet" --mysql "C:\laragon\bin\mysql\mysql-8.0.xx-winx64\bin\mysql.exe" --confirm
```

Script backup otomatis menghapus file backup terenkripsi yang lebih lama dari 30 hari pada direktori output yang sama.

## 8. Pemeriksaan privasi dan penerimaan sebelum uji pengguna

- [ ] Mode Latihan: buka DevTools → Network, ketik jawaban, pindah langkah, cetak/unduh; tidak boleh ada request yang berisi jawaban refleksi.
- [ ] Mode Jurnal: jawaban baru dikirim setelah tombol **Simpan ke jurnal saya** ditekan.
- [ ] HeidiSQL: kolom `note` dan `teacher_note` harus berisi ciphertext dengan awalan `fernet$`, bukan kalimat yang ditulis pengguna.
- [ ] Siswa A tidak dapat membuka, mengubah, atau menghapus jurnal milik siswa B (respons 404).
- [ ] Guru BK hanya dapat membuka entri yang dibagikan oleh siswa di kelas miliknya; cabut berbagi lalu muat ulang halaman guru untuk memastikan entri hilang.
- [ ] Admin tidak memiliki halaman untuk isi jurnal atau catatan tindak lanjut.
- [ ] Hapus akun siswa dengan konfirmasi password; profil, jurnal, dan permintaan bantuan harus ikut terhapus.
- [ ] Kelas yang masih memiliki profil siswa tidak dapat dihapus.
- [ ] Kontak BK dan rujukan darurat diisi dengan informasi resmi yang telah diverifikasi sekolah.
- [ ] Uji lebar 360 px, keyboard, fokus terlihat, label form, kontras, dan target sentuh.

Akun siswa dibuat Admin melalui menu **Dashboard Admin → Akun siswa → Buat akun siswa**. Sistem menampilkan password sementara satu kali; sampaikan kredensial kepada siswa melalui saluran aman. Persetujuan penggunaan data dicatat saat siswa sendiri menyetujuinya pada login pertama. Persetujuan sekolah dan wali sesuai ketentuan sekolah harus diperoleh sebelum akun siswa nyata dibuka. Konten psikoedukasi perlu ditelaah Guru BK/dosen sebelum digunakan.

## 9. Perhitungan SUS dan observasi tugas

Skor System Usability Scale dihitung dari 10 jawaban skala 1–5. Untuk butir ganjil (1, 3, 5, 7, 9), kontribusi = jawaban − 1. Untuk butir genap (2, 4, 6, 8, 10), kontribusi = 5 − jawaban. Jumlahkan seluruh kontribusi (rentang 0–40), lalu kalikan 2,5 sehingga skor akhir berada pada rentang 0–100. Kategori tampilan DIRI+ adalah interpretasi operasional proyek: di bawah 50 “Perlu perbaikan utama”; 50 sampai kurang dari 68 “Di bawah target awal DIRI+”; 68 sampai 80 “Mencapai target awal DIRI+”; di atas 80 “Sangat baik pada uji ini”. Batas ini digunakan untuk membaca target awal PRD (≥68), bukan diagnosis atau standar klinis.

Pada menu **Observasi tugas**, Guru BK mencatat satu tugas per baris. Setelah observasi pertama, simpan kode sesi anonim yang ditampilkan. Masukkan kode tersebut pada pengisian tugas berikutnya untuk mengelompokkan maksimal lima tugas dalam sesi yang sama. Kode sesi tidak berisi identitas peserta.

### Menjadwalkan backup harian

Untuk Windows Task Scheduler, buat tugas harian dengan: program `D:\laragon\www\diri+\venv\Scripts\python.exe`, arguments `scripts\backup_mysql.py --mysqldump "C:\laragon\bin\mysql\mysql-8.0.xx-winx64\bin\mysqldump.exe" --output-dir "D:\DIRIPlusBackups"`, dan **Start in** `D:\laragon\www\diri+`. Pastikan akun Windows yang menjalankan tugas memiliki izin membaca `.env` dan menulis folder backup. Jika memilih environment variable, atur `BACKUP_ENCRYPTION_KEY` pada akun Windows tersebut. Sesuaikan nama folder MySQL Laragon. Pulihkan backup hanya ke database uji terpisah lebih dahulu, setelah memastikan database target, dan menggunakan `--confirm`.

## 10. Deployment Railway

Panduan khusus Railway tersedia di [`docs/RAILWAY_DEPLOYMENT.md`](docs/RAILWAY_DEPLOYMENT.md). Panduan ini mencakup Dockerfile, MySQL private networking, migration pra-deploy, health check, cron retensi, dan backup terenkripsi. Mulai dari staging dengan data dummy.

## 11. Deployment VPS (opsional)

Panduan kerangka untuk Linux + MySQL 8 + Gunicorn + Nginx tersedia di [`docs/DEPLOYMENT_VPS.md`](docs/DEPLOYMENT_VPS.md). Paket tambahan produksi ada di `requirements-production.txt`; instalasi lokal Laragon tetap menggunakan `requirements.txt`.

## 12. Batas implementasi yang perlu diverifikasi di lingkunganmu

Acuan kebutuhan yang berlaku adalah `docs/PRD_DIRI_Plus_v2.1_Implementasi.md`; prompt pengerjaan aktif ada di `docs/Prompt_Pengerjaan_DIRI_Plus_v2.1_Lanjutan.md`. Pada 1 Desember 2026 pengguna melaporkan `python manage.py check` bersih dan `python manage.py test` lulus **70/70 tes** di Laragon. Empat tes RBAC tambahan yang ada pada iterasi berikutnya belum memiliki hasil eksekusi terkonfirmasi. Tahap 7 masih memiliki pekerjaan manual yang ditunda: audit DevTools/HeidiSQL, pemeriksaan CRUD/RBAC lintas semua operasi, serta uji SUS/pengguna setelah izin yang diperlukan tersedia. Audit Tahap 8 dicatat dalam `docs/TAHAP_8_AUDIT_HARDENING.md`. Jangan menganggap lolosnya tes otomatis sebagai bukti keamanan produksi atau kelulusan seluruh kriteria penerimaan.
