# PRD DIRI+

**Product Requirements Document — Website Interaktif Pengenalan Emosi dan Refleksi Diri Siswa Kelas X SMA**

Versi 2.1 (sinkronisasi dengan implementasi proyek dan kebijakan akun Admin-provisioned) · 1 Desember 2026 · Penyusun: Iqbal Hari Saputra (2411080121) · Turunan dari Proposal UTS Pengembangan Teknologi BK, UIN Raden Intan Lampung

## 1. Ringkasan Produk

DIRI+ (Diri, Identifikasi emosi, Respons adaptif, Introspeksi/refleksi) adalah website responsif berbahasa Indonesia yang membantu siswa kelas X SMA mengenali emosi dan berlatih refleksi diri sebagai pelengkap layanan bimbingan pribadi. Sistem memiliki tiga aktor, yaitu **Siswa**, **Guru BK**, dan **Admin**. Akun siswa disediakan oleh Admin; siswa tidak mendaftar sendiri. Setiap aktor memiliki hak akses dan operasi CRUD pada data yang menjadi tanggung jawabnya. Versi dokumen ini menyelaraskan kebutuhan produk dengan implementasi proyek yang sudah berjalan, tanpa menganggap seluruh kriteria penerimaan telah lulus.

**Posisi produk:** media psikoedukasi dan latihan awal. DIRI+ bukan alat diagnosis, bukan konseling darurat, dan bukan pengganti guru BK.

**Baseline implementasi per 1 Desember 2026:** proyek Django 5.2 pada Windows/Laragon sudah berjalan; pengguna melaporkan pemeriksaan `python manage.py check` bersih dan `python manage.py test` menghasilkan **70 tes lulus** pada iterasi pertama Tahap 7. Empat tes RBAC tambahan pada iterasi setelahnya belum memiliki hasil eksekusi terkonfirmasi dan tidak dihitung dalam angka 70. Hasil tersebut membuktikan tes otomatis yang tersedia lulus, bukan bukti bahwa seluruh operasi CRUD, semua matriks RBAC, audit privasi manual, atau kesiapan rilis telah dibuktikan.

### 1.1 Tujuan

1. Menyediakan materi pengenalan emosi, kartu situasi, latihan jeda, dan lembar refleksi yang mudah dipakai di telepon genggam.
2. Memberi siswa ruang pribadi untuk menyimpan, mengubah, dan menghapus jurnal refleksi miliknya sendiri.
3. Memberi Guru BK alat untuk mengelola konten, kelas, dan permintaan bantuan yang diajukan siswa secara sukarela.
4. Memberi Admin kendali atas akun, pengaturan sistem, dan keamanan.
5. Menjaga privasi: data minimal, jurnal pribadi secara bawaan, dan hanya terbaca guru bila siswa membagikannya.
6. Mendukung uji fungsi dan uji pengguna terbatas sesuai Bab 3.6 proposal.

### 1.2 Indikator Keberhasilan (bukan klaim efektivitas klinis)

| Indikator | Target awal |
| --- | --- |
| Keberhasilan 5 tugas uji pengguna siswa (cari materi emosi, buka kartu situasi, selesaikan refleksi, temukan strategi, temukan kontak BK) | ≥ 80% tugas selesai tanpa bantuan berlebihan |
| Skor kemudahan penggunaan (SUS) | ≥ 68 (di atas rata-rata) |
| Uji fungsi dan CRUD | 100% fitur inti dan seluruh operasi pada matriks CRUD (4.1) lolos |
| Uji hak akses | 0 pelanggaran: siswa tidak dapat membuka data siswa lain; guru tidak dapat membuka jurnal yang tidak dibagikan; Admin tidak dapat membaca isi jurnal lewat antarmuka |
| Waktu muat halaman di jaringan 3G cepat | ≤ 3 detik untuk halaman utama |
| Audit etika dan privasi | Catatan jurnal terenkripsi di database; hapus akun menghapus seluruh data siswa; tidak ada nama lengkap atau NISN tersimpan |

## 2. Keputusan Arsitektur Kunci

| Keputusan | Pilihan | Alasan |
| --- | --- | --- |
| Aktor | Tiga: **Siswa, Guru BK, Admin**; satu model pengguna kustom dengan field `role` | CRUD berbasis peran; sederhana dan mudah diuji |
| Akun siswa | Dibuat oleh Admin dari dashboard; Admin memilih alias dan kelas, sistem membuat password sementara acak yang ditampilkan satu kali. Siswa wajib mengganti password dan menyetujui informasi penggunaan data sebelum menggunakan area jurnal. `/daftar/` hanya menampilkan informasi bahwa akun disediakan sekolah. Tidak menyimpan nama lengkap, NISN, alamat, atau surel siswa | Akun dapat dikendalikan sekolah dan proses persetujuan tetap dilakukan oleh siswa sendiri |
| Jawaban refleksi | **Mode Latihan** (bawaan, tanpa login): hanya di browser, tidak disimpan. **Mode Jurnal** (login): tersimpan di server hanya bila siswa menekan Simpan | Selaras proposal 2.7: penyimpanan dibuka setelah tujuan, durasi, akses, penghapusan, dan persetujuan ditetapkan (lihat 11.1) |
| Privasi jurnal | Pribadi secara bawaan; catatan dienkripsi di database; guru hanya melihat entri yang dibagikan siswa | Kerahasiaan sesuai prinsip BK |
| Otorisasi | RBAC di sisi server: mixin pada view, queryset selalu difilter pemilik/kelas | Mencegah akses antar akun |
| Antarmuka CRUD | Halaman dashboard buatan sendiri (list, tambah, ubah, hapus) untuk tiap aktor; Django Admin hanya jalur darurat superuser | CRUD dapat didemonstrasikan dan diuji |
| Rendering | Server-side (Django Templates) + JavaScript ringan | Cepat di perangkat murah; fullstack dalam satu proyek |
| Statistik | Agregat anonim kunjungan; ringkasan kelas hanya tampil bila ≥ 5 siswa | Mencegah identifikasi individu |
| Akses offline | Lembar kerja cetak dan, opsional, PWA tahap lanjut | Proposal 2.4: digital hanya pilihan pendukung |

## 3. Ruang Lingkup

### 3.1 Dalam Lingkup (MVP)

Beranda dan petunjuk, Kenali Emosi, Kartu Situasi, Jeda sebelum Merespons, Lembar Refleksi (mode Latihan dan mode Jurnal), Ringkasan Strategi, Hubungi Guru BK, halaman informasi; login tiga aktor; penyediaan akun siswa oleh Admin (tanpa pendaftaran mandiri); CRUD jurnal dan permintaan bantuan oleh siswa; CRUD konten, kelas, siswa kelas, dan tindak lanjut oleh Guru BK; CRUD akun dan pengaturan oleh Admin; formulir umpan balik uji; observasi tugas; statistik agregat.

### 3.2 Di Luar Lingkup

Diagnosis atau skor psikologis; klasifikasi atau deteksi risiko otomatis (termasuk pemindaian kata kunci pada jurnal); chatbot/AI yang menafsirkan curhat; forum atau fitur sosial antar siswa; pengiriman jurnal otomatis ke guru tanpa tindakan siswa; aplikasi mobile native.

## 4. Pengguna dan Peran

