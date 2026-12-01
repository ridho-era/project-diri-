# Prompt Pengerjaan Bertahap DIRI+ (berdasarkan PRD v2.0)

Website interaktif pengenalan emosi dan refleksi diri siswa kelas X SMA.
Stack: Django 5.2 + MySQL 8 + Laragon. Tiga aktor: Siswa, Guru BK, Admin (CRUD).

Dokumen ini dirancang untuk **tanpa agent**: semua prompt ditempel ke chat AI biasa. Kamu menyalin kode dari jawaban ke file sendiri, lalu menjalankan perintahnya di terminal Laragon.

---

## Cara Pakai

1. Buka chat baru untuk setiap tahap. Tempel **Blok Konteks** dulu, lalu prompt tahap itu.
2. Mulai tahap 1 dan seterusnya, tempel juga hasil `tree` proyek dan isi file yang akan diubah. AI tidak mengingat chat lama.
3. Selesaikan dan uji satu tahap sampai lolos, lalu `git commit`, baru lanjut. Jangan loncat urutan.
4. Jika error, pakai **Prompt Perbaikan Error** di bagian akhir dan tempel traceback lengkap.
5. Pada bagian `[tempel ...]`, tempel potongan PRD yang disebutkan di judul tahap.

---

## Blok Konteks (tempel di awal setiap tahap)

```
Kamu adalah senior Django developer yang membantu mahasiswa BK membuat website DIRI+.
Saya TIDAK memakai agent: kamu tidak bisa menjalankan perintah atau melihat file saya.
Karena itu:
- Tulis kode LENGKAP per file (jangan potongan atau "dst."), awali tiap file dengan path-nya.
- Beri perintah terminal terpisah dan urut (Windows, Laragon, venv aktif).
- Setelah kode, beri daftar periksa manual dan hal yang mungkin error.
- Jangan ubah file di luar yang diminta. Jika mengubah file lama, tampilkan file utuh yang baru.

PRODUK: DIRI+ = website interaktif pengenalan emosi dan refleksi diri untuk siswa kelas X SMA
(layanan bimbingan pribadi). Media psikoedukasi, BUKAN diagnosis, BUKAN konseling darurat.

STACK: Python 3.12, Django 5.2 LTS, MySQL 8 (Laragon, db: diri_plus, utf8mb4), mysqlclient,
python-decouple (.env), WhiteNoise, cryptography (Fernet), django-axes, Django Templates +
Bootstrap 5 (file lokal, tanpa CDN) + JavaScript ringan. Bahasa Indonesia, zona waktu Asia/Jakarta.

STRUKTUR: config/ dan apps/: accounts, core, school, emotions, situations, reflection,
dashboard, feedback. Folder templates/ (base, public/, siswa/, guru/, admin_panel/) dan static/.

TIGA AKTOR (satu model User kustom accounts.User dengan field role: siswa / guru_bk / admin):
- Siswa: daftar mandiri dengan kode kelas dari Guru BK; hanya alias + password (tanpa nama
  lengkap, NISN, alamat, surel). CRUD: jurnal refleksi milik sendiri, permintaan bantuan,
  profil dan hapus akun sendiri.
- Guru BK: akun dibuat Admin. CRUD: konten (emosi, kartu situasi, strategi, jeda, pertanyaan,
  kontak BK, rujukan darurat, halaman statis), kelas dan kode gabung. Read: jurnal yang
  DIBAGIKAN siswa kelasnya. Read+Update: permintaan bantuan (status, catatan tindak lanjut).
- Admin: CRUD akun Guru BK, kelola akun siswa (R/U/D), CRUD pengaturan situs, baca log audit,
  moderasi konten. Admin TIDAK punya akses ke isi jurnal dan catatan tindak lanjut.

ATURAN WAJIB:
1. AUTH_USER_MODEL='accounts.User' ditetapkan SEBELUM migrate pertama.
2. Otorisasi RBAC di sisi server di SETIAP view; queryset selalu difilter pemilik/kelas;
   akses ke data aktor lain dijawab 404.
3. Mode Latihan (tanpa login): jawaban refleksi hanya di JavaScript browser, tanpa request ke
   server dan tanpa localStorage. Mode Jurnal (login): tersimpan HANYA bila siswa menekan
   "Simpan ke jurnal"; jurnal pribadi secara bawaan; dibagikan ke guru hanya jika siswa
   mengaktifkan sakelar per entri dan dapat dicabut.
4. Field catatan jurnal dan catatan tindak lanjut dienkripsi di level aplikasi (Fernet),
   kunci FIELD_ENCRYPTION_KEY di .env. Model JournalEntry dan HelpRequest TIDAK didaftarkan
   di Django Admin.
5. Tidak ada diagnosis, skor emosi, deteksi risiko otomatis, pemindaian kata kunci jurnal,
   label "bermasalah/tidak normal", atau notifikasi otomatis berdasarkan isi jurnal.
6. Tidak ada pelacak pihak ketiga dan tidak ada CDN/font eksternal.
7. Tombol "Butuh bicara dengan seseorang?" (ke /bantuan/) tampil permanen di semua halaman.
8. Hapus akun siswa menghapus (CASCADE) profil, jurnal, dan permintaan bantuannya.
   SchoolClass diproteksi (PROTECT) selama masih ada siswa.
9. Mobile-first (360 px), aksesibel (WCAG 2.1 AA), bahasa sederhana dan tidak menghakimi.
10. Semua data contoh adalah data dummy. Konfirmasi sebelum setiap penghapusan.

PRD terkait: [tempel bagian PRD yang disebut di prompt tahap]
```

