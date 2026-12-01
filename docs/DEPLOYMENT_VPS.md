# Panduan deployment VPS (opsional)

Panduan ini adalah kerangka untuk Linux dengan MySQL 8, Gunicorn, dan Nginx. Sesuaikan path, domain, nama service, dan akun database. Lakukan deployment uji terlebih dahulu; jangan gunakan data siswa nyata sebelum izin sekolah/wali dan audit keamanan selesai.

## 1. Siapkan server

- Gunakan Ubuntu Server versi yang masih didukung, Python 3.12, MySQL 8, Nginx, dan Git.
- Buat akun sistem khusus `diriplus` tanpa hak sudo untuk menjalankan aplikasi.
- Buat database `diri_plus` dan akun MySQL khusus dengan hak hanya pada database tersebut.
- Arahkan DNS domain ke alamat server dan siapkan sertifikat HTTPS.

## 2. Pasang aplikasi

```bash
sudo mkdir -p /srv/diri-plus
sudo chown diriplus:diriplus /srv/diri-plus
sudo -u diriplus git clone <URL_REPOSITORY_PRIVAT> /srv/diri-plus
cd /srv/diri-plus
sudo -u diriplus python3.12 -m venv venv
sudo -u diriplus venv/bin/pip install --upgrade pip
sudo -u diriplus venv/bin/pip install -r requirements-production.txt
```

Buat `.env` hanya dapat dibaca pengguna service (`chmod 600`). Isi `SECRET_KEY`, `FIELD_ENCRYPTION_KEY`, kredensial database khusus, `DEBUG=False`, `ALLOWED_HOSTS=domain-kamu.example`, `SECURE_SSL_REDIRECT=True`, dan `DJANGO_ADMIN_PATH` acak. Cadangkan `FIELD_ENCRYPTION_KEY` terpisah dan aman; jangan memasukkannya ke Git atau backup SQL.

```bash
sudo chown diriplus:diriplus .env
sudo chmod 600 .env
```

## 3. Migrasi dan aset

Untuk database baru, jalankan sebagai akun service:

```bash
venv/bin/python manage.py makemigrations accounts school core emotions situations reflection feedback
venv/bin/python manage.py migrate
venv/bin/python manage.py createsuperuser
venv/bin/python manage.py collectstatic --noinput
venv/bin/python manage.py check --deploy
```

Jalankan `seed_dummy` hanya untuk lingkungan uji. Jangan jalankan `seed_users` di produksi. Buat akun Guru BK melalui panel Admin dan serahkan password sementara melalui saluran aman.

## 4. Service Gunicorn

Buat `/etc/systemd/system/diri-plus.service`:

```ini
[Unit]
Description=DIRI+ Django application
After=network.target mysql.service

[Service]
User=diriplus
Group=www-data
WorkingDirectory=/srv/diri-plus
EnvironmentFile=/srv/diri-plus/.env
ExecStart=/srv/diri-plus/venv/bin/gunicorn config.wsgi:application --workers 3 --bind unix:/run/diri-plus/diri-plus.sock
Restart=on-failure
UMask=027
RuntimeDirectory=diri-plus
RuntimeDirectoryMode=0750
RuntimeDirectoryPreserve=restart

[Install]
WantedBy=multi-user.target
```

Pastikan direktori socket `/run/diri-plus` dibuat saat boot dan dapat diakses grup `www-data` (gunakan `RuntimeDirectory=diri-plus` dan `RuntimeDirectoryMode=0750` pada bagian `[Service]` jika sesuai konfigurasi systemd server).

Aktifkan service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now diri-plus
sudo systemctl status diri-plus
```

## 5. Konfigurasi Nginx

Contoh `/etc/nginx/sites-available/diri-plus`:

```nginx
server {
    listen 80;
    server_name domain-kamu.example;
    client_max_body_size 1m;

    location /static/ {
        alias /srv/diri-plus/staticfiles/;
        expires 30d;
        add_header Cache-Control "public";
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/run/diri-plus/diri-plus.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Aktifkan konfigurasi, uji `nginx -t`, lalu reload Nginx. Pasang TLS memakai alat sertifikat yang dikelola server. Setelah HTTPS aktif, pastikan `DEBUG=False`, `SECURE_SSL_REDIRECT=True`, cookie Secure, `ALLOWED_HOSTS`, dan URL admin rahasia benar.

## 6. Operasional wajib

- Jadwalkan backup MySQL terenkripsi dan `purge_expired`; uji restore secara berkala.
- Simpan `BACKUP_ENCRYPTION_KEY` dan `FIELD_ENCRYPTION_KEY` di penyimpanan rahasia terpisah.
- Batasi SSH, akses database, hak baca `.env`, dan akses file backup.
- Pantau log aplikasi tanpa merekam isi form atau catatan siswa.
- Jalankan tes CRUD/RBAC, audit privasi, uji Mode Latihan di DevTools, dan uji aksesibilitas setelah setiap rilis.
- Sediakan kontak BK dan rujukan bantuan yang diverifikasi sekolah sebelum mempublikasikan website.
