# KAMARTHA — demo lokal

Demo pertama menunjukkan alur pengelola dan pratinjau Excel dengan database
lokal khusus presentasi. WA tampil sebagai prototipe uji yang nonaktif.

## Menjalankan demo

Pastikan port 8001 dan 8081 kosong. Dari root workspace jalankan:

```powershell
backend\.venv\Scripts\python.exe ops\local_demo.py --database kamartha_demo_presentation --port 8001 --origin http://localhost:8081
```

Pastikan terminal menampilkan nama database tersebut. Skrip memeriksa PostgreSQL
lokal, menjalankan migrasi pada database demo, dan memakai Storage sementara.
Gunakan kode setup lokal dari konfigurasi privat jika browser memintanya.

Bila belum ada hasil build, jalankan dari folder `frontend`:

```powershell
flutter build web --release --no-web-resources-cdn --dart-define=API_URL=http://localhost:8001/api/v1
```

Kembali ke root dan jalankan di terminal lain:

```powershell
backend\.venv\Scripts\python.exe -m http.server 8081 --bind 127.0.0.1 --directory frontend/build/web
```

Buka <http://localhost:8081>. Build ini memuat CanvasKit dari server lokal.
Setelah selesai, tekan Ctrl+C di terminal server
berkas dan backend. Database demo dapat dipakai lagi.

## Tes APK Android debug lewat USB

Sambungkan HP, aktifkan USB debugging, dan izinkan komputer ini di HP.
Backend debug memakai PostgreSQL sekali pakai dan WA nonaktif. Jalankan dari
root workspace setelah memastikan port 8001 kosong:

```powershell
backend\.venv\Scripts\python.exe ops\test_postgres.py --android-demo
```

Build dari folder `frontend`, lalu dari root cek perangkat dan teruskan port:

```powershell
flutter build apk --debug --dart-define=API_URL=http://127.0.0.1:8001/api/v1
```

```powershell
& D:/dev/android-sdk/platform-tools/adb.exe devices -l
& D:/dev/android-sdk/platform-tools/adb.exe reverse tcp:8001 tcp:8001
& D:/dev/android-sdk/platform-tools/adb.exe install -r frontend/build/app/outputs/flutter-apk/app-debug.apk
```

Buka KAMARTHA di HP dan gunakan akun database debug. Jika perlu setup awal,
isi kode setup lokal dari konfigurasi privat. Bisa memakai
`KAMARTHA_ANDROID_SETUP_CODE` jika kode lokal belum disiapkan. Sesi Android debug disimpan
di memori. Menutup proses aplikasi memerlukan login ulang.

Setelah tes, hentikan backend dengan Ctrl+C dan hapus penerusan port dengan
`adb reverse --remove tcp:8001`. Menghentikan backend sekaligus membuang
database demo sekali pakai.

## Urutan presentasi

1. Masuk dan buka formulir kamar. Tunjukkan tipe Standar dan pilihan kapasitas
   1 atau 2. Kembali tanpa menyimpan.
2. Buka **Menu → Data awal**. Di database demo, simpan tanggal batas yang
   sesuai periode contoh. Pilih **Impor Excel**, buka pratinjau workbook v2,
   dan berhenti di pratinjau. Untuk contoh v2 lima kamar, pakai 2026-11-12.
3. Jelaskan validasi per baris, konflik existing, dan invoice periode berjalan
   yang tetap tercatat saat lunas. Konfirmasi hanya menghasilkan draft.
   Finalisasi terpisah. Draft utama yang belum lengkap perlu pilihan kamar,
   penanggung jawab, dan penghuni dari pengelola sebelum impor utama.
4. Tunjukkan **WA otomatis (uji)** dalam keadaan nonaktif. Pengujian
   terisolasi dapat membuktikan jadwal dan logika duplikasi. Pengiriman nyata
   perlu uji di HP penerima.

## Gladi Fonnte untuk 26 November

Dari root, jalankan `backend\.venv\Scripts\python.exe ops\presentation_pg.py`
dan biarkan terminal terbuka. Cluster terpisah di loopback port 55432 menyimpan data
di `scratch/presentation-postgres/data`. Saat demo berakhir, hentikan API dan worker
sebelum menekan Ctrl+C di terminal PostgreSQL. Mulai lagi dengan perintah yang
sama untuk memakai riwayat pengiriman sebelumnya. Gunakan hanya database demo ACTIVE dengan
tagihan bersisa dan kontak uji yang disetujui. Sediakan tagihan lain untuk
presentasi Kamis. Persetujuan impor/finalisasi data tetap terpisah.

1. Tautkan perangkat pengirim di dashboard Fonnte. Masukkan satu token perangkat
   ke `FONNTE_TOKEN` di `backend/.env`, isi `WHATSAPP_ALLOWED_NUMBERS` dengan
   nomor uji dan `WHATSAPP_DEMO_INVOICE_IDS` dengan UUID tagihan yang boleh
   dikirim pada sesi ini. Saat gladi, keluarkan UUID khusus Kamis dari daftar.
   API dan worker membaca file privat yang sama saat mulai.
2. Dari root, jalankan API untuk APK debug lewat USB. Jalankan `adb reverse tcp:8001 tcp:8001`
   di laptop. Pasang APK hasil build terbaru agar status antrean terlihat.
   Untuk alternatif web, ganti origin menjadi `http://localhost:8081` dan jalankan
   server web statis di port 8081 seperti langkah sebelumnya.