---

## Tahap 0: Persiapan proyek

Tempel PRD bagian 7.2, 7.3, dan 12.

```
TAHAP 0: Persiapan proyek.
Tugas:
1. Langkah verifikasi Laragon, MySQL, dan pembuatan database diri_plus (utf8mb4_unicode_ci)
   lewat HeidiSQL.
2. Perintah membuat folder C:\laragon\www\diri_plus, venv, instal paket
   (django 5.2.*, mysqlclient, python-decouple, whitenoise, cryptography, django-axes),
   dan requirements.txt.
3. Buat proyek Django "config" dan app di folder apps/: accounts, core, school, emotions,
   situations, reflection, dashboard, feedback (jelaskan apps.py name='apps.xxx' dan cara
   startapp yang benar ke dalam apps/).
4. Tulis LENGKAP: config/settings.py (MySQL utf8mb4, LANGUAGE_CODE='id', TIME_ZONE
   Asia/Jakarta, templates dir, static dirs, WhiteNoise, AUTH_USER_MODEL='accounts.User',
   LOGIN_URL='/masuk/', SESSION_COOKIE_AGE, django-axes), config/urls.py, .env,
   .env.example, .gitignore.
5. Perintah membuat FIELD_ENCRYPTION_KEY dengan Fernet dan cara menaruhnya di .env.
6. JANGAN jalankan migrate dulu: tulis model User minimal di apps/accounts/models.py
   (AbstractUser + role + must_change_password) agar migrate pertama sudah memakai user kustom.
   Lalu beri perintah makemigrations, migrate, createsuperuser, runserver, dan git init.
7. Jika mysqlclient gagal dipasang di Windows, beri alternatif PyMySQL lengkap.
Akhiri dengan daftar periksa "tahap 0 selesai bila..." dan tree folder yang diharapkan.
```

---

## Tahap 1: Akun, peran, kelas, dan login

Tempel PRD bagian 4, 4.1, 5.10, dan 8 (baris User, StudentProfile, SchoolClass).

```
TAHAP 1: Akun dan peran.
Konteks: tree + settings.py + accounts/models.py saya: [tempel].
Buat:
1. Model: User (role siswa/guru_bk/admin, must_change_password), StudentProfile
   (user 1-1, school_class FK, consent_at, consent_version), SchoolClass (name, school_year,
   join_code unik, owner FK Guru BK, is_active) di app school.
2. Mixin RBAC: RoleRequiredMixin (siswa/guru_bk/admin) dan OwnerQuerysetMixin yang selalu
   memfilter queryset; akses yang tidak berhak menghasilkan 404.
3. Halaman /masuk/ (satu login untuk tiga aktor, redirect ke dashboard sesuai peran),
   /keluar/ (POST), /akun/ganti-password/ (paksa ganti saat must_change_password=True).
4. /daftar/ untuk siswa: kode kelas valid dan aktif, alias unik, password minimal 8 karakter,
   kotak centang persetujuan wajib (simpan consent_at dan consent_version dari SiteSetting
   sementara pakai konstanta). TANPA nama lengkap, NISN, alamat, atau surel.
5. Dashboard kosong untuk /siswa/, /guru/, /admin-panel/ yang hanya bisa dibuka perannya.
6. Batas login (django-axes) dan masa sesi: siswa 60 menit, guru/admin 30 menit tanpa aktivitas.
7. Management command seed_users (idempoten): 1 admin, 1 guru_bk, 1 kelas dengan join_code,
   2 siswa dummy.
8. Tes otomatis (django.test): siswa tidak bisa membuka /guru/ dan /admin-panel/, guru tidak
   bisa membuka /admin-panel/, kode kelas salah menolak registrasi.
Beri perintah migrasi dan daftar periksa login tiga akun.
```

