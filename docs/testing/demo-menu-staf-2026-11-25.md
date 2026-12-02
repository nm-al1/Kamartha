# Demo lokal Kamis, 26 November

Di HP, buka Tagihan sebelum mengimpor. Beranda dan daftar Tagihan hanya membaca data. Di Menu pilih **Impor dan ekspor Excel**, pilih berkas v2, lalu periksa kamar, penghuni, kontrak dan saldo. Pratinjau dapat ditutup tanpa menyimpan. Konfirmasi menulis satu transaksi. Gunakan hanya database demo untuk presentasi.

Tanggal saldo impor mengikuti tanggal bisnis WITA saat pratinjau. Ekspor mengambil kamar, penghuni, kontrak, penempatan dan saldo tagihan aktif. Template menerima maksimum 200 baris setiap sheet. Ekspor memuat identitas pribadi, sehingga simpan secara privat. Pratinjau pada database tujuan tetap diperlukan, terutama untuk kontrak dengan harga kesepakatan lama, jadwal mendatang, atau data yang berubah setelah ekspor. Pada database kosong, konfirmasi impor, kontrak baru atau pengeluaran pertama membuka transaksi secara atomik. Membaca daftar atau laporan tidak mengubah mode. Draft persiapan yang tertunda memblokir konfirmasi operasional untuk menjaga data lama.

## Akun staf di laptop uji

Backend memakai migration 0011. Untuk gladi pakai PostgreSQL demo terisolasi. Tabel identitas Better Auth memerlukan PostgreSQL privat tersendiri. Atur AUTH_DATABASE_URL dan BETTER_AUTH_SECRET di lingkungan proses Node secara privat. Gunakan akun basis data dengan akses terbatas ke database identitas demo. Identitas staf baru memakai database tersebut, sedangkan transaksi, persetujuan staf dan sesi aplikasi berada di database KAMARTHA. Cadangkan keduanya bila memakai akun staf.

Saat npm tersedia, dari folder auth jalankan `npm install`. Setelah memastikan target database identitas demo, jalankan `node migrate-local.mjs NAMA_DATABASE_IDENTITAS_DEMO` lalu `npm start`. Perintah migrasi membandingkan nama argumen dengan koneksi PostgreSQL loopback. Layanan mendengarkan di loopback port 3031. Aktifkan STAFF_REGISTRATION_ENABLED=true pada backend demo setelah layanan siap. Hentikan proses dengan Ctrl+C. Di luar gladi, konfigurasi default mempertahankan akses pengelola lama.

Pendaftaran meminta nama, nomor WhatsApp Indonesia, username dan password. Admin melihat nomor WhatsApp di daftar persetujuan. Nomor tersebut diisi oleh pendaftar dan belum diverifikasi lewat OTP. Better Auth menyimpan alias email internal yang dibuat server agar login username tetap tersedia. Login hanya membutuhkan username dan password. Akun yang baru didaftarkan menunggu persetujuan. Untuk admin demo yang identitasnya sudah diperiksa, operator database dapat mengambil UUID dari tabel kamartha.managers secara lokal, lalu menjalankan perintah berikut dari backend dengan konfigurasi database demo. Perintah ini mengubah peran akun yang ditunjuk.

    .\.venv\Scripts\python.exe -m app.modules.auth.promote UUID_AKUN_TERVERIFIKASI

Admin membuka Menu → Akses staf → Setujui untuk akun berikutnya. Koneksi npm dan alur asli Better Auth harus diuji sebelum registrasi staf diperagakan. Tes dengan penyedia identitas pengganti hanya memeriksa persetujuan dan akses di KAMARTHA.

Untuk uji cepat melalui USB, jalankan `backend\.venv\Scripts\python.exe ops\test_postgres.py --android-demo` dari root proyek. Launcher menyiapkan dua database sementara dan menampilkan **Daftar akun staf**. Gunakan `npm ci --prefix auth` sebelum pertama kali menjalankan launcher. Untuk menyiapkan admin yang bisa dipakai ulang pada gladi, gunakan database demo persisten dan perintah promosi di atas.

## Web cadangan

Bangun Flutter dengan `--no-web-resources-cdn --dart-define=API_URL=http://localhost:8001/api/v1` agar CanvasKit tersedia di laptop. Sajikan frontend/build/web pada loopback port 8081. Gunakan profil backend lokal dengan origin http://localhost:8081 dan database demo. Petunjuk menjalankan backend, worker dan Fonnte tetap ada di [panduan gladi Fonnte](demo-handoff-2026-11-18.md). Pengiriman nyata memerlukan nomor dan invoice uji yang disetujui.

## Bukti gladi 25 November

- PostgreSQL terisolasi: 215 tes dan 38 subtes lulus, termasuk saldo setelah ekspor, impor ulang tanpa duplikasi, operasi pertama dari database kosong, dan pembatasan persetujuan staf dengan identitas simulasi.
- Flutter: 180 tes lulus. Build web rilis dengan CanvasKit lokal berhasil. Analyzer melaporkan 30 pemberitahuan deprecasi, tanpa error atau peringatan.
- Chrome pada 320 × 568, 390 × 844, dan 800 × 360: Tagihan kosong, unduh Excel, pilih berkas, periksa pratinjau, lalu konfirmasi eksplisit. API dicegat menggunakan data simulasi. Pengujian ini tidak mengirim pesan atau menulis data bisnis utama.
- 28 frame FigCraft diperiksa. 25 memiliki tangkapan pembanding, tiga frame pembayaran belum punya layar tersendiri. Daftar temuan ada di [audit FigCraft](../../anti-slop/audit-figcraft-2026-11-25.md). Escape pada dialog perpanjangan masih gagal pada 320 × 568.
- Uji tambahan memakai Better Auth asli dan PostgreSQL terisolasi membuktikan dua pendaftaran, blokir login sebelum persetujuan, persetujuan admin, login dengan username/password, dan Tagihan kosong sesudah masuk. Pengiriman Fonnte nyata masih menunggu gladi.

APK debug untuk USB tersedia di `frontend/build/app/outputs/flutter-apk/app-debug.apk`. Tanda tangan debug dan integritas arsip berhasil diverifikasi. Build memakai API loopback port 8001. APK terpasang di vivo 1910 dan menampilkan **Daftar akun staf**. HP mendapat HTTP 200 dari API demo lewat ADB reverse. Login dan impor Excel langsung di HP masih menunggu gladi.
