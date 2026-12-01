# Tahap 7 — Checklist Pengujian dan Umpan Balik DIRI+

Dokumen kerja ini melengkapi PRD DIRI+ v2.1 dan Prompt Pengerjaan Lanjutan v2.1. Checklist ini bukan bukti bahwa uji lapangan sudah dilaksanakan. Isi tanggal, hasil, dan catatan hanya setelah pengujian benar-benar dilakukan.

## A. Uji otomatis

Jalankan dari PowerShell dengan virtual environment proyek aktif:

```powershell
python manage.py check
python manage.py test
```

Kriteria:

- [ ] Pemeriksaan sistem tidak melaporkan masalah.
- [ ] Seluruh tes otomatis lulus.
- [ ] Tidak ada tes yang dihapus atau dilonggarkan hanya untuk membuat hasil lulus.
- [ ] Tidak ada migration baru kecuali perubahan model memang diperlukan dan disetujui.

## B. Uji formulir SUS

- [ ] `/umpan-balik/` mengembalikan 404 saat `feedback_enabled=False`.
- [ ] Form tampil saat `feedback_enabled=True`.
- [ ] Sepuluh pertanyaan SUS wajib diisi dengan skala 1–5.
- [ ] Skor keterbacaan dan navigasi wajib diisi pada skala 1–5.
- [ ] Respons valid tersimpan tanpa akun atau identitas responden.
- [ ] Kode sesi acak tidak memuat alias, nama, atau nomor identitas.
- [ ] Halaman terima kasih hanya tersedia saat formulir aktif.
- [ ] Kolom saran mengingatkan responden agar tidak menuliskan nama atau masalah pribadi.

### Rumus SUS

Untuk setiap butir ganjil (1, 3, 5, 7, 9), kontribusi = jawaban − 1. Untuk setiap butir genap (2, 4, 6, 8, 10), kontribusi = 5 − jawaban. Jumlahkan seluruh kontribusi lalu kalikan 2,5. Skor berada pada rentang 0–100.

Contoh pemeriksaan:

| Pola jawaban | Skor yang diharapkan |
|---|---:|
| Ganjil 1, genap 5 | 0 |
| Semua jawaban 3 | 50 |
| Ganjil 5, genap 1 | 100 |

Target awal DIRI+ adalah SUS ≥ 68. Skor SUS menilai kemudahan penggunaan, bukan efektivitas klinis atau kondisi psikologis pengguna.

## C. Observasi lima tugas

Catat satu baris untuk setiap tugas. Gunakan kode sesi acak yang sama untuk lima tugas pada satu sesi. Jangan mencatat nama, alias akun, NISN, alamat, isi jurnal, atau informasi pribadi peserta.

| No. | Tugas | Berhasil? | Butuh bantuan? | Durasi (detik) | Kendala umum non-identitas |
|---:|---|---|---|---:|---|
| 1 | Menemukan penjelasan emosi | | | | |
| 2 | Membuka kartu situasi | | | | |
| 3 | Menyelesaikan langkah refleksi | | | | |
| 4 | Menemukan strategi respons | | | | |
| 5 | Menemukan kontak Guru BK | | | | |

Keberhasilan tugas dihitung sebagai jumlah tugas yang diselesaikan tanpa bantuan berlebihan dibagi jumlah seluruh tugas yang diamati. Target awal adalah ≥80%.

## D. Matriks uji manual per aktor

### Siswa A dan Siswa B

- [ ] Siswa A hanya melihat jurnal miliknya.
- [ ] Siswa A tidak dapat membuka, mengubah, menghapus, atau mengekspor jurnal Siswa B.
- [ ] Jurnal baru bersifat pribadi secara bawaan.
- [ ] Siswa dapat membagikan satu jurnal dan mencabutnya kembali.
- [ ] Setelah akses dicabut, jurnal tidak lagi terlihat oleh Guru BK.
- [ ] Siswa hanya dapat mengubah permintaan bantuan selama statusnya `Baru`.
- [ ] Siswa dapat menarik permintaan bantuan sesuai ketentuan.
- [ ] Hapus akun meminta konfirmasi password dan menghapus profil, jurnal, serta permintaan bantuan.

### Guru BK A dan Guru BK B

- [ ] Guru BK hanya melihat siswa dan kelas yang menjadi tanggung jawabnya.
- [ ] Guru BK A tidak dapat membuka data kelas Guru BK B dengan mengganti URL/ID.
- [ ] Guru hanya membaca jurnal yang dibagikan siswa dan masih aktif dibagikan.
- [ ] Guru tidak dapat mengubah atau menghapus isi jurnal siswa.
- [ ] Catatan tindak lanjut permintaan bantuan hanya dapat dibaca Guru BK berwenang, bukan Admin.
- [ ] Ringkasan kelas tidak menampilkan statistik individu dan baru muncul bila jumlah siswa memenuhi ambang ≥5.
- [ ] Observasi tugas yang dibuat Guru BK A tidak terlihat pada daftar Guru BK B.

### Admin

- [ ] Admin dapat membuat akun siswa dengan alias dan kelas aktif.
- [ ] Password sementara hanya ditampilkan satu kali setelah pembuatan akun.
- [ ] Consent siswa tetap kosong sampai siswa sendiri menyetujui teks aktif.
- [ ] Admin hanya melihat alias, kelas, dan status siswa.
- [ ] Admin tidak dapat membaca isi jurnal, pesan permintaan bantuan, atau catatan tindak lanjut.
- [ ] Admin dapat membaca, menghapus dengan konfirmasi, dan mengekspor umpan balik.
- [ ] Admin dapat membaca, menghapus dengan konfirmasi, dan mengekspor observasi.
- [ ] Ekspor CSV tidak memuat identitas langsung responden.

## E. Audit privasi teknis

- [ ] HeidiSQL: kolom `note` dan `teacher_note` tampak sebagai ciphertext `fernet$...`, bukan plaintext.
- [ ] DevTools Network: Mode Latihan tidak mengirim jawaban melalui request.
- [ ] Mode Latihan tidak memakai `localStorage` atau `sessionStorage`.
- [ ] Mode Jurnal baru mengirim data setelah siswa menekan tombol simpan.
- [ ] Pilihan emosi pada Kartu Situasi hanya diproses di browser dan tidak memiliki form submission.
- [ ] Pencabutan berbagi jurnal langsung membatasi akses Guru BK.
- [ ] Log audit tidak berisi isi jurnal, pesan bantuan, atau catatan tindak lanjut.
- [ ] Data umpan balik tidak terhubung ke user dan tidak menyimpan IP/email/nama responden.

## F. Rekap pelaksanaan

| Item | Catatan |
|---|---|
| Tanggal uji | Belum dilaksanakan |
| Versi commit/build | Isi setelah commit |
| Penguji | Jangan mencatat identitas responden di sini |
| Jumlah sesi anonim | Isi setelah uji |
| Skor SUS rata-rata | Isi setelah data terkumpul |
| Persentase tugas berhasil tanpa bantuan berlebihan | Isi setelah observasi |
| Temuan privasi/akses | Isi setelah audit |
| Keputusan lanjut/perbaikan | Isi setelah evaluasi |

## G. Batas etika sebelum uji lapangan

Gunakan akun dan data dummy selama izin sekolah dan persetujuan wali sesuai ketentuan belum dipastikan. Jangan membuat akun siswa nyata atau mengumpulkan jurnal nyata sebelum persetujuan, teks penggunaan data, kontak BK, dan rujukan bantuan resmi ditinjau pihak sekolah. Jangan memakai hasil SUS atau observasi untuk menyimpulkan efektivitas klinis.