---

## Tahap 2: Fondasi konten

Tempel PRD bagian 8 (model konten), 5.2 sampai 5.4, dan 3.

```
TAHAP 2: Model konten dan seed dummy.
Konteks: tree + models yang sudah ada: [tempel].
1. Model (lengkap dengan Meta, __str__, ordering, verbose_name Indonesia, field is_published,
   order, created_at, updated_at): Emotion, SituationCard, SituationEmotion, PauseStep,
   ReflectionQuestion, Strategy, EmotionStrategy, BKContact, EmergencyResource, PageContent,
   SiteSetting, AuditLog, PageStat.
   SiteSetting: school_name, consent_text, consent_version, journal_retention_days (default 180),
   feedback_enabled. AuditLog: actor, action, model, object_id, timestamp (TANPA isi data pribadi).
2. Management command seed_dummy (idempoten): 8 emosi (senang, sedih, marah, takut, kecewa,
   malu, cemas ringan, bangga) lengkap dengan deskripsi, ciri umum, contoh; 6 kartu situasi
   beserta opsi emosi dan educational_note yang tidak menghakimi; 5 strategi; 4 langkah jeda;
   4 pertanyaan refleksi; halaman Privasi, Batas Layanan, Tentang; kontak BK placeholder
   (is_placeholder=True). Bahasa sederhana dan sesuai usia kelas X.
3. Daftarkan model konten di Django Admin (list_display, search, prepopulated slug, inline
   SituationEmotion) HANYA sebagai jalur darurat superuser.
Beri perintah migrasi dan daftar periksa data muncul di Django Admin.
```

---

## Tahap 3: Antarmuka publik

Tempel PRD bagian 5.1 sampai 5.4, 5.6, 5.6a, 5.7, dan 9 (baris publik).

```
TAHAP 3: Halaman publik.
Konteks: tree + models: [tempel].
1. templates/base.html (lang="id", navbar mobile-first, tombol "Butuh bicara dengan seseorang?"
   permanen ke /bantuan/, skip-link, footer, tombol Masuk/Daftar atau menu akun sesuai peran),
   static/css/site.css dengan variabel warna kontras AA. Jelaskan cara menaruh Bootstrap 5
   LOKAL (tanpa CDN).
2. View, URL, template: / (beranda: tujuan, privasi singkat, tombol Mulai tanpa login/Masuk/
   Daftar), /kenali-emosi/ dan /kenali-emosi/<slug>/, /kartu-situasi/ dan /<id>/ (pilihan
   emosi diproses di JS, umpan balik edukatif tanpa benar/salah menghakimi, tombol Lewati),
   /jeda/ (langkah bertahap + penghitung napas, hormati prefers-reduced-motion),
   /strategi/, /bantuan/ (BKContact, EmergencyResource, penanda "akan dilengkapi sekolah" bila
   is_placeholder, penjelasan bukan layanan darurat), /halaman/<slug>/.
3. Tampilkan hanya konten is_published=True, urut menurut order. Halaman 404/500 kustom yang
   juga memuat tombol bantuan.
4. Middleware PageStat: hitung kunjungan per halaman per hari tanpa IP, user agent, atau cookie;
   abaikan /admin, /static, dan area login.
Beri daftar periksa lebar 360 px dan navigasi keyboard.
```

---

## Tahap 4: Refleksi dan CRUD siswa

Tempel PRD bagian 5.5, 5.11, 8 (JournalEntry, HelpRequest), 9 (rute siswa), 11, dan 11.1.