| Aktor | Akun | Area akses | Kebutuhan utama |
| --- | --- | --- | --- |
| **Siswa** | Dibuat Admin dengan alias, kelas, dan password sementara; siswa mengganti password serta memberi persetujuan penggunaan data sendiri pada login awal | Halaman publik dan `/siswa/` | Belajar emosi, menulis jurnal pribadi, meminta bantuan bila ingin |
| **Guru BK** | Dibuat oleh Admin; password sementara wajib diganti saat login pertama | `/guru/` | Mengelola konten dan kelas miliknya, mengelola siswa di kelasnya, menanggapi permintaan bantuan, membaca jurnal yang dibagikan siswa |
| **Admin** | Dibuat saat instalasi melalui `createsuperuser` | `/admin-panel/` | Mengelola akun Guru BK dan siswa, kelas lintas guru, pengaturan, audit, retensi, serta umpan balik |

Pengunjung tanpa login tetap dapat memakai halaman publik dan Mode Latihan. URL `/daftar/` tidak membuat akun; halaman tersebut hanya menjelaskan bahwa akun siswa harus diminta dari Admin sekolah.

**Persona hipotetis:** siswa kelas X, memakai telepon genggam, menginginkan materi ringkas, tidak ingin jawabannya diketahui teman, kuota terbatas.

### 4.1 Matriks CRUD per Aktor

C = Create, R = Read, U = Update, D = Delete. Tanda — berarti tidak ada akses.

| Entitas | Siswa | Guru BK | Admin |
| --- | --- | --- | --- |
| Akun siswa | R/U profil sendiri; D akun sendiri setelah konfirmasi password | R siswa kelasnya; U reset password sementara/nonaktifkan/pindah kelas; D sesuai kebutuhan yang sah dan dicatat | C akun melalui panel, R, U aktif/nonaktif, D |
| Akun Guru BK | — | R/U profil sendiri dan ganti password | C, R, U (termasuk reset password), D |
| Akun Admin | — | — | R/U profil sendiri melalui mekanisme akun |
| Kelas dan kode gabung | — (kelas ditetapkan Admin; siswa tidak mengelola kode) | C, R, U, D kelas miliknya; kelas berisi siswa hanya dapat dinonaktifkan; dapat membuat ulang/menonaktifkan kode | R, U, D semua kelas; kelas berisi siswa tidak dapat dihapus |
| Jurnal Refleksi | C, R, U, D (milik sendiri) | R (hanya entri yang sedang dibagikan siswa kelasnya); tidak boleh U/D | — (tanpa akses isi) |
| Permintaan Bantuan | C, R, D (milik sendiri); U selama status Baru | R, U (status dan catatan tindak lanjut) untuk siswa kelasnya | Hanya ringkasan jumlah/status; tidak dapat membaca pesan atau catatan tindak lanjut |
| Emosi, Kartu Situasi, Strategi, Langkah Jeda, Pertanyaan Refleksi | R konten terbit | C, R, U, D | R, U, D untuk moderasi melalui panel |
| Kontak BK, Rujukan Darurat, Halaman Statis | R konten terbit | C, R, U, D | C, R, U, D |
| Umpan balik uji dan observasi tugas | C formulir anonim | C, R observasi tugas miliknya | R, D, ekspor CSV |
| Pengaturan situs | — | — | R/U pengaturan tunggal; perubahan dicatat dalam audit |
| Log audit | — | R aksi milik sendiri bila tersedia di dashboard Guru BK | R dan ekspor |

**Catatan kebijakan akun:** kode gabung kelas tetap dikelola Guru BK sebagai atribut kelas, tetapi bukan mekanisme pendaftaran siswa pada versi ini. Siswa baru dimasukkan ke kelas oleh Admin ketika akun dibuat.

## 5. Kebutuhan Fungsional

Prioritas: **P0** wajib MVP, **P1** penting, **P2** opsional.

### 5.1 Beranda dan Petunjuk (P0)

- FR-01: Menampilkan tujuan DIRI+, cara pakai singkat, dan pernyataan batas layanan.
- FR-02: Menampilkan ringkasan privasi (data apa yang disimpan dan siapa yang dapat membacanya) serta tombol **Mulai tanpa login** dan **Masuk**. Informasi akun siswa disediakan Admin sekolah; pengunjung tidak ditawari pendaftaran mandiri.
- FR-03: Tombol "Butuh bicara dengan seseorang?" tampil permanen di header/footer semua halaman.

### 5.2 Kenali Emosi (P0)

- FR-04: Daftar kartu emosi dasar (misal: senang, sedih, marah, takut, kecewa, malu, cemas ringan, bangga) dengan deskripsi, ciri umum, dan contoh.
- FR-05: Setiap kartu memuat pesan bahwa setiap orang dapat merasakan hal berbeda.
- FR-06: Halaman detail emosi dengan penjelasan singkat dan tautan ke strategi yang relevan.

### 5.3 Kartu Situasi (P0)

- FR-07: Daftar kartu situasi sehari-hari (kritik, salah paham, gugup presentasi, nilai tidak sesuai harapan, dll.).
- FR-08: Siswa memilih satu atau lebih kemungkinan emosi dari pilihan; sistem menampilkan umpan balik edukatif tanpa penilaian benar/salah yang menghakimi ("Banyak orang bisa merasakan ini, dan orang lain mungkin merasakan hal berbeda").
- FR-09: Pemilihan siswa diproses di browser dan tidak dikirim ke server.
- FR-10: Tombol "Lewati" dan "Kartu berikutnya".

### 5.4 Jeda sebelum Merespons (P0)

- FR-11: Panduan bertahap: berhenti sejenak, perhatikan napas, beri nama emosi, pertimbangkan pilihan.
- FR-12: Penghitung napas sederhana (animasi CSS/JS) dengan opsi mengurangi gerakan (menghormati `prefers-reduced-motion`).

### 5.5 Lembar Refleksi (P0)

- FR-13: Empat langkah: situasi, emosi dan kekuatannya, kebutuhan, respons yang bisa dipilih. Setiap langkah dapat dilewati.
- FR-14: **Mode Latihan** (bawaan, tanpa login): jawaban hanya ada di memori halaman, tanpa request ke server dan tanpa `localStorage`. Siswa dapat mencetak atau mengunduh hasilnya sendiri; semuanya hilang saat halaman ditutup.
- FR-15: **Mode Jurnal** (siswa login): tombol "Simpan ke jurnal saya" bersifat opsional. Tanpa menekannya, tidak ada yang tersimpan. Operasi CRUD jurnal diatur di 5.11.
- FR-16: Pesan tetap di lembar refleksi: "Jika kamu merasa tidak aman atau sangat tertekan, segera hubungi guru BK atau orang dewasa tepercaya", disertai tautan ke halaman bantuan.
- FR-17: Peringatan sebelum memulai yang menyebut mode aktif: "Jawabanmu tidak tersimpan" (Latihan) atau "Akan tersimpan di jurnal pribadimu dan hanya kamu yang bisa membacanya, kecuali kamu membagikannya" (Jurnal).

### 5.6 Ringkasan Strategi (P0)

- FR-18: Pilihan strategi (menulis, jeda aman, napas perlahan, berbicara dengan orang tepercaya, meminta bantuan) dari tabel `Strategy`.
- FR-19: Siswa memilih satu langkah praktis yang ingin dicoba; ditampilkan sebagai kartu ringkasan yang dapat dicetak.
- FR-20: Pernyataan bahwa strategi tidak menggantikan bantuan profesional.

