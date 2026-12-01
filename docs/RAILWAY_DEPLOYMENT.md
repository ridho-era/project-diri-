# Panduan Deployment DIRI+ ke Railway

Panduan ini disusun untuk baseline DIRI+ v2.1 (Django 5.2.x, MySQL 8, `accounts.User`, jurnal Fernet) dan memakai `Dockerfile` serta `railway.json` pada root repository.

> **Mulai dari staging dengan data dummy.** Jangan mengimpor jurnal siswa nyata atau membuka akun nyata sebelum izin sekolah/wali sesuai ketentuan, audit privasi, kontak BK, dan rujukan resmi telah diverifikasi.

## 1. Yang disiapkan di repository

- `Dockerfile`: image Python 3.14, dependency `mysqlclient`, klien `mariadb-dump`/`mariadb`, dan Gunicorn.
- `railway.json`: migrasi database pada pre-deploy serta health check `/healthz/`.
- `apps/core/views.py`: endpoint readiness yang melakukan `SELECT 1` dan hanya mengembalikan status generik.
- `docs/RAILWAY_DEPLOYMENT.md`: panduan variabel, service web, MySQL, cron, backup, dan retensi.
- `scripts/backup_mysql.py` dan `scripts/restore_mysql.py`: membaca environment variables Railway (file `.env` lokal tetap didukung) dan mengenali nama executable MySQL/MariaDB.

