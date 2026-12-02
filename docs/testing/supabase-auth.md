# Login staf dengan Supabase Auth

Staf mengisi nomor HP Indonesia, username dan password di KAMARTHA. FastAPI meminta OTP melalui Supabase Auth. Setelah OTP diverifikasi, FastAPI menyimpan password di Supabase Auth dan menautkan identitas staf ke akun KAMARTHA berstatus menunggu. Admin menyetujui staf lewat menu Akses staf. Staf kemudian masuk dengan username dan password. FastAPI mencari nomor secara privat dan menerbitkan cookie sesi KAMARTHA. Persetujuan dan peran admin tersimpan di PostgreSQL KAMARTHA.

## Konfigurasi dan uji lokal

- Aktifkan penyedia Phone dan konfirmasi nomor pada proyek Supabase Auth uji. Atur penyedia pengiriman SMS dan OTP enam digit. Jalur bawaan aplikasi meminta SMS. WhatsApp memerlukan konfigurasi pengiriman tersendiri. Fonnte pengingat tagihan tetap terpisah.
- Untuk FastAPI, isi `SUPABASE_AUTH_PUBLISHABLE_KEY`. `SUPABASE_AUTH_URL` dapat diisi untuk instalasi uji lokal. Jika kosong, FastAPI memakai `SUPABASE_URL`. Aktifkan `STAFF_REGISTRATION_ENABLED=true` setelah penyedia siap. Simpan nilai konfigurasi di lingkungan FastAPI.
- Pilih nomor uji dan kode tetap di konfigurasi Supabase lokal untuk menguji alur tanpa SMS sungguhan. Set `KAMARTHA_DEMO_SUPABASE_AUTH_URL` ke origin loopback Supabase uji dan isi `KAMARTHA_DEMO_SUPABASE_AUTH_KEY` secara privat. Jalankan `backend\.venv\Scripts\python.exe ops\test_postgres.py --android-demo` dari root proyek. Gunakan `--legacy-setup` untuk penyiapan pengelola lokal memakai kode setup.
- Jalankan suite PostgreSQL terisolasi dengan `backend\.venv\Scripts\python.exe ops\test_postgres.py tests -q --tb=short`. Tes integrasi memakai simulasi respons Supabase. Gladi Supabase sesungguhnya memerlukan runtime Auth uji. Jalankan daftar, OTP, persetujuan, login, Tagihan, ganti password, dan logout dari Flutter.

## Akun lama dan migrasi hosted

1. Tentukan proyek target dan minta persetujuan. Cadangkan PostgreSQL dan Storage, verifikasi pemulihan terisolasi, lalu jalankan migrasi `0012_supabase_auth`. Siapkan ekspor identitas lama sesuai prosedur penyedianya. Skema aplikasi menjaga ID manager serta relasi, peran dan status lama.
2. Pengelola lama dengan password lokal tetap bisa masuk. Tentukan admin awal menggunakan UUID manager yang sudah diverifikasi operator. Di lingkungan demo, gunakan `python -m app.modules.auth.promote UUID_MANAGER` dari backend dengan target PostgreSQL lokal yang sudah dikonfirmasi. Di hosted, operator yang berwenang menetapkan peran pada UUID terverifikasi setelah perubahan akun disetujui.
3. Untuk staf Better Auth lama, admin memeriksa pemilik akun, menyetujui UUID manager tujuan dan nomor HP secara independen, lalu mencatat persetujuan di catatan operasi. Pemilik membuat identitas Supabase Auth melalui alur OTP yang dipercaya dan memilih passwordnya sendiri, misalnya lewat alat onboarding privat yang memakai `signInWithOtp`, `verifyOtp` dan `updateUser`. Untuk akun lama, proses ini berjalan tanpa mengirim pendaftaran KAMARTHA baru.
4. Operator membaca UUID pengguna dari Supabase Auth dan memastikan nomor serta waktu konfirmasinya sesuai persetujuan. Dalam transaksi PostgreSQL, tautkan hanya baris manager yang disetujui dengan filter UUID manager, `auth_subject IS NOT NULL` dan `supabase_auth_id IS NULL`. Isi `supabase_auth_id` dengan UUID yang diverifikasi dan `staff_whatsapp_number` dengan nomor E.164 tersebut. Periksa satu baris berubah, cabut sesi manager tersebut, lalu commit. Jika nomor atau UUID bertabrakan, batalkan transaksi dan periksa konflik. Biarkan `auth_subject` lama, `is_active`, `is_staff_admin` dan ID manager tetap tersimpan untuk transisi. Minta pemilik menguji login secara privat.
5. Uji login dan approval di lingkungan uji sebelum menyalakan pendaftaran hosted. Endpoint bisnis tetap melalui FastAPI. Runtime Node Better Auth lama hanya diperlukan bila menjalankan rollback aplikasi dengan akun lama.

## Rollback

Matikan pendaftaran dan kembalikan versi FastAPI serta Flutter sebelumnya beserta layanan identitas lamanya. Simpan skema tambahan dan audit keputusan penautan. Akun yang dibuat hanya melalui Supabase Auth memerlukan rilis Supabase Auth untuk masuk. Uji daftar akun yang terdampak pada salinan data sebelum menentukan waktu rollback. Pemulihan database hosted memerlukan persetujuan terpisah.