### 5.6a Hubungi Guru BK (P0)

- FR-21: Menampilkan kontak resmi layanan BK (ruang BK, jam layanan, nomor/surel resmi sekolah) yang diisi admin.
- FR-22: Tidak menampilkan kontak pribadi tanpa izin; bila kontak belum diisi, tampil penanda "akan dilengkapi sekolah".
- FR-23: Daftar rujukan bantuan darurat resmi yang dikelola admin dan diverifikasi sebelum rilis.
- FR-24: Penjelasan bahwa website bukan layanan konseling darurat.

### 5.7 Halaman Informasi (P0)

- FR-25: Halaman Privasi, Batas Layanan, Tentang DIRI+, dan Aksesibilitas (konten dari model `PageContent`).

### 5.8 Umpan Balik Uji Pengguna (P1)

- FR-26: Formulir anonim berisi 10 butir SUS (skala 1–5), kemudahan membaca/navigasi, dan saran teks bebas.
- FR-27: Pencatatan keberhasilan 5 tugas uji oleh pengamat melalui admin (bukan oleh siswa) tanpa nama.
- FR-28: Ekspor hasil agregat (CSV) dari admin, dengan skor SUS terhitung otomatis.
- FR-29: Formulir dapat diaktifkan/dinonaktifkan admin (hanya aktif saat uji).

### 5.9 Pengelolaan Konten oleh Guru BK (P0)

- FR-30: CRUD emosi, kartu situasi beserta opsi emosinya, langkah jeda, pertanyaan refleksi, strategi, kontak BK, rujukan darurat, dan halaman statis lewat dashboard `/guru/konten/` (daftar, tambah, ubah, hapus dengan konfirmasi).
- FR-31: Status draf/terbit dan kolom urutan tampil untuk setiap konten; arsip (kembali ke draf) tersedia sebagai alternatif hapus.
- FR-32: Konten yang sudah terbit dan terhubung ke data lain (misalnya emosi yang dipakai kartu situasi) tidak dapat dihapus sebelum relasinya dilepas; sistem menampilkan pesan penjelas.
- FR-33: Riwayat perubahan (siapa, kapan, aksi) tercatat di log audit.
- FR-34: Dasbor statistik agregat kunjungan per halaman per hari.

### 5.10 Autentikasi, Penyediaan Akun, dan Otorisasi (P0)

- FR-35: Satu halaman Masuk (`/masuk/`) untuk ketiga aktor; setelah login pengguna diarahkan ke dashboard sesuai peran.
- FR-36: Pendaftaran mandiri siswa dinonaktifkan. GET `/daftar/` hanya menampilkan halaman informasi bahwa akun disediakan Admin; endpoint ini tidak membuat akun dan tidak menyimpan data registrasi. Admin membuat akun melalui `/admin-panel/siswa/baru/` dengan alias dan kelas aktif. Sistem membuat password sementara acak dan menampilkannya satu kali setelah akun berhasil dibuat. Data siswa tetap minimal: tanpa nama lengkap, NISN, alamat, atau surel.
- FR-37: Akun Guru BK dibuat Admin dengan password sementara yang wajib diganti saat login pertama. Admin juga membuat akun siswa; akun siswa ditandai `must_change_password=True`. Siswa mengganti password terlebih dahulu, lalu membaca dan menyetujui teks penggunaan data aktif sebelum memakai area siswa/jurnal. Persetujuan dicatat hanya setelah tindakan siswa sendiri melalui `consent_at` dan `consent_version`.
- FR-38: Password siswa direset oleh Guru BK kelasnya menjadi password sementara yang wajib diganti; password Guru BK direset oleh Admin melalui pengubahan password akun. Proses reset tidak boleh mengungkap password lama.
- FR-39: Otorisasi per peran di setiap view. Akses ke data milik aktor lain dijawab 404 agar keberadaan data tidak terungkap.
- FR-40: Batas percobaan login (`django-axes`); sesi berakhir otomatis setelah 60 menit tanpa aktivitas untuk siswa dan 30 menit untuk Guru BK dan Admin.
- FR-41: Siswa tetap dapat memakai fitur publik tanpa login.

### 5.11 Aktor Siswa: CRUD (P0)

Entitas utama: Jurnal Refleksi, Permintaan Bantuan, dan profil.

- FR-42 (Create jurnal): dari lembar refleksi atau form `/siswa/jurnal/baru/`. Kolom: tanggal, situasi, emosi, intensitas 1–5, kebutuhan, respons/strategi yang dipilih, dan catatan bebas. Semua kolom kecuali tanggal bersifat opsional.
- FR-43 (Read jurnal): daftar jurnal milik sendiri (terbaru dulu, filter bulan dan emosi) dan halaman detail; hanya pemilik yang dapat membuka.
- FR-44 (Update jurnal): ubah isi entri kapan saja; tampil keterangan "diubah pada …".
- FR-45 (Delete jurnal): hapus entri dengan konfirmasi; penghapusan permanen, tanpa tempat sampah di server.
- FR-46 (Bagikan): sakelar "Bagikan ke Guru BK" per entri, mati secara bawaan, dapat dicabut kapan saja, dengan keterangan jelas siapa yang bisa membaca.
- FR-47 (Permintaan Bantuan): Create lewat form singkat (pesan opsional maksimal 500 karakter, waktu yang diinginkan); Read daftar permintaan dan statusnya (Baru, Dibaca, Dijadwalkan, Selesai); Update selama status Baru; Delete (tarik permintaan) kapan saja.
- FR-48 (Profil): ubah alias dan password; **Hapus Akun** menghapus profil, seluruh jurnal, dan permintaan bantuan milik siswa setelah konfirmasi password.
- FR-49: Ekspor jurnal sendiri ke berkas teks atau cetak.
- FR-50: Pernyataan tetap di area jurnal: "Jurnal ini bukan pemantauan. Jika kamu merasa tidak aman, hubungi guru BK sekarang."

### 5.12 Aktor Guru BK: CRUD (P0)

- FR-51 (Kelas): CRUD kelas (nama, tahun ajaran, aktif/nonaktif) dan kode gabung acak yang dapat dibuat ulang atau dinonaktifkan. Kelas yang masih berisi siswa tidak dapat dihapus, hanya dinonaktifkan.
- FR-52 (Siswa di kelasnya): Read daftar alias dan status; Update: reset password sementara, nonaktifkan, pindah kelas; Delete akun atas permintaan siswa atau wali (tercatat di log audit tanpa isi data).
- FR-53 (Konten): CRUD konten sesuai 5.9.
- FR-54 (Jurnal dibagikan): Read saja untuk entri yang dibagikan siswa kelasnya, dengan penanda "sudah dibaca". Tidak ada Update atau Delete. Entri yang dicabut siswa langsung hilang dari daftar.
- FR-55 (Permintaan Bantuan): Read dan Update status serta catatan tindak lanjut (catatan internal, tidak terbaca Admin); filter berdasarkan status.
- FR-56 (Ringkasan kelas): jumlah siswa aktif, jumlah entri per minggu, dan sebaran emosi agregat, hanya tampil bila ≥ 5 siswa agar individu tidak teridentifikasi.
- FR-57 (Kontak): CRUD kontak BK dan rujukan darurat (FR-21 sampai FR-24).
- FR-58: Sistem tidak memberi skor, peringkat risiko, atau notifikasi otomatis berdasarkan isi jurnal. Tindak lanjut selalu menjadi keputusan Guru BK.

