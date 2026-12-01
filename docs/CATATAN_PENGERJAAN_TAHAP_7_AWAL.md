# Catatan Pengerjaan Tahap 7 — Iterasi Awal

Tanggal: 1 Desember 2026  
Acuan: PRD DIRI+ v2.1 dan Prompt Pengerjaan Lanjutan v2.1.

## Audit awal

- Modul `apps/feedback/` sudah memiliki model `FeedbackSession`, `FeedbackAnswer`, `TaskObservation`, formulir SUS, observasi tugas, dan endpoint Admin.
- `apps/feedback/tests.py` sebelumnya hanya placeholder.
- `apps/emotions/tests.py`, `apps/situations/tests.py`, dan `apps/reflection/tests.py` sebelumnya hanya placeholder.
- Suite dashboard yang sudah ada mencakup sejumlah pemeriksaan RBAC/privasi, tetapi belum membuktikan seluruh matriks CRUD pada PRD.

## Perubahan pada iterasi ini

1. Menambahkan 20 tes untuk validasi form SUS, toggle aktif/nonaktif, anonimitas respons, rumus skor, ekspor/hapus oleh Admin, serta kepemilikan observasi per Guru BK.
2. Menambahkan tes publik emosi, situasi, dan refleksi untuk memastikan konten draf tidak muncul, pilihan kartu situasi tidak menjadi form pengiriman, dan Mode Latihan tidak memakai penyimpanan browser permanen atau request latar belakang.
3. Menambahkan pemeriksaan skema PageStat agar statistik agregat tidak menyimpan IP, user-agent, atau relasi user.
4. Memperbaiki `FeedbackForm.save()`: field legacy `score_comfort` dan `score_access` tidak lagi diisi dengan salinan nilai keterbacaan/navigasi. Kedua field mempertahankan default netral 3 karena tidak ditanyakan oleh formulir versi PRD saat ini.
5. Menambahkan checklist manual Tahap 7 dan menyelaraskan README/peta implementasi dengan PRD dan Prompt v2.1.
6. Memindahkan dokumen PRD/Prompt v2.0 ke `docs/archive/` agar tidak disalahartikan sebagai acuan aktif.

## Pemeriksaan yang benar-benar dilakukan di lingkungan paket

- `python -m compileall -q apps config scripts manage.py`: berhasil.
- Jumlah metode tes yang ditemukan secara statis pada file `apps/*/tests.py`: 70.
- `python manage.py check`: tidak dapat dijalankan pada lingkungan pemeriksaan ini karena Django tidak terpasang dan akses instalasi paket tidak tersedia.
- `python manage.py test`: belum dijalankan pada lingkungan pemeriksaan ini.

Karena itu, iterasi ini **belum boleh dinyatakan lulus Django test**. Jalankan `python manage.py check` dan `python manage.py test` di virtual environment Laragon pengguna. Jika ada kegagalan, perbaiki sebelum melanjutkan ke uji lapangan.

## Gap yang masih harus dikerjakan

- Lengkapi matriks CRUD/RBAC per entitas dan per aktor sesuai PRD 4.1; khususnya semua POST/GET yang diizinkan dan dilarang, akses lintas kelas, serta ekspor.
- Uji langsung Mode Latihan/Mode Jurnal melalui DevTools Network.
- Verifikasi ciphertext `fernet$...` melalui HeidiSQL.
- Uji restore backup dan retensi pada database uji terpisah.
- Jalankan SUS dan lima tugas pengguna hanya setelah izin sekolah/wali sesuai ketentuan diperoleh.
- Jangan menganggap data dummy sebagai izin untuk uji lapangan siswa nyata.