```
TAHAP 4: Lembar refleksi dan CRUD aktor Siswa.
Konteks: tree + file terkait (accounts, reflection, templates/base): [tempel].
1. Model JournalEntry (student FK User, entry_date, situation, emotion FK opsional,
   intensity 1-5 opsional, need, chosen_strategy FK opsional, note TERENKRIPSI,
   shared_with_teacher bool default False, shared_at, created_at, updated_at) dan HelpRequest
   (student FK, message opsional <=500, preferred_time, status Baru/Dibaca/Dijadwalkan/Selesai,
   teacher_note TERENKRIPSI, handled_by FK, created_at, updated_at).
   Buat EncryptedTextField kustom (Fernet, kunci dari .env) lengkap dengan cara menanganinya
   saat kunci tidak ada.
2. /refleksi/: 4 langkah (situasi, emosi dan kekuatan, kebutuhan, respons), tiap langkah dapat
   dilewati. Mode Latihan (tanpa login): jawaban hanya di variabel JS, tanpa fetch/XHR/form POST
   dan tanpa localStorage; cetak dan unduh .txt dibuat di browser (Blob). Mode Jurnal (login):
   tombol "Simpan ke jurnal saya" opsional. Tampilkan peringatan awal sesuai mode (jawaban tidak
   tersimpan / tersimpan pribadi) dan pesan keselamatan tetap.
3. CRUD jurnal (CBV list/create/update/delete) di /siswa/jurnal/...: daftar milik sendiri
   (terbaru dulu, filter bulan dan emosi), detail, ubah ("diubah pada"), hapus dengan halaman
   konfirmasi (hard delete), sakelar "Bagikan ke Guru BK" per entri dengan keterangan siapa yang
   bisa membaca, ekspor jurnal sendiri (teks/cetak). Semua view memakai OwnerQuerysetMixin.
4. CRUD permintaan bantuan di /siswa/permintaan/...: create (pesan opsional), read (daftar dan
   status), update hanya selama status Baru, delete (tarik permintaan).
5. /siswa/profil/: ubah alias, ganti password, Hapus Akun (konfirmasi password; hapus profil,
   jurnal, dan permintaan milik siswa).
6. Pernyataan tetap di area jurnal: "Jurnal ini bukan pemantauan. Jika kamu merasa tidak aman,
   hubungi guru BK sekarang."
7. Tes otomatis: siswa A tidak bisa membuka/ubah/hapus entri siswa B (404); kolom note di DB
   tidak berupa teks asli; hapus akun menghapus semua baris terkait; entri yang belum dibagikan
   tidak muncul untuk guru.
Beri perintah migrasi dan cara membuktikan di DevTools tab Network bahwa Mode Latihan tidak
mengirim jawaban.
```

---

## Tahap 5: Dashboard Guru BK

Tempel PRD bagian 5.9, 5.12, dan 9 (rute /guru/).

```
TAHAP 5: Dashboard Guru BK dengan CRUD.
Konteks: tree + file terkait: [tempel].
Semua view memakai RoleRequiredMixin(guru_bk); data siswa dibatasi pada kelas milik guru itu.
1. CRUD konten generik di /guru/konten/<jenis>/ (daftar, tambah, ubah, hapus dengan konfirmasi)
   untuk: emosi, kartu situasi (+ inline opsi emosi), strategi, langkah jeda, pertanyaan refleksi,
   kontak BK, rujukan darurat, halaman statis. Status draf/terbit, kolom urutan, arsip sebagai
   alternatif hapus, dan penolakan hapus yang punya relasi dengan pesan penjelas.
2. CRUD kelas di /guru/kelas/: nama, tahun ajaran, aktif; kode gabung acak yang bisa dibuat
   ulang atau dinonaktifkan; kelas yang masih berisi siswa hanya bisa dinonaktifkan.
3. /guru/siswa/: daftar alias dan status siswa kelas; reset password sementara
   (must_change_password), nonaktifkan, pindah kelas, hapus akun (dicatat AuditLog tanpa isi).
4. /guru/jurnal-dibagikan/: READ-ONLY untuk entri shared_with_teacher=True siswa kelasnya,
   dengan penanda "sudah dibaca"; entri yang dicabut siswa langsung hilang. Tidak ada update
   atau delete.
5. /guru/permintaan/: daftar dengan filter status, detail, update status dan teacher_note
   (terenkripsi).
6. /guru/ringkasan/: jumlah siswa aktif, entri per minggu, sebaran emosi agregat, HANYA
   tampil bila siswa >= 5.
7. Catat AuditLog untuk setiap create/update/delete konten dan akun (tanpa isi).
8. Sistem TIDAK memberi skor, peringkat risiko, atau notifikasi otomatis dari isi jurnal.
9. Tes otomatis: guru lain tidak bisa melihat siswa/kelas guru ini; guru tidak bisa membuka
   entri yang tidak dibagikan; hapus konten yang dipakai relasi ditolak.
Beri daftar periksa untuk tiap operasi CRUD.
```