### 5.13 Aktor Admin: CRUD (P0)

- FR-59 (Akun Guru BK): CRUD (buat, lihat, ubah, nonaktifkan, hapus) dan reset password.
- FR-60 (Akun siswa): Create oleh Admin melalui form alias dan kelas, dengan password sementara acak yang hanya ditampilkan satu kali; Read daftar alias/kelas/status; Update status aktif/nonaktif; Delete dengan konfirmasi. Admin tidak boleh melihat isi jurnal, pesan permintaan bantuan, atau catatan tindak lanjut.
- FR-61 (Pengaturan situs): CRUD nama sekolah, teks persetujuan beserta versinya, masa retensi jurnal, saklar formulir umpan balik, dan kontak Admin.
- FR-62 (Moderasi): menyunting atau menyembunyikan konten dan halaman statis.
- FR-63 (Log audit): Read dan ekspor (siapa, aksi, objek, waktu; tanpa isi data pribadi).
- FR-64 (Umpan balik uji): Read, hapus, dan ekspor CSV beserta skor SUS.
- FR-65 (Retensi): perintah terjadwal menghapus jurnal yang melewati masa retensi dan akun nonaktif lebih dari 12 bulan; dapat dijalankan manual oleh Admin.
- FR-66: Akun Admin dibuat lewat `createsuperuser`. Django Admin hanya untuk superuser sebagai jalur darurat dan tidak mendaftarkan model `JournalEntry` maupun `HelpRequest`.

### 5.14 Fitur Tahap Lanjut (P2)

- Mode cetak/lembar kerja PDF per modul untuk akses tanpa internet.
- PWA (service worker) agar materi dapat dibuka offline.
- Pilihan ukuran huruf dan kontras tinggi.
- Ilustrasi dan teks alternatif untuk seluruh gambar.

## 6. Kebutuhan Non-Fungsional

| Kategori | Persyaratan |
| --- | --- |
| Privasi | Data siswa minimal (alias, kelas, isi jurnal yang ditulis sendiri); tanpa nama lengkap, NISN, atau alamat; catatan jurnal terenkripsi di database; tanpa pelacak pihak ketiga; hapus akun menghapus seluruh data siswa |
| Otorisasi | RBAC di sisi server pada setiap view; queryset selalu difilter pemilik/kelas; uji otomatis untuk akses silang antar akun |
| Keamanan | HTTPS di produksi, password di-hash (PBKDF2/Argon2), CSRF, proteksi XSS (autoescape), batas percobaan login, URL Django Admin tidak default, `DEBUG=False`, rahasia di `.env` |
| Integritas data | Konfirmasi sebelum hapus, transaksi atomik untuk operasi multi-tabel, validasi form di sisi server |
| Kinerja | Halaman ringan (< 500 KB), aset di-host sendiri, gambar WebP |
| Aksesibilitas | Target WCAG 2.1 AA: kontras memadai, navigasi keyboard, label form, teks alternatif, ukuran sentuh ≥ 44 px |
| Responsif | Mobile-first; diuji di lebar 360 px sampai desktop |
| Bahasa | Bahasa Indonesia sederhana, tidak menghakimi, tanpa label seperti "bermasalah" atau "tidak normal" |
| Ketersediaan | Cukup untuk uji terbatas; backup database harian terenkripsi |
| Pemeliharaan | Kode terstruktur per aplikasi Django, migrasi terversi, dokumentasi setup |

## 7. Arsitektur Sistem

### 7.1 Gambaran

```
[Siswa]   [Guru BK]   [Admin]
    \         |         /
     ── HTTP(S) ───────
         |
[Browser: HTML + CSS + JS]   (Mode Latihan: jawaban hanya di sini)
         |
[Web server: Laragon Apache/Nginx; produksi: Nginx + Gunicorn]
         |
[Django 5.2]
  ├─ Auth + RBAC (role: siswa / guru_bk / admin)
  ├─ Halaman publik : emosi, situasi, jeda, strategi, bantuan
  ├─ /siswa/        : jurnal, permintaan bantuan, profil      (CRUD)
  ├─ /guru/         : konten, kelas, siswa, tindak lanjut     (CRUD)
  ├─ /admin-panel/  : akun, pengaturan, audit, retensi        (CRUD)
  └─ ORM
         |
[MySQL 8 : diri_plus]   (catatan jurnal terenkripsi Fernet; kunci di .env)
```

### 7.2 Stack Teknologi

| Lapisan | Teknologi |
| --- | --- |
| Backend | Python 3.14 pada environment pengembangan yang saat ini terverifikasi melalui log/bytecode, Django 5.2.x; versi Python harus dikunci dan dicatat sesuai virtual environment proyek |
| Autentikasi | Django auth dengan custom user `accounts.User` (field `role`), `django-axes` untuk batas login |
| Database | MySQL 8 (dari Laragon), charset `utf8mb4`, collation `utf8mb4_unicode_ci` |
| Driver DB | `mysqlclient` (alternatif jika gagal dipasang di Windows: `PyMySQL`) |
| Frontend | Django Templates, Bootstrap 5 (di-host lokal), JavaScript ringan (Alpine.js atau vanilla JS) |
| Form | `django-crispy-forms` + `crispy-bootstrap5` (opsional) |
| Enkripsi | `cryptography` (Fernet) untuk catatan jurnal dan catatan tindak lanjut |
| Konfigurasi | `python-decouple` atau `django-environ` (file `.env`) |
| Statis | WhiteNoise untuk produksi sederhana |
| Ekspor | Modul `csv` bawaan Python |
| Pengujian | `django.test` atau `pytest-django`, Lighthouse |
| Produksi (opsional) | Gunicorn + Nginx pada VPS, atau hosting kampus |

### 7.3 Struktur Proyek

```
diri_plus/
├── manage.py
├── .env                    # rahasia + FIELD_ENCRYPTION_KEY, tidak masuk Git
├── requirements.txt
├── config/                 # settings, urls, wsgi
├── apps/
│   ├── accounts/           # User (role), pembuatan akun oleh Admin, login, profil, reset password, mixin RBAC
│   ├── core/               # beranda, halaman statis, kontak BK, statistik, SiteSetting, AuditLog
│   ├── school/             # SchoolClass, kode gabung
│   ├── emotions/           # kartu emosi
│   ├── situations/         # kartu situasi dan opsi emosi
│   ├── reflection/         # langkah jeda, pertanyaan, strategi, JournalEntry, HelpRequest
│   ├── dashboard/          # view CRUD Guru BK (/guru/) dan Admin (/admin-panel/)
│   └── feedback/           # formulir uji pengguna anonim
├── templates/              # base, public/, siswa/, guru/, admin_panel/
├── static/                 # css, js, img, font (lokal)
└── docs/                   # PRD, panduan setup
```

## 8. Model Data (MySQL)

Tabel konten memiliki `is_published`, `order`, `created_at`, `updated_at`. Data pribadi siswa dibatasi pada alias, kelas, serta isi jurnal dan permintaan bantuan yang ditulis siswa sendiri; tidak ada kolom nama lengkap, NISN, atau alamat. **`AUTH_USER_MODEL` harus ditetapkan ke `accounts.User` sebelum `migrate` pertama.**

