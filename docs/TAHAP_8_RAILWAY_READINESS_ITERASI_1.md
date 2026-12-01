# Tahap 8 — Railway Readiness (Iterasi 1)

Tanggal: 1 Desember 2026  
Baseline: DIRI+ PRD v2.1, Django 5.2.x, MySQL 8, Laragon/Windows 10.

## Yang disiapkan

1. Dockerfile produksi menggunakan Python 3.14, dependency MySQL untuk `mysqlclient`, MariaDB client tools untuk backup/restore, dan Gunicorn.
2. `.dockerignore` mencegah `.env`, database lokal, virtualenv, cache, arsip, dan file backup masuk ke image.
3. `railway.json` mengatur `migrate --noinput` sebagai pre-deploy command, health check `/healthz/`, timeout, dan restart policy.
4. Endpoint `/healthz/` memeriksa koneksi DB dengan `SELECT 1` dan hanya mengeluarkan status generik.
5. `settings.py` mendukung `RAILWAY_PUBLIC_DOMAIN`, menambahkannya ke allowed hosts dan CSRF trusted origins, mewajibkan konfigurasi MySQL produksi yang lengkap, serta memvalidasi bahwa slug Django Admin produksi tidak memakai contoh default.
6. MySQL menggunakan `CONN_HEALTH_CHECKS=True` dan connection timeout.
7. Skrip backup/restore memakai `AutoConfig` agar membaca environment variables Railway sekaligus tetap mendukung `.env` lokal; binary MariaDB (`mariadb-dump`/`mariadb`) diterima sebagai fallback.
8. Panduan `docs/RAILWAY_DEPLOYMENT.md` berisi konfigurasi service web, MySQL, env variables, cron retensi, volume backup terenkripsi, dan checklist staging.

## Pemeriksaan yang dilakukan di lingkungan pembuatan

- `python -m compileall -q apps config scripts`: lulus.
- `python -m json.tool railway.json`: lulus.
- Pemeriksaan statis artefak Dockerfile, `.dockerignore`, URL health check, dan konfigurasi pre-deploy: lulus.
- ZIP patch dan ZIP proyek lengkap dibuat dan diverifikasi.

## Pemeriksaan yang belum dilakukan

Lingkungan pembuatan tidak memiliki Django dan `python-decouple`; karena itu hal berikut belum dijalankan:

- `python manage.py check` dan seluruh Django tests setelah perubahan ini.
- Build Docker image nyata.
- `collectstatic` di `DEBUG=False`.
- `check --deploy` dengan environment Railway lengkap.
- Koneksi MySQL Railway, pre-deploy migration, dan health check dalam deployment nyata.
- Uji backup/restore ke database staging terpisah.
- Audit CSP; middleware masih memiliki `unsafe-inline` dan perlu iterasi keamanan berikutnya.
- Lighthouse/WCAG/performance dan uji manual privasi.

## Batas klaim

Dokumen dan konfigurasi ini menyiapkan deployment Railway, bukan bukti aplikasi sudah berhasil deploy. Sebelum rilis produksi, seluruh pemeriksaan yang belum dilakukan di atas harus dikerjakan di staging dengan data dummy. Izin sekolah/wali dan verifikasi kontak BK/rujukan tetap menjadi prasyarat penggunaan siswa nyata.