---

## Tahap 6: Dashboard Admin

Tempel PRD bagian 5.13, 11.1, dan 9 (rute /admin-panel/).

```
TAHAP 6: Dashboard Admin dengan CRUD.
Konteks: tree + file terkait: [tempel].
Semua view memakai RoleRequiredMixin(admin).
1. CRUD akun Guru BK di /admin-panel/guru/ (buat dengan password sementara, lihat, ubah,
   nonaktifkan, hapus, reset password; must_change_password=True).
2. /admin-panel/siswa/: daftar (alias, kelas, status), aktifkan/nonaktifkan, hapus. TIDAK ada
   tampilan isi jurnal atau teacher_note di mana pun.
3. /admin-panel/pengaturan/: CRUD SiteSetting (nama sekolah, teks persetujuan dan versinya,
   masa retensi jurnal, saklar umpan balik, kontak Admin). Registrasi siswa memakai
   consent_text dan consent_version dari sini.
4. Moderasi konten: sunting atau sembunyikan konten dan halaman statis.
5. /admin-panel/audit/: daftar AuditLog dengan filter dan ekspor CSV (tanpa data pribadi).
6. Management command purge_expired: hapus jurnal yang melewati journal_retention_days sejak
   updated_at dan akun siswa nonaktif > 12 bulan; tombol/halaman untuk menjalankannya manual;
   jadwal Windows Task Scheduler di Laragon.
7. Pastikan JournalEntry dan HelpRequest TIDAK terdaftar di Django Admin, dan URL Django Admin
   memakai prefiks rahasia dari .env.
8. Tes otomatis: admin tidak punya view yang menampilkan note/teacher_note; purge_expired
   menghapus yang kedaluwarsa dan menyisakan yang masih berlaku.
Beri daftar periksa tiap operasi CRUD Admin.
```

---

## Tahap 7: Pengujian dan umpan balik

Tempel PRD bagian 1.2, 5.8, dan 13.

```
TAHAP 7: Instrumen uji dan pengujian.
Konteks: tree + file terkait: [tempel].
1. Model FeedbackSession, FeedbackAnswer, TaskObservation (tanpa identitas; session_code acak).
2. /umpan-balik/ (publik, hanya bila SiteSetting.feedback_enabled): 10 butir SUS skala 1-5
   (teks Indonesia), butir kemudahan membaca/navigasi, saran teks dengan peringatan "jangan
   menulis nama atau masalah pribadi".
3. Guru BK mencatat TaskObservation (5 tugas uji, success, catatan) di /guru/observasi/.
4. /admin-panel/umpan-balik/: daftar, hapus, ekspor CSV beserta skor SUS terhitung (tulis
   rumus SUS lengkap dan cara kategorinya).
5. Suite tes otomatis yang merangkum matriks CRUD PRD 4.1: untuk tiap entitas dan peran, uji
   operasi yang diizinkan sukses dan yang tidak diizinkan ditolak (404/403). Tulis dalam satu
   file tes terstruktur dan cara menjalankannya.
6. Lembar uji manual 3 akun (siswa, guru, admin) dan skrip audit privasi: cek kolom catatan
   di HeidiSQL, request jaringan Mode Latihan, hapus akun siswa.
Beri daftar periksa sesuai tabel pengujian bagian 13.
```

---

## Tahap 8: Hardening dan rilis

Tempel PRD bagian 6, 11, dan 13.