| Model | Field utama | Keterangan |
| --- | --- | --- |
| `User` (accounts) | username (alias), password hash, role (`siswa`/`guru_bk`/`admin`), is\_active, must\_change\_password, deactivated\_at | Model kustom; field bawaan `first_name`, `last_name`, dan `email` tidak digunakan/diwariskan ke skema tabel |
| `StudentProfile` | user (1–1), school\_class (FK), consent\_at nullable, consent\_version boleh kosong sebelum persetujuan | Dibuat Admin bersama akun; waktu/versi persetujuan hanya diisi setelah siswa setuju |
| `SchoolClass` | name, school\_year, join\_code (unik), owner (FK Guru BK), is\_active, join\_enabled | Kelas dan kode gabung yang dikelola Guru BK; kode tidak digunakan untuk pendaftaran mandiri pada versi ini |
| `Emotion` | name, slug, description, common\_signs, sample\_expression, color\_hex, icon, example, color, nuance\_note | Kartu emosi; field display memakai fallback agar kompatibel dengan data seed |
| `SituationCard` | title, slug, description, educational\_note, category, emotions (M2M melalui `SituationEmotion`) | Kartu situasi dan relasi pilihan emosi |
| `SituationEmotion` | situation (FK), emotion (FK), educational\_note | Opsi emosi per situasi, tanpa kunci benar/salah yang menghakimi; relasi memakai `PROTECT` |
| `PauseStep` | title, instruction, duration\_seconds, is\_published, order | Langkah jeda |
| `ReflectionQuestion` | stage, text, hint, options, is\_optional, step\_no, prompt, helper\_text, is\_skippable, is\_published, order | Pertanyaan/petunjuk untuk empat tahap refleksi; bukan jawaban siswa |
| `Strategy` | name, slug, kind, summary, steps, title, description, category, safety\_note, is\_published, order | Pilihan strategi respons |
| `EmotionStrategy` | emotion (FK), strategy (FK) | Relasi emosi ke strategi |
| `JournalEntry` | student (FK User), entry\_date, situation, emotion (FK, opsional), intensity (1–5, opsional), need, chosen\_strategy (FK, opsional), note (terenkripsi), shared\_with\_teacher, shared\_at, teacher\_read\_at, created\_at, updated\_at | Jurnal pribadi siswa; `note` memakai `EncryptedTextField` Fernet |
| `HelpRequest` | student (FK User), message (opsional, ≤ 500), preferred\_time, status (Baru/Dibaca/Dijadwalkan/Selesai), teacher\_note (terenkripsi), handled\_by (FK), created\_at, updated\_at | Permintaan bantuan sukarela |
| `BKContact` | service\_name, description, phone, whatsapp, email, location, service\_hours, is\_placeholder, is\_published, order | Kontak resmi layanan BK; data contoh harus tetap ditandai placeholder |
| `EmergencyResource` | title, description, contact\_phone, verified\_at, website\_url, availability, guidance, is\_published, order | Rujukan darurat resmi yang harus diverifikasi sekolah sebelum diterbitkan |
| `PageContent` | page\_slug, title, summary, body, is\_published, order | Privasi, Batas Layanan, Tentang, Aksesibilitas |
| `SiteSetting` | school\_name, consent\_text, consent\_version, journal\_retention\_days, feedback\_enabled, admin\_contact\_name, admin\_contact\_email | Pengaturan tunggal oleh Admin |
| `AuditLog` | actor (FK), action, model, object\_id, timestamp | Pengganti ChangeLog; tanpa isi data pribadi |
| `PageStat` | date, page\_slug, views (unik date + page\_slug) | Agregat harian anonim; tidak menyimpan IP atau user-agent |
| `FeedbackSession` | code, date, device, observer\_note | Sesi uji berkode anonim; jangan masukkan identitas responden ke catatan |
| `FeedbackAnswer` | session, SUS 1–10, score\_reading, score\_navigation, liked, suggestion, submitted\_at | Respons anonim; skor SUS dihitung dari 10 butir |
| `TaskObservation` | session, task\_number, observer, completed, needed\_help, duration\_seconds, obstacle | Observasi 5 tugas; pengamat adalah Guru BK, catatan tidak boleh memuat nama/identitas peserta |

**Relasi:** `User` 1–1 `StudentProfile` N—1 `SchoolClass` N—1 `User` (Guru BK pemilik); `User` (siswa) 1—N `JournalEntry` dan 1—N `HelpRequest`; `SituationCard` 1—N `SituationEmotion` N—1 `Emotion`; `Emotion` N—N `Strategy` melalui `EmotionStrategy`; `FeedbackSession` 1—N `FeedbackAnswer`.

**Aturan hapus:** menghapus akun siswa menghapus (CASCADE) profil, jurnal, dan permintaan bantuannya; `SchoolClass` diproteksi (PROTECT) selama masih ada siswa; konten yang masih dipakai relasi diproteksi.

## 9. Rute (URL)

Rute berikut mengacu pada struktur URL dalam paket proyek saat revisi. Parameter `<id>`/`<pk>` adalah ID objek.

