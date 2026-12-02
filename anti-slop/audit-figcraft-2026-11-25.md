# KAMARTHA · audit FigCraft 25 November 2026

Acuan tunggal `design/kamartha-design-responsive.figcraft`, papan Design.md. Pemeriksaan ini membandingkan teks di 28 frame layar terhadap source Flutter. Frame STATE dan token terpisah. Teks dinamis, nama contoh, dan teks yang dipecah menjadi beberapa widget dapat berbeda. Kesamaan visual tetap memerlukan pasangan tangkapan layar aktual pada ukuran yang sama.

| Frame | Teks referensi ditemukan persis di source | Contoh teks referensi untuk ditinjau |
|---|---:|---|
| AUTH-01 · Login · 360 | 10/12 | 9:41 · •••••••••• |
| HOME-01 · Beranda · 360 | 16/32 | 9:41 · Halo, Pengelola · Sabtu, 31 Oktober 2026 |
| ROOM-01 · Daftar kamar · 360 | 11/26 | Cari nomor kamar atau penghuni · 10 kamar · 7 dihuni · 2 kosong · 1 konfirmasi · A-03 |
| ROOM-02 · Detail kamar · 360 | 14/27 | A-03 · Dihuni · 2 orang · Andi |
| INV-01 · Daftar tagihan · 360 | 14/29 | Rp1.400.000 · 2 tagihan · A-05 |
| INV-02 · Detail tagihan · 360 | 6/15 | Detail tagihan · A-05 · Citra · Oktober 2026 |
| PAY-01 · Catat pembayaran · 360 | 16/24 | A-05 · Citra · A-05 · Citra |
| PAY-02 · Tinjau pembayaran · 360 | 17/26 | A-05 · Citra · Oktober 2026 · 1 orang / bulanan |
| EXP-01 · Pengeluaran · 360 | 12/25 | 1–31 Oktober 2026 · Rp1.250.000 · 31 Oktober 2026 |
| REPORT-01 · Laporan kas · 360 | 8/29 | 1–31 Oktober 2026 · Rp1.400.000 · Rp1.250.000 |
| MENU-01 · Menu · 360 | 21/23 | Akhir sesi pengelola · Kamartha · Versi 1.0 |
| LEASE-01 · Daftar kontrak · 360 | 4/18 | 12 kontrak tercatat · Aktif 8 · Selesai 4 |
| LEASE-02 · Detail kontrak · 360 | 13/23 | A-03 · Aktif · 2 orang · Andi |
| AUTH-02 · Registrasi awal · 360 | 6/16 | 9:41 · Penyiapan pertama untuk kos Anda. · Hanya satu akun pengelola untuk satu kos. |
| INIT-01 · Data awal · 360 | 12/23 | Pembayaran operasional belum dibuka. Catat transaksi nyata sejak tanggal ba · 1 Maret 2026 · Berkas 1 · A-03 |
| RES-01 · Daftar penghuni · 360 | 7/18 | 8 orang tinggal · 14 riwayat · Cari nama atau identitas · Dewi |
| RES-02 · Detail penghuni · 360 | 5/19 | Dewi · Masih tinggal · Kamar B1 · Identitas dan kontak |
| WA-01 · Pratinjau pesan · 360 | 3/8 | Kepada: Dewi · 628123456789 · Kamar B1 · 10 Mar – 10 Apr 2026 · Sisa Rp700.000 · jatuh tempo 10 Mar |
| PAY-03 · Pembayaran tersimpan · 360 | 4/13 | Pembayaran tersimpan · Pembayaran berhasil dicatat · A-05 · Citra |
| AUTH-03 · Ganti password · 360 | 3/8 | Gunakan password lama untuk konfirmasi. · •••••••••• · Konfirmasi password baru |
| ROOM-03 · Tambah kamar · 360 | 10/14 | B-04 · 1 orang · 2 orang |
| RES-03 · Tambah penghuni · 360 | 5/14 | Data penghuni · Nama lengkap · Nama sesuai identitas |
| EXP-02 · Catat pengeluaran · 360 | 11/16 | 31 Oktober 2026 · Rp350.000 · Langganan internet bulanan |
| LEASE-03 · Kontrak baru · 360 | 14/22 | Tinjau sebelum menyimpan · A-03 · 2 orang · 2 orang · Bulanan |
| PAY-04 · Alokasi beberapa tagihan · 360 | 5/17 | Dua tagihan dipilih · A-03 · Andi · Budi |
| PAY-05 · Detail pembayaran · 360 | 10/23 | Detail pembayaran · Pembayaran valid · Rp500.000 |
| EXP-03 · Detail pengeluaran · 360 | 12/19 | Rp350.000 · Internet / Wi-Fi · 31 Oktober 2026 · Internet / Wi-Fi |
| INV-03 · Filter dan pembatalan · 360 | 7/10 | 1 Okt – 31 Okt 2026 · Terapkan filter · Reset filter |