```
TAHAP 8: Hardening dan persiapan rilis.
Konteks: settings.py dan struktur akhir saya: [tempel], template utama: [tempel].
1. Audit aksesibilitas template saya (kontras, label form, alt text, fokus terlihat, ukuran
   sentuh 44 px) beserta perbaikannya.
2. Pengaturan produksi: DEBUG=False, ALLOWED_HOSTS, SECURE_SSL_REDIRECT, cookie sesi dan CSRF
   secure, X_FRAME_OPTIONS=DENY, Content-Security-Policy dasar, password hasher kuat, URL
   Django Admin rahasia.
3. Jalankan `manage.py check --deploy` dan jelaskan perbaikan tiap peringatan.
4. Kinerja: kompresi gambar WebP, collectstatic, ukuran halaman < 500 KB, uji Lighthouse.
5. Backup: skrip mysqldump Windows terenkripsi dengan rotasi 30 hari; panduan menyimpan
   FIELD_ENCRYPTION_KEY di tempat terpisah dari backup.
6. README.md (instal dari nol di Laragon) dan panduan singkat untuk Guru BK dan Admin.
7. Panduan deploy sederhana (VPS Gunicorn + Nginx, atau hosting kampus).
Beri daftar periksa akhir sesuai bagian 13 PRD.
```

---

## Prompt Perbaikan Error (pakai kapan saja)

```
Saya mengerjakan DIRI+ (Django 5.2, MySQL Laragon, 3 aktor siswa/guru_bk/admin). Di tahap [X]
saya mendapat error ini:
[tempel traceback LENGKAP]
File terkait: [tempel isi file]
Perintah yang saya jalankan: [tulis]
Jelaskan penyebabnya singkat, lalu beri perbaikan berupa file/perintah lengkap.
Jangan mengubah aturan wajib pada Blok Konteks dan jangan mengubah hal lain.
```

---

## Yang Perlu Kamu Lakukan

### Persiapan (sekali di awal)

- [ ] Pasang **Laragon Full**, **Python 3.12**, dan **Git**. Pastikan `python --version` dan `git --version` jalan di terminal.
- [ ] Jalankan Laragon (*Start All*) dan buat database `diri_plus` (utf8mb4_unicode_ci) lewat HeidiSQL.
- [ ] Simpan Blok Konteks dan PRD v2.0 di satu file teks supaya mudah ditempel.
- [ ] Buat repository Git lokal (jika memakai GitHub, pilih **privat**).

### Setiap tahap

1. Chat baru, lalu Blok Konteks, prompt tahap, dan tempel `tree` serta file terbaru.
2. Salin tiap file ke path yang benar di `C:\laragon\www\diri_plus`, jalankan perintahnya, lalu cek daftar periksa.
3. Jika lolos, `git commit` dengan nama tahap. Jika error, pakai Prompt Perbaikan Error.
4. Pada tahap 4, 5, dan 6, **jalankan tes otomatis dan uji manual dengan 3 akun**. Fokus ke hak akses: siswa A tidak boleh membuka data siswa B.

### Hal yang tidak bisa diwakili AI

- **Konten BK harus ditelaah manusia.** Deskripsi emosi, kartu situasi, dan strategi buatan AI perlu kamu periksa dan sebaiknya ditelaah dosen atau guru BK.
- **Kontak BK dan rujukan darurat harus dari sumber resmi sekolah.** Isi lewat dashboard, jangan memakai angka karangan AI.
- **Simpan `FIELD_ENCRYPTION_KEY` dengan aman.** Kunci hilang berarti seluruh catatan jurnal tidak bisa dibaca lagi. Jangan tempel `.env` ke chat.
- **Verifikasi privasi sendiri.** Buka DevTools, tab Network, saat Mode Latihan. Cek juga tabel di HeidiSQL bahwa catatan jurnal tampak acak.
- **Izin sekolah dan persetujuan wali wajib ada sebelum akun siswa nyata dibuka.** Kalau belum ada, uji hanya dengan data dummy atau Mode Latihan.

### Sebelum dikumpulkan ke dosen

- [ ] Revisi proposal bagian 1.6, 2.7, dan 3.4 agar selaras dengan PRD (jurnal opt-in, akun siswa dengan data minimal, tata kelola data di bagian 11.1 PRD).
- [ ] Tambahkan tangkapan layar prototipe sebagai lampiran sketsa antarmuka.