| URL | Fungsi | Akses |
| --- | --- | --- |
| `/` | Beranda dan petunjuk | Publik |
| `/kenali-emosi/`, `/kenali-emosi/<slug>/` | Daftar dan detail emosi | Publik |
| `/kartu-situasi/`, `/kartu-situasi/<id>/` | Daftar dan latihan kartu | Publik |
| `/jeda/`, `/strategi/`, `/bantuan/` | Jeda, ringkasan strategi, hubungi Guru BK | Publik |
| `/refleksi/` | Lembar refleksi Mode Latihan; Mode Jurnal bila siswa login dan telah menyetujui | Publik/Siswa |
| `/halaman/<slug>/` | Privasi, batas layanan, tentang, aksesibilitas | Publik |
| `/umpan-balik/` | Formulir anonim, hanya saat diaktifkan Admin | Publik saat aktif |
| `/masuk/`, `/keluar/` | Login tunggal dan logout POST | Publik/Login |
| `/daftar/` | Informasi bahwa pendaftaran mandiri ditutup dan akun disediakan Admin | Publik |
| `/akun/persetujuan/`, `/akun/ganti-password/`, `/akun/profil/` | Persetujuan penggunaan data, ganti password, profil akun | Login |
| `/siswa/` | Dashboard siswa | Siswa |
| `/siswa/jurnal/`, `/siswa/jurnal/baru/` | Daftar dan tambah jurnal | Siswa |
| `/siswa/jurnal/<id>/`, `/siswa/jurnal/<id>/ubah/`, `/siswa/jurnal/<id>/hapus/`, `/siswa/jurnal/<id>/bagikan/` | Detail, ubah, hapus, dan atur berbagi jurnal milik sendiri | Siswa pemilik |
| `/siswa/jurnal/ekspor/` | Ekspor jurnal sendiri | Siswa |
| `/siswa/permintaan/`, `/siswa/permintaan/baru/`, `/siswa/permintaan/<id>/ubah/`, `/siswa/permintaan/<id>/hapus/` | CRUD permintaan bantuan sendiri | Siswa pemilik |
| `/siswa/profil/`, `/siswa/profil/hapus-akun/` | Ubah profil dan hapus akun siswa | Siswa |
| `/guru/` | Dashboard Guru BK | Guru BK |
| `/guru/kelas/` dan subrute `baru/`, `<id>/ubah/`, `<id>/hapus/`, `<id>/kode/` | CRUD kelas dan pengaturan kode | Pemilik kelas |
| `/guru/siswa/` dan subrute `status/`, `pindah/`, `reset-password/`, `hapus/` | Kelola siswa di kelas Guru BK | Guru BK pemilik kelas |
| `/guru/konten/<jenis>/` dan subrute `baru/`, `<id>/ubah/`, `<id>/hapus/`, `<id>/arsip/` | CRUD/arsip konten | Guru BK |
| `/guru/jurnal-dibagikan/`, `/guru/jurnal-dibagikan/<id>/` | Baca jurnal yang dibagikan dan tandai sudah dibaca | Guru BK kelas siswa |
| `/guru/permintaan/`, `/guru/permintaan/<id>/` | Baca dan tindak lanjuti permintaan bantuan | Guru BK kelas siswa |
| `/guru/ringkasan/`, `/guru/audit/` | Ringkasan agregat dan audit aksi sendiri | Guru BK |
| `/guru/observasi/`, `/guru/observasi/baru/` | Catat dan lihat observasi 5 tugas | Guru BK |
| `/admin-panel/` | Dashboard Admin | Admin |
| `/admin-panel/guru/` dan subrute `baru/`, `<id>/ubah/`, `<id>/hapus/` | CRUD akun Guru BK | Admin |
| `/admin-panel/siswa/`, `/admin-panel/siswa/baru/`, `/admin-panel/siswa/<id>/status/`, `/admin-panel/siswa/<id>/hapus/` | Buat akun siswa, daftar, aktif/nonaktif, hapus | Admin |
| `/admin-panel/kelas/` dan subrute `<id>/ubah/`, `<id>/hapus/` | Kelola semua kelas | Admin |
| `/admin-panel/pengaturan/` | Pengaturan situs | Admin |
| `/admin-panel/audit/`, `/admin-panel/audit/ekspor/` | Log audit dan ekspor CSV | Admin |
| `/admin-panel/umpan-balik/` dan subrute `ekspor/`, `<id>/hapus/` | Lihat, ekspor, hapus respons umpan balik | Admin |
| `/admin-panel/observasi/` dan subrute `ekspor/`, `<id>/hapus/` | Lihat, ekspor, hapus observasi | Admin |
| `/admin-panel/retensi/jalankan/` | Jalankan pembersihan data setelah konfirmasi | Admin |
| `/admin-panel/konten/<jenis>/` dan subrute `baru/`, `<id>/ubah/`, `<id>/hapus/`, `<id>/arsip/` | Moderasi konten | Admin |
| `/<DJANGO_ADMIN_PATH>/` | Django Admin jalur darurat dengan satu segmen rahasia dari `.env` | Superuser |

## 10. Alur Pengguna

1. Beranda → baca petunjuk dan privasi → Mulai tanpa login atau Masuk. Akun siswa diperoleh dari Admin sekolah; `/daftar/` hanya halaman informasi.
2. Pilih topik: Kenali Emosi atau Refleksi Diri.
3. Kartu Situasi: baca contoh → pilih kemungkinan emosi → umpan balik edukatif.
4. Lembar Refleksi: jawab atau lewati tiap langkah (Mode Latihan, atau Mode Jurnal bila login).
5. Ringkasan Strategi: pilih satu langkah praktis → cetak jika perlu.
6. Bantuan: lihat jalur menghubungi guru BK. Pengguna dapat kembali ke beranda kapan saja.

**Alur Siswa:** Admin membuat akun dan memasukkan siswa ke kelas → siswa menerima alias/password sementara → masuk → wajib mengganti password → membaca dan menyetujui informasi penggunaan data → Refleksi → pilih Simpan ke jurnal (opsional) → lihat, ubah, atau hapus entri → bila ingin, bagikan entri ke Guru BK atau ajukan permintaan bantuan → keluar.

**Alur Guru BK:** masuk → buat dan kelola kelas serta kode gabung (kode tidak digunakan untuk pendaftaran siswa pada versi ini) → kelola konten (draf → terbit) → kelola siswa di kelasnya sesuai hak akses → baca permintaan bantuan dan entri yang dibagikan → perbarui status dan catatan tindak lanjut → lihat ringkasan kelas.

**Alur Admin:** masuk → buat akun Guru BK → atur pengaturan situs dan masa retensi → pantau log audit → ekspor umpan balik uji → jalankan backup.

## 11. Keamanan, Privasi, dan Etika

- **Minimisasi data:** tidak ada kolom nama lengkap, NISN, atau alamat. Alias dipilih siswa sendiri dan boleh bukan nama asli.
- **Enkripsi:** catatan jurnal dan catatan tindak lanjut dienkripsi di level aplikasi (Fernet). Kunci disimpan di `.env`, bukan di database, dan dicadangkan terpisah dari backup database.
- **Pemisahan akses:** Admin tidak memiliki antarmuka untuk membaca isi jurnal. Django Admin hanya untuk superuser dan tidak mendaftarkan `JournalEntry` maupun `HelpRequest`.
- **Tanpa pelacakan:** tidak ada Google Analytics, Meta Pixel, atau font/CDN pihak ketiga. Statistik hanya hitungan per halaman per hari.
- **Log:** log audit mencatat aksi dan objek, tidak mencatat isi. Log server tidak merekam isi form.
- **Keamanan Django:** `SECURE_SSL_REDIRECT`, cookie sesi dan CSRF `secure`, `X_FRAME_OPTIONS=DENY`, Content-Security-Policy dasar, validasi password, `django-axes`.
- **Persetujuan:** akun siswa dibuat Admin tanpa menandai persetujuan. Siswa wajib membaca dan memberi persetujuan secara mandiri pada halaman `/akun/persetujuan/`; sistem mencatat `consent_at` dan `consent_version` saat siswa mengirim persetujuan. Jika versi teks berubah, siswa diminta menyetujui versi baru sebelum memakai area siswa. Izin sekolah dan persetujuan wali, bila diwajibkan, diperoleh di luar sistem sebelum akun nyata digunakan.
- **Batas otomatisasi:** sistem tidak mendiagnosis, tidak mengklasifikasikan risiko, tidak memindai kata kunci pada jurnal, dan tidak memutuskan tindak lanjut.
- **Konten sensitif:** kolom catatan diberi peringatan agar tidak menulis nama orang lain atau rincian yang tidak perlu. Pesan keselamatan dan tombol bantuan tampil di area jurnal.
- **Data dummy:** seluruh demonstrasi dan seed memakai data dummy.
- **Backup:** dump MySQL terjadwal, terenkripsi, disimpan di lokasi terbatas dengan rotasi 30 hari.

### 11.1 Tata Kelola Data Jurnal

Tabel ini memenuhi syarat proposal 2.7 sebelum penyimpanan data dibuka.