Railway mendukung Dockerfile, custom start/build configuration, pre-deploy command, health check, service variables, private networking, dan Cron Jobs. Rujuk dokumentasi resmi Railway untuk [Dockerfile/build](https://docs.railway.com/builds/build-and-start-commands), [pre-deploy](https://docs.railway.com/deployments/pre-deploy-command), [health check](https://docs.railway.com/deployments/healthchecks), [MySQL](https://docs.railway.com/databases/mysql), [variables](https://docs.railway.com/variables), dan [Cron Jobs](https://docs.railway.com/cron-jobs).

## 2. Siapkan GitHub

1. Pastikan repository berisi isi folder proyek (folder yang memiliki `manage.py` dan `Dockerfile`) sebagai root.
2. Periksa `.gitignore` dan `.dockerignore`.
3. Jangan commit `.env`, `venv/`, database, file backup, `FIELD_ENCRYPTION_KEY`, `BACKUP_ENCRYPTION_KEY`, atau `SECRET_KEY`.
4. Push repository ke GitHub. Gunakan repository privat selama persiapan.

Perintah pemeriksaan lokal:

```powershell
cd "D:\laragon\www\diri+"
.\venv\Scripts\Activate.ps1
python manage.py check
python manage.py test
python -m compileall apps config scripts
```

## 3. Buat project dan service Railway

1. Buat project Railway baru.
2. Tambahkan service database **MySQL** dari menu Database.
3. Ubah nama service database menjadi `mysql` agar referensi variabel pada contoh berikut cocok.
4. Tambahkan service aplikasi dari repository GitHub dan beri nama `web`.
5. Pastikan Root Directory service `web` adalah root repository, yaitu direktori yang berisi `manage.py` dan `Dockerfile`.
6. Railway akan mendeteksi `Dockerfile`. Jangan menimpa Dockerfile command kecuali ada alasan yang jelas.
7. Pada Settings → Networking service `web`, pilih **Generate Domain**. Railway menyediakan HTTPS untuk domain platform setelah provisioning selesai.

Database Railway secara default diakses melalui private networking. Jangan mengaktifkan Public Networking/TCP Proxy untuk MySQL hanya agar aplikasi web dapat terhubung; gunakan host dan port privat dari variabel service MySQL.

## 4. Environment variables service `web`

Di tab Variables service `web`, tambahkan variabel berikut. Gunakan fitur reference variable Railway untuk nilai database.

| Variable | Value |
|---|---|
| `DEBUG` | `False` |
| `SECRET_KEY` | Rahasia acak minimal 50 karakter; buat baru khusus Railway |
| `ALLOWED_HOSTS` | `${{RAILWAY_PUBLIC_DOMAIN}}` |
| `CSRF_TRUSTED_ORIGINS` | `https://${{RAILWAY_PUBLIC_DOMAIN}}` |
| `DB_ENGINE` | `django.db.backends.mysql` |
| `DB_NAME` | `${{mysql.MYSQLDATABASE}}` |
| `DB_USER` | `${{mysql.MYSQLUSER}}` |
| `DB_PASSWORD` | `${{mysql.MYSQLPASSWORD}}` |
| `DB_HOST` | `${{mysql.MYSQLHOST}}` |
| `DB_PORT` | `${{mysql.MYSQLPORT}}` |
| `FIELD_ENCRYPTION_KEY` | Kunci Fernet valid; lihat peringatan penting di bawah |
| `DJANGO_ADMIN_PATH` | Satu segmen path acak, bukan nilai contoh |
| `SECURE_SSL_REDIRECT` | `True` |
| `SECURE_HSTS_SECONDS` | `31536000` setelah domain HTTPS terverifikasi |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | `False` |
| `SECURE_HSTS_PRELOAD` | `False` |
| `SECURE_REFERRER_POLICY` | `same-origin` |

`RAILWAY_PUBLIC_DOMAIN` adalah hostname tanpa `https://`. Settings DIRI+ menambahkannya otomatis ke `ALLOWED_HOSTS` dan `https://...` ke `CSRF_TRUSTED_ORIGINS`; tabel di atas tetap menunjukkan konfigurasi eksplisit yang mudah diperiksa. Jika memakai custom domain, tambahkan hostname itu ke `ALLOWED_HOSTS` dan origin `https://domain-kamu` ke `CSRF_TRUSTED_ORIGINS`.

Buat rahasia secara lokal tanpa membagikan hasilnya:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
python -c "import secrets; print('panel-' + secrets.token_urlsafe(28))"
```

Perintah pertama untuk `SECRET_KEY`, perintah kedua untuk kunci Fernet, dan perintah ketiga untuk `DJANGO_ADMIN_PATH` (hapus karakter yang tidak diinginkan jika perlu; slug harus satu segmen path).

### Peringatan `FIELD_ENCRYPTION_KEY`

- Jika database Railway **baru dan kosong**, buat kunci Fernet baru untuk environment tersebut.
- Jika memindahkan jurnal terenkripsi dari database lokal ke Railway, masukkan **kunci `FIELD_ENCRYPTION_KEY` yang sama persis** dengan yang mengenkripsi data sumber. Tanpa kunci itu, jurnal lama tidak dapat dibaca.
- Jangan mengganti kunci setelah jurnal disimpan.
- Jangan mengirim kunci melalui chat, memasukkannya ke Git, atau menaruhnya di file backup SQL.

### Hak akses MySQL

Untuk staging awal, reference credential MySQL Railway memudahkan koneksi. Sebelum produksi, evaluasi membuat user aplikasi khusus dengan hak yang dibatasi pada database DIRI+ saja. User tersebut tetap memerlukan hak DDL yang dibutuhkan migration (CREATE/ALTER/DROP/INDEX) dan hak DML aplikasi. Jangan memberikan akses ke database lain.

## 5. Build, migration, static files, dan health check

`railway.json` mengatur:

- Pre-deploy: `python manage.py migrate --noinput`.
- Health check: `/healthz/`.

Pre-deploy Railway berjalan setelah build dan sebelum versi aplikasi baru menerima traffic, dengan environment variables dan private networking. Jika migration gagal, deployment tidak dilanjutkan. Jangan menambahkan `makemigrations` pada proses deploy: migration dibuat dan ditinjau di pengembangan, lalu file migration yang telah di-commit diterapkan menggunakan `migrate`.

Dockerfile menjalankan `collectstatic --noinput` saat container web mulai, kemudian Gunicorn mendengarkan pada `0.0.0.0:$PORT`. Health check menguji query `SELECT 1` dan tidak mengungkap detail kredensial atau exception database.

Setelah deploy:

1. Buka Railway deployment logs. Pastikan migration pra-deploy sukses.
2. Pastikan build dan start command selesai tanpa error.
3. Pastikan health check `/healthz/` lulus.
4. Buka domain HTTPS dan uji beranda, login, dashboard, logo, CSS, JS, serta formulir.

## 6. Buat akun Admin pertama

Setelah web service berhasil berjalan dan database sudah bermigrasi, gunakan Railway CLI untuk membuka shell di container service `web`:

```powershell
railway login
railway link
railway ssh --service web
```

Di dalam shell container:

```bash
python manage.py createsuperuser
```

Buat akun Admin dengan username yang tidak mudah ditebak dan password kuat. Jangan menjalankan `seed_users` atau `seed_dummy` pada environment produksi. Untuk staging saja, gunakan database staging terpisah dan isi data dummy secara eksplisit.

## 7. Cron Job retensi data

Buat service terpisah dari repository yang sama, beri nama `retention`, dan atur custom start command:

```bash
python manage.py purge_expired
```

Atur Cron Schedule:

```text
30 17 * * *
```

Railway menjalankan cron berdasarkan UTC. `17:30 UTC` sama dengan `00:30 WIB` hari berikutnya. Command harus selesai dan keluar; jangan jalankan Gunicorn pada service cron. Pastikan service `retention` memiliki variabel database dan kunci enkripsi yang sama dengan service `web` (gunakan shared/reference variables), `DEBUG=False`, `ALLOWED_HOSTS` yang valid, `DJANGO_ADMIN_PATH` acak, dan semua variabel wajib settings.

Uji `purge_expired` di database staging dengan data dummy yang memang kedaluwarsa dan data pembanding yang belum kedaluwarsa sebelum menjadwalkan di produksi.

## 8. Backup MySQL terenkripsi

Buat service terpisah `backup` dari repository yang sama. Tambahkan volume persisten dengan mount path `/data`. Karena volume Railway dipasang dengan owner root sedangkan image aplikasi berjalan sebagai `appuser`, atur `RAILWAY_RUN_UID=0` **hanya pada service backup**. Jangan mengubah service web menjadi root.

Variabel service backup harus mencakup DB variables, `FIELD_ENCRYPTION_KEY`, `BACKUP_ENCRYPTION_KEY`, dan `DEBUG=False`. `BACKUP_ENCRYPTION_KEY` harus berupa kunci Fernet yang berbeda dari `FIELD_ENCRYPTION_KEY`.

Custom start command:

```bash
python scripts/backup_mysql.py --output-dir /data/backups --retention-days 30
```

Cron Schedule:

```text
0 17 * * *
```

Ini menjalankan backup harian pada 00:00 WIB. Backup disimpan di volume persisten `/data/backups`; file `.sql.fernet` terenkripsi dan dirotasi 30 hari. Railway Cron Jobs menggunakan UTC dan scheduled command harus selesai/keluar. Perhatikan batas kapasitas volume sesuai paket Railway; jika ukuran backup bertambah, pindahkan salinan terenkripsi ke object storage terpisah.

### Uji backup dan restore

1. Jalankan backup pertama secara manual pada service `backup`.
2. Pastikan file `.sql.fernet` terbentuk di `/data/backups` dan ukurannya tidak nol.
3. Uji pemulihan ke **database staging terpisah**, bukan database produksi yang sedang digunakan.
4. Setelah restore, uji login dummy, relasi jurnal, dan dekripsi catatan dengan `FIELD_ENCRYPTION_KEY` yang tepat.
5. Dokumentasikan lokasi aman kedua kunci dan lakukan uji pemulihan berkala.

Jangan menganggap backup berhasil hanya karena file terbentuk. Kriteria lulus adalah restore ke database terpisah berhasil dan data terenkripsi dapat dibaca oleh aplikasi.

## 9. Tahapan validasi setelah staging

- [ ] `python manage.py check` lulus pada environment deployment.
- [ ] `python manage.py check --deploy` ditinjau; tidak ada warning kritis yang diabaikan.
- [ ] Migration sukses dan dapat diulang tanpa error.
- [ ] `collectstatic` sukses; tidak ada manifest error atau aset 404.
- [ ] Health check `/healthz/` lulus.
- [ ] Login Admin/Guru BK/Siswa dan pembatasan peran diuji dengan data dummy.
- [ ] Jurnal terenkripsi dapat disimpan dan didekripsi; `FIELD_ENCRYPTION_KEY` disimpan terpisah.
- [ ] Mode Latihan tidak mengirim jawaban ke server melalui Network tab.
- [ ] Pencabutan berbagi jurnal benar-benar menghilangkan akses Guru BK.
- [ ] Backup dan restore diuji pada database terpisah.
- [ ] `purge_expired` diuji menggunakan data dummy.
- [ ] HTTPS, cookie Secure, CSRF, HSTS, dan domain diverifikasi.
- [ ] Lighthouse Accessibility ≥ 90, tampilan 360 px, keyboard, fokus, kontras, dan target sentuh ≥44 px diverifikasi.
- [ ] Kontak BK dan rujukan resmi diverifikasi sekolah.
- [ ] Izin sekolah/wali yang diwajibkan tersedia sebelum akun siswa nyata digunakan.

**Penting:** keberhasilan deploy staging bukan persetujuan otomatis untuk rilis siswa nyata. Tahap 7 manual yang tertunda (audit privasi, CRUD/RBAC lengkap, dan evaluasi pengguna setelah izin) tetap perlu diselesaikan sesuai PRD v2.1.