## Perbedaan yang perlu keputusan desain

- AUTH-02 dan INIT-01 mendokumentasikan registrasi awal dan persiapan. Alur yang disetujui sekarang memakai pendaftaran staf dan akses Excel melalui Menu.
- RES-03 mempunyai frame halaman tambah penghuni. Flutter membuka formulir penghuni sebagai dialog.
- Pratinjau Fonnte dan persetujuan staf memerlukan pembandingan tersendiri. WA-01 menampilkan pratinjau pesan.
- Status perbandingan visual terdahulu untuk Login, Kamar, Tagihan dan Menu tersimpan di audit-012. Audit teks ini tidak memperbarui status visual tersebut.

## Bukti browser pada 25 November

Di lebar 360 piksel, 17 pasang tampilan ditangkap dengan data simulasi. Lembar perbandingan ada di `scratch/demo-verification-2026-11-25/audit-compare.png`. Gambar kiri memakai ekspor referensi yang tersimpan, gambar kanan memakai build web saat audit. Ekspor tersebut belum dirender ulang dari FigCraft pada sesi ini.

- Detail kamar pada fixture menampilkan tombol kembali di bawah harga paket. Frame ROOM-02 juga menampilkan kelompok penghuni dan tagihan per periode. Periksa pasangan dengan fixture yang mencakup kedua kelompok sebelum memutuskan perubahan.
- Laporan kas langsung menampilkan dua input tanggal dan tombol Tampilkan. Frame REPORT-01 menampilkan satu pemilih rentang dan ringkasan di atas rincian.
- Daftar masa sewa memakai pencarian dan tombol Kontrak baru. Frame LEASE-01 menampilkan tab Aktif dan Selesai.
- Ganti password memakai bilah atas berlabel KAMARTHA dan judul di dalam panel. Frame AUTH-03 memakai judul Ganti password pada bilah atas.
- Pada lebar 320 × 568, tes interaksi berhenti ketika Escape gagal menutup dialog perpanjangan kontrak sesudah mengetik jumlah periode. Alur Menu Excel lolos secara terpisah di 320 × 568, 390 × 844, dan 800 × 360.

Pemeriksaan 28 frame mencakup pemetaan teks. Delapan pasang tambahan tersedia di `scratch/demo-verification-2026-11-25/audit-forms.png` dan `audit-wa.png`. INV-03 memakai filter langsung di daftar pada aplikasi, sedangkan referensinya panel bawah dengan periode dan tombol Terapkan filter. RES-03 muncul sebagai dialog dan WA-01 sebagai dialog ringkas di atas Tagihan. EXP-02 memakai dropdown kategori, sedangkan referensinya pilihan kategori berjajar.

Total 25 frame memiliki tangkapan pembanding pada lebar 360. Untuk tiga frame pembayaran, pemeriksaan source menunjukkan bahwa PAY-03 kembali langsung ke detail tagihan setelah pembayaran berhasil, PAY-04 mengirim satu alokasi untuk tagihan yang dibuka, dan rincian pembayaran PAY-05 tampil sebagai baris alokasi di detail tagihan. Ketiganya belum memiliki layar mandiri yang sepadan di Flutter. Registrasi staf, akses staf, dan pertukaran Excel memakai alur produk baru dan belum mempunyai frame khusus. Temuan ini menunggu pilihan pengguna sebelum perubahan visual.