3. Untuk pengecekan otomatis harian, jalankan worker di terminal kedua. Worker
   mulai memeriksa pada 09.00 WITA. Laptop, worker, dan akses internet harus aktif.
   Untuk simulasi, hentikan worker kontinu dahulu lalu gunakan worker satu tanggal.
   Simulasi ini tetap mengirim WA nyata dan memakai slot tagihan/tahap yang sama.

```powershell
# Terminal API Android
backend\.venv\Scripts\python.exe ops\local_demo.py --portable --database kamartha_demo_presentation --port 8001 --origin http://127.0.0.1:8001 --fonnte

# Terminal worker: pilih mode kontinu ATAU mode satu tanggal
backend\.venv\Scripts\python.exe ops\local_demo.py --portable --database kamartha_demo_presentation --fonnte --worker

# Contoh jika tanggal jatuh tempo invoice uji 26 November
backend\.venv\Scripts\python.exe ops\local_demo.py --portable --database kamartha_demo_presentation --fonnte --worker --worker-date 2026-11-23
backend\.venv\Scripts\python.exe ops\local_demo.py --portable --database kamartha_demo_presentation --fonnte --worker --worker-date 2026-11-26
```

Catat tanggal simulasi, ID pesan dari menu WA, tahap, dan waktu saat pesan
terlihat di HP penerima (WITA). Samarkan nomor dalam bukti. Ulangi tiap tanggal
pada database yang sama: hasil harus menunjukkan sudah pernah diproses dan
tidak ada pesan tambahan. Untuk uji lunas, gunakan tagihan uji terpisah,
catat pembayaran yang disetujui setelah H-3, lalu periksa jatuh tempo dilewati.
Diterima Fonnte berarti masuk antrean. Jika hasil belum pasti, periksa riwayat
Fonnte dan HP. Pertahankan riwayat lokal saat mencoba kembali.

Untuk gladi Excel, login di HP, pilih berkas v2 di Data awal dan berhenti di
pratinjau. Untuk contoh lima kamar gunakan cutover 2026-11-12 pada database
persiapan demo. Pisahkan sesi ini dari database ACTIVE pengingat.
Hentikan worker dan API dengan Ctrl+C. Database demo persisten menyimpan riwayat.

### Bukti gladi lokal 24 November

- PostgreSQL presentasi di 127.0.0.1:55432 berhasil dimulai. Pada pemeriksaan
  awal database `kamartha_demo_presentation` berada di PREPARATION, revisi
  0009, dengan nol invoice dan nol pengingat. Untuk membuka API sebelum nomor
  dan invoice disetujui, jalankan perintah API di atas tanpa `--fonnte`.
- Suite PostgreSQL sekali pakai: 212 tes dan 38 subtes lulus pada putaran
  ulang. Putaran pertama gagal pada setup login satu tes konkurensi.
  Kasus Fonnte memakai respons HTTP tiruan untuk kedua tahap, pengulangan,
  penolakan, timeout dan respons tanpa ID. Pembayaran setelah H-3 diuji.
- Flutter: 179 tes lulus. Analyzer menghasilkan 30 info deprecation. Build
  release web dan APK debug ARM64 berhasil. Smoke browser sintetis impor lulus
  pada tiga ukuran. Di Chrome 390×844, login asli dan preview Excel v2 juga
  lulus terhadap FastAPI dengan PostgreSQL sekali pakai; hasilnya lima kamar.
  Permintaan konfirmasi dan finalisasi diblokir pada gladi browser ini.
- Bukti lokal pratinjau: `scratch/fonnte-real-excel-preview.png`. Belum ada
  penerimaan WA yang teramati di HP atau verifikasi APK baru pada HP fisik.

## Bukti pengujian 18 November

- `backend\.venv\Scripts\python.exe ops\test_postgres.py tests -q --tb=short`:
  208 tes dan 38 subtes lulus pada PostgreSQL loopback sekali pakai. Termasuk
  privilege migration 0008, backup/restore isi reminder, impor v2, persaingan
  dua worker, dan rekonsiliasi ack. ACL direktori Windows dikecualikan dari
  round-trip fixture. Fungsi proteksi backup operasional tetap dipakai.
- `flutter test --reporter expanded`: 177 lulus. Analyzer SDK aktif
  melaporkan 30 info deprecation Material tanpa warning/error.
  `pubspec.lock` tetap sama.
- `npm test`: dua tes ledger lulus dengan transport tiruan.
- Release web tanpa CDN berhasil. Browser smoke impor dengan API sintetis
  lulus di 320 × 568, 390 × 844, dan 800 × 360. Konfirmasi di browser memakai
  respons tiruan; perubahan draft diuji terpisah pada PostgreSQL terisolasi.
- Browser WA dengan status sintetis nonaktif dan tombol perbarui lulus di
  320 × 568, 390 × 844, dan 1280 × 900.
- Smoke FigCraft lengkap berhenti pada 320 × 568 karena Escape tidak menutup
  dialog perpanjangan kontrak setelah input diedit. Lihat audit AFTER 014.
- QR nyata, penerimaan pesan di HP, build container, dan deployment belum
  diverifikasi. Workspace ini tidak menyediakan Docker.