| Aspek | Ketentuan |
| --- | --- |
| Tujuan | Latihan refleksi pribadi siswa dan bahan percakapan konseling bila siswa memilih membagikan |
| Jenis data | Alias, kelas, entri jurnal (situasi, emosi, intensitas, kebutuhan, respons, catatan), permintaan bantuan |
| Pihak yang dapat mengakses | Pemilik entri; Guru BK kelasnya hanya untuk entri yang dibagikan; Admin tidak mengakses isi |
| Durasi simpan | Usulan 180 hari sejak entri terakhir diubah (diatur Admin bersama sekolah); akun nonaktif lebih dari 12 bulan dihapus |
| Penghapusan | Siswa menghapus entri atau akun kapan saja; penghapusan permanen. Salinan di backup hilang melalui rotasi 30 hari |
| Persetujuan | Persetujuan diberikan sendiri oleh siswa setelah menerima akun; versi dan waktu dicatat sistem. Izin sekolah dan persetujuan wali, sesuai ketentuan, diperoleh di luar sistem |

## 12. Panduan Setup Lingkungan (Laragon, Windows)

1. Lingkungan pengembangan yang dipakai saat snapshot adalah Windows + Laragon, proyek berada di `D:\laragon\www\diri+`, dan virtual environment sudah tersedia. Versi Python aktif sebelumnya terindikasi 3.14; periksa dengan `python --version` dan jangan mengganti interpreter/paket yang sudah berfungsi tanpa alasan.
2. Jalankan Laragon (*Start All*) dan buka HeidiSQL. Untuk instalasi baru saja, buat database UTF-8 dengan nama yang sama persis seperti `DB_NAME` pada `.env`:

   ```sql
   CREATE DATABASE diri_plus CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

   Pada pengembangan lokal, `root` biasanya tanpa password; **untuk produksi buat pengguna khusus** dengan hak terbatas.
3. Pada proyek yang sudah ada, **jangan membuat ulang folder proyek, virtual environment, atau database**. Buka PowerShell dan masuk ke `D:\laragon\www\diri+`; aktifkan venv yang sudah dipakai. Untuk instalasi baru, gunakan Python yang kompatibel dan dicatat pada `requirements.txt`.
4. Pastikan direktori berisi `manage.py`, `config/`, `apps/`, `templates/`, dan `static/`:

   ```bash
   .\venv\Scripts\Activate.ps1
   python --version
   pip install -r requirements.txt
   ```

   Buat app di folder `apps/`: accounts, core, school, emotions, situations, reflection, dashboard, feedback.
5. Untuk proyek yang sudah berjalan, pertahankan `.env` lokal yang sekarang. Jangan mengganti `DB_NAME`, `FIELD_ENCRYPTION_KEY`, `SECRET_KEY`, atau kredensial MySQL. Untuk instalasi baru saja, buat kunci enkripsi dan isi `.env`:

   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

   ```
   SECRET_KEY=ganti-dengan-kunci-acak
   FIELD_ENCRYPTION_KEY=hasil-perintah-di-atas
   DEBUG=True
   DB_NAME=diri_plus
   DB_USER=root
   DB_PASSWORD=
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```
6. Pada proyek saat ini, `AUTH_USER_MODEL = "accounts.User"` sudah ada dan migrasi aplikasi telah tersedia. Jangan mengganti `AUTH_USER_MODEL` atau menghapus folder migrasi. Pada instalasi baru, tetapkan sejak awal. Di `settings.py`: `ENGINE='django.db.backends.mysql'` dengan `OPTIONS={'charset':'utf8mb4'}`, `LANGUAGE_CODE='id'`, `TIME_ZONE='Asia/Jakarta'`, **`AUTH_USER_MODEL='accounts.User'`**, `LOGIN_URL='/masuk/'`. Tulis model `User` lebih dulu **sebelum** `migrate` pertama, karena mengganti user model setelah migrasi sulit dilakukan.
7. Pada instalasi baru, jalankan migrasi awal sebelum membuat data. Pada proyek yang sudah ada, gunakan perintah aman berikut dan lakukan migrasi hanya jika ada perubahan model: `python manage.py showmigrations`, `python manage.py check`, lalu `python manage.py test`. Jangan menjalankan `flush`, `--fake`, menghapus migrasi, atau membuat database baru sebagai langkah rutin. Untuk perubahan model yang memang disengaja, backup dahulu, lalu `makemigrations` dan `migrate`. `createsuperuser` hanya diperlukan bila akun Admin belum tersedia.
8. Siapkan data uji (khusus database lokal): jalankan `python manage.py seed_dummy` dan `python manage.py seed_users`. `seed_users` membuat akun dummy awal; akun siswa dummy tetap memiliki persetujuan kosong sampai pengguna dummy menyetujui dari halaman akun. Jangan gunakan akun demo pada server/data nyata.
9. Jika `mysqlclient` gagal dipasang, pakai `pip install pymysql` dan tambahkan `import pymysql; pymysql.install_as_MySQLdb()` di `config/__init__.py`.
10. Opsional: Laragon *Auto Virtual Hosts* (misal `diri-plus.test`) dengan proxy ke `runserver`.

## 13. Rencana Pengujian dan Kriteria Penerimaan

| Jenis | Cara | Kriteria lulus |
| --- | --- | --- |
| Telaah isi BK | Lembar penilaian ahli/guru BK (skala Likert) | Kategori layak; semua catatan konten keliru diperbaiki |
| Uji fungsi | Daftar periksa Lampiran 3 + tes otomatis Django | 100% fitur inti berjalan; tidak ada tautan rusak |
| Uji CRUD per aktor | Tes otomatis dan uji manual dengan 3 akun untuk setiap operasi di matriks 4.1 | Operasi sukses untuk peran berhak dan ditolak (404/403) untuk peran lain |
| Uji hak akses | Siswa A mencoba membuka, mengubah, dan menghapus data siswa B; guru membuka jurnal yang tidak dibagikan; Admin mencari isi jurnal | 0 akses berhasil |
| Uji keterpahaman | 5 tugas uji, observasi | ≥ 80% tugas selesai tanpa bantuan berlebihan |
| Uji kemudahan | SUS dan angket singkat | SUS ≥ 68; hambatan berulang diperbaiki |
| Audit privasi | Cek kolom catatan di HeidiSQL (terenkripsi), request jaringan pada Mode Latihan, hapus akun siswa | Catatan tidak terbaca di database; Mode Latihan tidak mengirim jawaban; semua baris siswa terhapus |
| Aksesibilitas | Lighthouse, uji keyboard, layar 360 px | Skor aksesibilitas ≥ 90; navigasi keyboard penuh |
| Keamanan | `manage.py check --deploy`, uji CSRF/XSS dasar, uji batas login | Tanpa peringatan kritis |

Jumlah peserta uji ditentukan berdasarkan izin sekolah dan arahan dosen. Hasil uji digunakan untuk perbaikan desain, bukan klaim efektivitas. Jangan melakukan uji dengan siswa nyata sebelum izin sekolah dan persetujuan wali yang diwajibkan diperoleh.

### 13.1 Kondisi baseline dan batas klaim

Pada 1 Desember 2026, pengguna melaporkan `python manage.py check` berhasil tanpa masalah dan `python manage.py test` menemukan serta meluluskan **70 tes** pada iterasi pertama Tahap 7. Suite untuk feedback/SUS, observasi, emosi, kartu situasi, dan refleksi telah ditambahkan. Empat tes RBAC tambahan dalam iterasi berikutnya belum dikonfirmasi hasil eksekusinya. Jumlah 70 tes tersebut tetap belum sama dengan pengujian menyeluruh terhadap semua operasi pada matriks CRUD. Pengguna memilih menunda sebagian proses uji manual dan melanjutkan ke Tahap 8; karena itu audit DevTools/HeidiSQL, pemeriksaan seluruh CRUD/RBAC, dan uji SUS/pengguna tetap berstatus tertunda. Jangan menyatakan Tahap 7 selesai hanya berdasarkan angka 70.

Status fitur pada tabel roadmap di Bagian 14 memakai tiga pengertian: **kode tersedia** (ditemukan pada paket proyek), **tes otomatis lulus** (tercakup oleh tes yang sudah berjalan), dan **penerimaan belum dibuktikan** (memerlukan pengujian manual, data riil yang sah, atau alat ukur eksternal).

## 14. Peta Jalan Pengembangan dan Status Saat Ini

| Tahap | Cakupan | Status pada snapshot proyek |
| --- | --- | --- |
| 0. Persiapan | Proyek Django, konfigurasi Laragon/MySQL, custom user, static, enkripsi | **Fondasi tersedia.** `check` dilaporkan lulus; konfigurasi database `.env` dan migrasi lokal tetap harus dipertahankan. |
| 1. Akun dan peran | Login, role, RBAC, pembuatan akun siswa oleh Admin, password sementara, persetujuan | **Kode tersedia dan sebagian tes otomatis lulus.** Uji manual tiga peran dan alur password/persetujuan tetap perlu dilakukan. |
| 2. Fondasi konten | Model konten dan seed dummy | **Kode tersedia.** Isi konten perlu ditelaah Guru BK/dosen dan kontak resmi diverifikasi. |
| 3. Antarmuka publik | Beranda, emosi, kartu situasi, jeda, strategi, bantuan, halaman informasi | **Kode/template tersedia.** Uji link, responsif, keyboard, dan keterbacaan belum menjadi bukti penerimaan. |
| 4. Refleksi dan CRUD siswa | Mode Latihan, jurnal terenkripsi, berbagi, permintaan bantuan, profil/hapus akun | **Kode tersedia; beberapa alur privasi tercakup tes.** Audit DevTools/HeidiSQL dan matriks CRUD manual masih wajib. |
| 5. Dashboard Guru BK | CRUD konten/kelas/siswa, jurnal dibagikan, permintaan bantuan, ringkasan | **Kode tersedia; sebagian alur akses diuji.** Perlu uji semua operasi dan batas antarkelas. |
| 6. Dashboard Admin | Akun Guru BK/siswa, kelas, pengaturan, audit, retensi, moderasi, umpan balik | **Kode tersedia.** Perlu uji manual bahwa Admin tidak dapat membaca isi jurnal/catatan tindak lanjut dan uji pembersihan retensi. |
| 7. Pengujian dan umpan balik | SUS, observasi, tes matriks CRUD, audit privasi, uji pengguna | **70 tes otomatis dilaporkan lulus pada iterasi pertama.** Pengujian seluruh matriks CRUD/RBAC, audit privasi manual, dan uji pengguna ditunda atas keputusan pengguna; tahap ini belum dinyatakan selesai. |
| 8. Hardening dan rilis | Aksesibilitas, keamanan, performa, backup/restore, dokumentasi/deploy | **Sedang dikerjakan.** Audit source code dan perbaikan konfigurasi/backup telah dimulai; belum boleh disebut siap rilis sebelum `check --deploy`, Lighthouse, HTTPS staging, uji restore, dan audit akhir lulus. |

Urutan kerja berdasarkan kondisi terbaru: (1) pertahankan checkpoint kode yang telah melaporkan 70 tes lulus, (2) lanjutkan Tahap 8 sesuai keputusan pengguna, (3) catat pekerjaan Tahap 7 yang ditunda sebagai risiko terbuka dan jangan mengklaim sudah lulus, (4) selesaikan hardening, aksesibilitas, performa, serta uji backup/restore, lalu (5) siapkan uji terbatas hanya setelah persetujuan sekolah/wali dan verifikasi konten.

## 15. Risiko dan Mitigasi

| Risiko | Dampak | Mitigasi |
| --- | --- | --- |
| Jurnal siswa bocor dari database atau backup | Pelanggaran privasi serius | Enkripsi field, kunci terpisah dari backup, backup terenkripsi, akses server terbatas |
| Guru membaca entri yang tidak dibagikan | Kepercayaan siswa hilang | Hanya entri berstatus dibagikan yang dapat dibaca; uji RBAC; log audit |
| Siswa menulis hal berat di jurnal yang tidak dipantau | Kebutuhan bantuan tak terlihat | Pesan keselamatan tetap, tombol bantuan permanen, fitur Permintaan Bantuan, penjelasan oleh Guru BK bahwa jurnal bukan pemantauan |
| Persetujuan wali/sekolah belum ada | Akun siswa nyata/jurnal tidak boleh digunakan untuk uji lapangan | Uji hanya dengan data dummy dan Mode Latihan; Admin tidak membagikan akun nyata sampai izin sekolah/wali sesuai ketentuan diperoleh |
| Siswa mengira website memberi diagnosis | Salah tafsir | Tanpa skor atau label; pernyataan batas layanan di tiap modul |
| Koneksi atau perangkat terbatas | Akses tidak merata | Aset ringan, mode cetak, PWA tahap lanjut |
| Kontak BK belum tersedia | Jalur bantuan kosong | Penanda placeholder; rilis uji ditunda sampai kontak diverifikasi |
| Kunci enkripsi hilang | Catatan jurnal tidak terbaca | Cadangan kunci terpisah dan terdokumentasi |
| Akun Guru BK atau Admin diambil alih | Data kelas terbuka | Password kuat, `django-axes`, sesi singkat, URL Django Admin tidak default |
| `mysqlclient` gagal dipasang | Pengembangan tertunda | Alternatif PyMySQL |
| Waktu pengembangan terbatas | Fitur/validasi belum selesai | Prioritaskan penyelesaian Tahap 7 dan 8; fitur P2 tetap ditunda |
| Proposal tidak selaras dengan PRD (1.6, 2.7, 3.4 menyebut tanpa akun dan tanpa penyimpanan jawaban) | Dosen melihat inkonsistensi | Revisi proposal: jurnal opt-in, akun siswa dengan data minimal, dan tata kelola data pada 11.1 |

## 16. Keputusan dan Hal yang Masih Harus Ditetapkan

1. Tiga aktor (Siswa, Guru BK, Admin) dan kebijakan akun siswa dibuat Admin menjadi baseline proyek versi 2.1.
2. Izin sekolah dan persetujuan wali sesuai ketentuan sekolah harus dipastikan sebelum akun siswa nyata dan jurnal server digunakan dalam uji lapangan.
3. Masa retensi default saat ini 180 hari; sekolah/Admin perlu mengesahkan durasi final.
4. Sekolah sasaran dan pengelola yang akan mengisi kontak resmi BK perlu ditentukan.
5. Lokasi deployment uji (lokal jaringan sekolah, VPS, atau hosting kampus) belum dipastikan.
6. Perlu diputuskan apakah perspektif Islami (misalnya muhasabah) akan menjadi modul tambahan atau tetap di luar MVP.
7. Rujukan bantuan/darurat harus diverifikasi pihak sekolah dan dicatat tanggal verifikasinya sebelum diterbitkan.
