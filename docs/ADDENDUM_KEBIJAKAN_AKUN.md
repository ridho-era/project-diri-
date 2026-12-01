# Catatan Kebijakan Akun DIRI+ (terintegrasi ke PRD v2.1)

Keputusan pada dokumen ini telah digabungkan ke dalam dokumen utama [`PRD_DIRI_Plus_v2.1_Implementasi.md`](PRD_DIRI_Plus_v2.1_Implementasi.md), khususnya bagian 1, 2, 4, 4.1, 5.10, 5.13, dan 16. Gunakan PRD v2.1 sebagai sumber kebenaran; catatan ini dipertahankan untuk jejak keputusan.

1. Pendaftaran mandiri siswa melalui `/daftar/` ditutup. URL tersebut hanya menampilkan informasi bahwa akun disediakan Admin.
2. Admin membuat akun siswa melalui `/admin-panel/siswa/baru/`, menetapkan alias dan kelas, serta sistem menghasilkan password sementara acak.
3. Siswa menerima alias dan password sementara dari Admin, wajib mengganti password pada login pertama, lalu diminta membaca dan menyetujui informasi penggunaan data.
4. Waktu dan versi persetujuan dicatat hanya setelah siswa sendiri menyetujui. Pembuatan akun oleh Admin tidak dianggap sebagai persetujuan siswa.
5. Izin sekolah dan persetujuan wali, bila diperlukan, tetap harus diperoleh di luar sistem sebelum akun nyata digunakan.

Perubahan teknis yang sudah tercermin pada baseline:

- `StudentProfile.consent_at` dan `consent_version` dapat kosong sampai siswa menyetujui.
- View terlindungi untuk siswa mengarahkan akun yang belum menyetujui ke halaman persetujuan.
- Panel Admin tidak menampilkan isi jurnal atau catatan tindak lanjut.
