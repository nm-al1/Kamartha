# UML dan Alur Kamartha

| Metadata | Nilai |
| --- | --- |
| Versi | 1.1 |
| Acuan | PRD.md 1.1 dan architecture.md 1.0 (architecture.md belum diselaraskan dengan v1.1; lihat 12) |
| Target | Flutter Web responsif → Python/FastAPI → PostgreSQL dan Storage Supabase; Supabase Auth untuk identitas staf; Fonnte untuk pengingat WA uji |
| Pengguna aplikasi | Satu pengelola awal dan staf yang disetujui admin staf untuk satu kos; penghuni tidak memiliki login |
| Status | Rancangan untuk implementasi dan sinkronisasi proposal; belum bukti pengujian. Versi 1.1 menyelaraskan rancangan dengan kode yang sudah ada |

Simpan file ini di `docs/uml.md` bersama `docs/PRD.md` dan `docs/architecture.md` dalam proyek. Isi file mencakup sumber diagram yang dapat dibaca agent AI, pemetaan use case dan aturan implementasi. Rancangan ini mengikuti keputusan terbaru; diagram pada proposal versi 6 belum otomatis ikut berubah.

## 1. Petunjuk untuk agent AI

1. Baca PRD untuk kebutuhan dan acceptance criteria, architecture untuk mekanisme teknis, lalu file ini untuk interaksi/relasi. Jangan menebak kebutuhan hanya dari gambar.
2. Jika dokumen bertentangan, laporkan perbedaan sebelum mengubah perilaku; PRD adalah acuan kebutuhan produk dan architecture acuan implementasi. Jangan diam-diam mengganti login, target platform atau sistem pembayaran.
3. Nama domain Indonesia pada diagram dipetakan ke nama Python/SQL yang konsisten. Tabel rinci, nullability, indeks dan migration akan ditetapkan di database.md; class diagram bukan DDL final.
4. Semua penulisan bisnis lewat FastAPI. Flutter tidak mengakses tabel bisnis langsung. Gateway pembayaran tidak digunakan. *(v1.1: Supabase Auth dipakai hanya untuk identitas, OTP dan password staf; FastAPI tetap menerbitkan sesi KAMARTHA, memeriksa CSRF, origin, peran dan akses bisnis. Pengiriman WA otomatis hanya untuk pengingat uji lewat Fonnte pada nomor dan tagihan yang disetujui; pesan konfirmasi pembayaran tetap manual.)*
5. Simpan kontrak/penghunian/tagihan, penerimaan/alokasi, perubahan kontak dan finalisasi secara atomik serta idempoten. Cek saldo dan benturan di server dalam transaksi dengan lock kos.
6. Diagram disederhanakan agar terbaca; dependency autentikasi, CSRF, log request dan validasi tetap berlaku walau tidak digambar ulang di setiap langkah.
7. Unit/feature test mengikuti AC PRD. Control flow untuk white box wajib dibuat dari kode aktual, bukan menganggap activity diagram rancangan sebagai hasil white box.

### Format diagram

Use case memakai PlantUML karena memiliki notasi aktor/oval/batas sistem UML. Bagian lain memakai Mermaid: classDiagram, sequenceDiagram, stateDiagram-v2 dan flowchart. Flowchart pada bagian activity adalah representasi alur aktivitas, bukan klaim notasi activity UML penuh. Markdown viewer perlu dukungan Mermaid dan, untuk diagram use case, plugin PlantUML. Agent AI tetap dapat membaca semua sumber tanpa renderer.

## 2. Aktor dan use case

Pengelola merupakan aktor utama. Penghuni menerima komunikasi serta membayar di luar aplikasi, sehingga tidak dihubungkan seolah mengoperasikan sistem. WhatsApp adalah aplikasi eksternal yang dibuka setelah pratinjau pada pesan manual. Database, FastAPI dan Flutter adalah komponen, bukan aktor manusia tambahan. *(v1.1: Staf dan Admin staf menjadi aktor manusia. Supabase Auth dan Fonnte digambar sebagai sistem eksternal karena menjadi sumber OTP/identitas dan jalur pengingat WA. Admin staf adalah staf yang memegang hak persetujuan.)*

### 2.1 Use case utama

```plantuml
@startuml
left to right direction
actor Pengelola as P
actor Staf as S
actor "Admin staf" as AS
actor "Supabase Auth" as SB <<sistem>>
actor "Fonnte" as FN <<sistem>>
AS --|> S
rectangle "Kamartha" {
  usecase "UC-01\nKelola autentikasi" as U01
  usecase "UC-02\nKelola kamar" as U02
  usecase "UC-03\nKelola penghuni" as U03
  usecase "UC-04\nKelola masa sewa" as U04
  usecase "UC-05\nKelola tagihan dan pembayaran" as U05
  usecase "UC-06\nKelola pengeluaran" as U06
  usecase "UC-07\nLihat dashboard dan pengingat" as U07
  usecase "UC-08\nLihat laporan kas" as U08
  usecase "UC-09\nSiapkan pesan WhatsApp" as U09
  usecase "UC-10\nInisialisasi data lama" as U10
  usecase "UC-11\nRegistrasi awal pengelola" as U11
  usecase "UC-12\nDaftar dan verifikasi staf" as U12
  usecase "UC-13\nSetujui staf" as U13
  usecase "UC-14\nKirim pengingat WA otomatis" as U14
}
P -- U01
P -- U02
P -- U03
P -- U04
P -- U05
P -- U06
P -- U07
P -- U08
P -- U09
P -- U10
P -- U11
S -- U12
S -- U01
S -- U02
S -- U05
AS -- U13
SB -- U12
SB -- U01
FN -- U14
note right of U12
  v1.1. Tanpa email. Akun berstatus menunggu
  sampai admin staf menyetujui.
end note
note right of U14
  v1.1. Hanya nomor dan tagihan uji yang disetujui.
  Dijalankan worker; Pengelola atau Staf dapat memicu manual.
end note
note right of U11
  Hanya sebelum akun pertama ada,
  wajib kode setup yang sah.
end note
note right of U10
  Hanya mode Persiapan.
  Setelah finalisasi saldo awal terkunci.
end note
note right of U09
  Tinjau pesan, buka WhatsApp,
  pengelola menekan Kirim sendiri.
end note
@enduml
```

Diagram utama mempertahankan sebelas UC proposal dan menambah UC-12 sampai UC-14 pada v1.1 *(di bawah ini "sebelas UC" menunjuk proposal awal)*. Staf yang sudah disetujui memakai UC-01 sampai UC-09 seperti pengelola; hanya UC-13 dibatasi untuk admin staf. Subaktivitas seperti penggantian penghuni atau pembatalan pembayaran tidak harus menjadi UC utama baru. Login adalah prasyarat operasi, bukan hubungan include yang berarti melakukan login ulang pada setiap tindakan. UC-09 adalah tindakan terpisah yang opsional setelah pembayaran atau dari konteks tagihan/akhir sewa/detail penghuni; simpan pembayaran tidak bergantung pada pengiriman pesan.

### 2.2 Kontrak use case

| ID | Ruang lingkup dan prasyarat | Hasil / pengecualian utama | Rujukan |
| --- | --- | --- | --- |
| UC-01 | Login/logout/ganti password; username dan password | Sesi server; password lama wajib saat ganti; logout mencabut sesi; percobaan dibatasi | KF-08; AC-02/03 |
| UC-02 | Lihat/tambah/ubah kamar, dukungan hunian dan harga referensi; login | Nomor unik, harga valid; tidak menghapus kamar bersejarah atau merusak kontrak | KF-01; AC-04/09/12/13 |
| UC-03 | Lihat/tambah/ubah penghuni, identitas dan WA; login | Riwayat dipertahankan; WA tidak valid hanya menghalangi aksi pesan | KF-02; AC-05/07/10/11/37 |
| UC-04 | Mode Aktif: kontrak, perpanjang, pengganti, kontak, keluar dan lanjutan | Paket snapshot, Penghunian per orang, satu kontak; tidak membuat kamar kosong palsu | KF-03; AC-06–14/18/37–40 |
| UC-05 | Mode Aktif: tagihan, cicilan Cash/Transfer/QRIS, alokasi dan pembatalan | Satu tagihan per periode; penerimaan induk dengan alokasi; tidak lebih bayar atau menggandakan kas | KF-04/05; AC-15–24/36/41–47 |
| UC-06 | Mode Aktif: catat/koreksi/batalkan biaya | Pengeluaran Valid masuk kas; audit nilai lama/baru; pembatalan beralasan, bukan hapus permanen | KF-06; AC-29/36/49/50 |
| UC-07 | Mode Aktif: buka dashboard/pengingat | Sinkronisasi tagihan lebih dahulu; H−3, tunggakan dan akhir sewa dipisahkan | KF-09; AC-12/31/32/42 |
| UC-08 | Mode Aktif: pilih rentang tanggal laporan | Kas induk Valid sekali; pengeluaran Valid; saldo lama dikecualikan, tanggal penerimaan bukan waktu input | KF-07; AC-23/25/29/30/41/45/47/49/50 |
| UC-09 | Login, konteks valid dan kontak WA valid | Pratinjau penerima/teks lalu buka WA; tidak mengklaim terkirim atau mengubah saldo | KF-10; AC-33–35/39/48 |
| UC-10 | Mode Persiapan: formulir data awal, rekap dan finalisasi | Saldo awal per periode; finalisasi atomik; transaksi operasional belum dibuka sebelum selesai | KF-11; AC-25–28/44 |
| UC-11 | Akun belum ada dan kode setup sah | Satu akun dibuat; registrasi ditutup termasuk terhadap permintaan bersamaan. Akun setup bertanda admin staf | KF-12; AC-01 |
| UC-12 | Pendaftaran staf dinyalakan, sudah ada admin staf aktif; nama, username, nomor HP Indonesia, password | OTP lewat Supabase Auth; akun berstatus menunggu. Ditolak: OTP salah, username/nomor ganda, pendaftaran mati, belum ada admin | KF-13; AC-51/52 |
| UC-13 | Admin staf login; ada akun menunggu | Akun menjadi Aktif; staf biasa ditolak 403. Belum ada penolakan eksplisit | KF-13; AC-53/54 |
| UC-14 | Mode Aktif; fitur dinyalakan; nomor dan tagihan uji disetujui | Pesan H−3 dan hari jatuh tempo, satu per tagihan/tahap; status antrean disimpan; tidak mengubah saldo | KF-14; AC-55–57 |

Baca-only data persiapan digunakan untuk rekonsiliasi, bukan laporan kas operasional fiktif. Pembuatan tagihan pertama adalah bagian wajib simpan kontrak baru. Pelengkapan periode berikutnya adalah operasi idempoten saat dashboard/tagihan dibuka, bukan pengiriman otomatis terjadwal. *(v1.1: worker pengingat juga memanggil sinkronisasi yang sama satu kali per hari bisnis sebelum mengirim pengingat uji; aturan pembentukan tagihan tidak berubah.)*

## 3. Activity: penyiapan dan data awal

Diagram A-01; UC-11/01/10; AC-01–03/25–28/44.

```mermaid
flowchart TD
    A["Buka Kamartha"] --> B{"Akun sudah ada?"}
    B -->|"Belum"| C["Isi kode setup dan kredensial"]
    C --> D{"Setup sah dan akun masih belum ada?"}
    D -->|"Tidak"| E["Tolak tanpa membuat akun"]
    E --> A
    D -->|"Ya"| F["Buat akun tunggal dan tutup setup"]
    B -->|"Sudah"| G["Login"]
    F --> G
    G --> H{"Sesi sah?"}
    H -->|"Tidak"| G
    H -->|"Ya"| I{"Mode Persiapan?"}
    I -->|"Tidak"| J["Operasional aktif"]
    I -->|"Ya"| K["Isi tanggal cutover, kamar, penghuni dan kontrak lama"]
    K --> L["Isi nominal dan agregat pembayaran lama per periode"]
    L --> M["Tinjau rekap bersama catatan mitra"]
    M --> N{"Data valid dan rekap cocok?"}
    N -->|"Tidak"| K
    N -->|"Ya"| O["Finalisasi atomik dan kunci saldo awal"]
    O --> J
```

Tagihan berjalan yang sudah lunas tetap dimasukkan untuk menghindari tagihan ulang. Saldo pembayaran sebelum cutover tidak masuk kas baru. Utang periode lama dan mantan penghuni tetap dapat dimigrasi. Transaksi nyata sejak cutover yang terjadi selama Persiapan dicatat sementara lalu dimasukkan setelah finalisasi dengan tanggal penerimaan sebenarnya.

## 4. Activity: kontrak dan penghunian

### A-02 Kontrak baru

UC-04; AC-06–09/14.

```mermaid
flowchart TD
    A["Pilih kamar dan paket 1 atau 2 orang"] --> B["Isi 1 atau 2 nama, kontak penanggung jawab, periode dan harga"]
    B --> C{"Mode Aktif, kapasitas dan tanggal sah?"}
    C -->|"Tidak"| X["Tampilkan kesalahan tanpa perubahan"]
    C -->|"Ya"| D["Mulai transaksi dan kunci kos"]
    D --> E{"Tidak benturan kamar, orang atau hunian lama?"}
    E -->|"Tidak"| R["Rollback"]
    R --> X
    E -->|"Ya"| F["Simpan snapshot kontrak dan Penghunian"]
    F --> G["Buat tagihan periode pertama"]
    G --> H{"Semua penyimpanan berhasil?"}
    H -->|"Tidak"| R
    H -->|"Ya"| I["Commit bersama hasil idempotency"]
    I --> J["Tampilkan kontrak; belum menyatakan uang diterima"]
```

### A-03 Keluar per orang dan pengganti

UC-04; AC-10–14/18/37–40.

```mermaid
flowchart TD
    A["Pilih penghuni dan tanggal keluar sebenarnya"] --> B{"Masih ada penghuni lain?"}
    B -->|"Ya"| C{"Yang keluar penanggung jawab?"}
    C -->|"Ya"| D["Pilih penerus yang masih tinggal"]
    C -->|"Tidak"| E["Pertahankan kontak yang masih tinggal"]
    D --> F["Validasi dan simpan keluar serta riwayat kontak atomik"]
    E --> F
    F --> G["Harga, akhir sewa dan tagihan tetap"]
    G --> H{"Tambah pengganti pada paket 2 orang?"}
    H -->|"Tidak"| Z["Tampilkan penghuni terkini dan riwayat"]
    H -->|"Ya"| I{"Kontrak belum berakhir dan tanggal masuk sah?"}
    I -->|"Tidak"| J["Tolak pengganti; gunakan kontrak baru bila diperlukan"]
    I -->|"Ya"| K{"Maksimal 2 bersamaan dan orang tidak benturan?"}
    K -->|"Tidak"| J
    K -->|"Ya"| L["Tambah Penghunian baru tanpa menimpa nama lama"]
    L --> Z
    B -->|"Tidak"| M["Periksa pengakhiran dan tagihan periode mendatang"]
    M --> N{"Periode dipotong sudah menerima uang?"}
    N -->|"Ya"| O["Tolak pengakhiran yang memotong periode berbayar"]
    N -->|"Tidak"| P["Batalkan tagihan mendatang yang sah dengan alasan"]
    P --> Q["Simpan seluruh keluar dan penutupan hunian atomik"]
    Q --> R["Kamar tersedia jika tidak tertahan kontrak lain; utang tetap"]
```

Cabang yang ditolak tidak menyimpan tanggal keluar/penutupan sebagian. Tagihan periode yang sudah dimulai tetap menjadi kewajiban tanpa prorata/refund. Jika yang keluar bukan orang terakhir, tidak membatalkan tagihan. Pengganti tidak otomatis menanggung atau membagi utang lama. Perubahan kontak bukan transfer utang. Tanggal masuk pengganti minimal batas keluar orang yang diganti, tidak masa depan, dan sebelum akhir kontrak.

Perpanjangan sebelum kontrak berakhir hanya menambah periode penuh dengan paket/harga sama. Paket/harga berubah atau permintaan setelah habis memakai kontrak baru sesuai batas sah; hubungan lama dapat ditutup sebagai Dilanjutkan tanpa membuat keluar fisik palsu. Jangan otomatis memundurkan tanggal kontrak untuk menutupi jeda yang belum disepakati.

## 5. Activity: tagihan dan pembayaran

### A-04 Pelengkapan tagihan pada pembukaan menu

UC-05/07; AC-15–17/26/31.

```mermaid
flowchart TD
    A["Buka dashboard atau tagihan"] --> B["POST billing/synchronize"]
    B --> C["Kunci kos dan baca tanggal WITA serta kontrak efektif"]
    C --> D["Hitung periode dari jangkar kalender asli"]
    D --> E{"Periode sah sudah tersedia sejak H-3?"}
    E -->|"Tidak"| F["Lewati periode yang belum tersedia atau di luar kontrak"]
    E -->|"Ya"| G{"Kunci kontrak dan awal periode sudah ada?"}
    G -->|"Ya"| H["Pertahankan catatan termasuk yang Batal"]
    G -->|"Tidak"| I{"Periode operasional yang boleh dibuat?"}
    I -->|"Tidak"| J["Gunakan data awal; jangan rekonstruksi sejarah"]
    I -->|"Ya"| K["Buat satu tagihan dari snapshot harga"]
    F --> L["Selesaikan semua kandidat lalu commit"]
    H --> L
    J --> L
    K --> L
    L --> M["GET daftar dan status terbaru"]
```

Evaluasi E–K diulang untuk setiap kandidat periode termasuk periode operasional terlewat. Periode yang melintasi cutover sudah diwakili data awal. Jika sinkronisasi gagal, jangan menampilkan ringkasan sebagai sudah mutakhir. Sewa berakhir tanggal 10 April tanpa perpanjangan tidak membuat tagihan mulai 10 April; pengingat akhir sewa tetap bisa muncul H−3.

### A-05 Penerimaan uang

UC-05; AC-19–24/41–47.

```mermaid
flowchart TD
    A["Pengelola memastikan uang benar-benar diterima"] --> B["Isi tanggal penerimaan, metode dan total uang"]
    B --> C["Pilih tagihan satu masa sewa dan isi alokasi; bukti opsional"]
    C --> D["Kirim dengan idempotency key"]
    D --> E["Mulai transaksi dan kunci kos"]
    E --> F{"Key sudah sukses dengan payload sama?"}
    F -->|"Ya"| G["Kembalikan hasil lama tanpa pembayaran baru"]
    F -->|"Tidak"| H{"Key tidak konflik dan semua validasi lolos?"}
    H -->|"Tidak"| I["Rollback; tampilkan alasan"]
    H -->|"Ya"| J["Simpan satu penerimaan, seluruh alokasi dan hasil idempotency"]
    J --> K{"Commit berhasil?"}
    K -->|"Tidak"| I
    K -->|"Ya"| L["Tampilkan saldo dan status terbaru"]
    G --> L
    L --> M{"Pengelola memilih konfirmasi WA?"}
    M -->|"Tidak"| N["Selesai"]
    M -->|"Ya"| O["Tinjau pesan dan buka WhatsApp"]
    O --> N
```

Validasi H meliputi mode Aktif, tanggal sah, metode Cash/Transfer/QRIS, tagihan Aktif dalam masa sewa sama, alokasi positif maksimal sisa, total alokasi tepat sama dengan penerimaan dan lampiran staged sah bila dipakai. Saldo dibaca ulang di dalam transaksi; bukan memakai sisa dari layar lama. Pembayaran setelah sewa berakhir boleh untuk utang, tanpa membuka hunian/kontrak kembali.

Jika respons hilang sesudah commit, retry dengan key yang sama, bukan menebak pembayaran gagal lalu membuat key baru. Jika tanggal atau alokasi salah, batalkan seluruh penerimaan beralasan dan input ulang; tidak mengubah catatan asal secara diam-diam.

## 6. Activity: pengeluaran dan laporan

A-06; UC-06/08; AC-29/30/49/50.

```mermaid
flowchart TD
    A["Pilih catat, koreksi atau batalkan pengeluaran"] --> B["Isi nilai valid; alasan wajib untuk koreksi atau batal"]
    B --> C["Kunci kos; periksa versi catatan dan idempotency"]
    C --> D{"Valid dan bukan revisi dari layar lama?"}
    D -->|"Tidak"| E["Tolak tanpa perubahan"]
    D -->|"Ya"| F["Simpan nilai serta audit dalam satu transaksi"]
    F --> G{"Commit berhasil?"}
    G -->|"Tidak"| E
    G -->|"Ya"| H["Baca rekap ulang"]
    H --> I["Pilih rentang laporan termasuk kedua batas tanggal"]
    I --> J{"Rentang sah dan tidak sebelum cutover?"}
    J -->|"Tidak"| K["Tampilkan kesalahan rentang"]
    J -->|"Ya"| L["Baca rincian dan total dalam satu snapshot"]
    L --> M["Pemasukan induk Valid sekali dikurangi pengeluaran Valid"]
```

Pengeluaran listrik/air/Wi-Fi tidak membuat tagihan fasilitas baru bagi penghuni. Nilai lama/baru, pelaku, waktu dan alasan koreksi tetap ada. Pembatalan pencatatan salah bukan uang kembali. Rentang lama bisa berubah akibat koreksi tanggal atau input penerimaan terlambat; laporan bukan snapshot historis yang dibekukan.

### A-07 Pendaftaran dan persetujuan staf (v1.1)

UC-12/13/01; AC-51–54.

```mermaid
flowchart TD
    A["Isi nama, username, nomor HP dan password"] --> B{"Pendaftaran dinyalakan dan ada admin staf aktif?"}
    B -->|"Tidak"| X["Tolak: pendaftaran belum tersedia"]
    B -->|"Ya"| C{"Username dan nomor belum dipakai?"}
    C -->|"Tidak"| Y["Tolak: gunakan username atau nomor lain"]
    C -->|"Ya"| D["Minta OTP lewat Supabase Auth"]
    D --> E["Masukkan kode OTP"]
    E --> F{"Kode sah dan nomor terkonfirmasi?"}
    F -->|"Tidak"| Z["Tolak: kode tidak sah; minta kode baru"]
    F -->|"Ya"| G["Simpan password di Supabase Auth"]
    G --> H["Buat akun KAMARTHA berstatus menunggu"]
    H --> I["Admin staf membuka daftar staf menunggu"]
    I --> J{"Admin staf menyetujui?"}
    J -->|"Belum"| W["Akun tetap menunggu; login ditolak 403"]
    J -->|"Ya"| K["Akun Aktif"]
    K --> L["Staf login dengan username dan password"]
    L --> M["Sesi KAMARTHA terbit; Tagihan dapat dibuka"]
```

Pendaftaran dibatasi percobaannya dan penyediaan akun untuk satu nomor diserialkan agar dua permintaan bersamaan tidak membuat dua akun. Tidak ada email. Belum ada fitur menolak akun secara eksplisit; akun yang tidak disetujui tetap menunggu dan tidak bisa membuka data bisnis.

## 7. Sequence diagram

### S-01 Kontrak baru dan tagihan pertama

UC-04; AC-07–09.

```mermaid
sequenceDiagram
    actor P as Pengelola
    participant F as Flutter
    participant A as FastAPI
    participant D as PostgreSQL
    P->>F: Isi kamar, paket, nama, kontak dan harga
    F->>A: POST leases dengan CSRF dan idempotency key
    A->>A: Validasi sesi, mode dan schema
    A->>D: BEGIN dan lock konfigurasi kos
    A->>D: Periksa key, interval, kapasitas dan hunian tertahan
    alt Data tidak sah atau key konflik
        A->>D: ROLLBACK
        A-->>F: Error terstruktur tanpa perubahan
    else Key sama sudah berhasil
        D-->>A: Hasil sebelumnya
        A->>D: Akhiri transaksi tanpa kontrak baru
        A-->>F: Hasil kontrak yang sama
    else Permintaan baru sah
        A->>D: Simpan kontrak snapshot, Penghunian dan kontak
        A->>D: Simpan satu tagihan pertama dan hasil idempotency
        alt Semua penyimpanan berhasil
            A->>D: COMMIT
            A-->>F: Ringkasan kontrak dan tagihan
        else Ada kegagalan
            A->>D: ROLLBACK
            A-->>F: Gagal tanpa data parsial
        end
    end
```

### S-02 Pembayaran dan alokasi

UC-05; AC-19–24/41–47.

```mermaid
sequenceDiagram
    participant F as Flutter
    participant A as FastAPI
    participant D as PostgreSQL
    F->>A: POST payments, alokasi dan idempotency key
    A->>A: Validasi sesi, CSRF dan schema
    A->>D: BEGIN dan lock konfigurasi kos
    A->>D: Cari scope-key dan baca saldo terbaru
    alt Key sukses dengan payload sama
        D-->>A: Hasil tersimpan
        A->>D: Akhiri transaksi tanpa penerimaan baru
        A-->>F: Hasil lama
    else Konflik key atau validasi gagal
        A->>D: ROLLBACK
        A-->>F: 409 atau 422 tanpa perubahan
    else Pembayaran baru sah
        A->>D: INSERT penerimaan induk dengan waktu server
        A->>D: INSERT seluruh alokasi dan hubungan lampiran
        A->>D: INSERT hasil idempotency
        alt Seluruh operasi berhasil
            A->>D: COMMIT
            A-->>F: ID pembayaran, sisa dan status terbaru
        else Operasi gagal
            A->>D: ROLLBACK
            A-->>F: Error tanpa perubahan saldo
        end
    end
```

### S-03 Lampiran staged

UC-05/06; AC-36; melengkapi kegagalan penyimpanan pada AC-22.

```mermaid
sequenceDiagram
    participant F as Flutter
    participant A as FastAPI
    participant S as Storage privat
    participant D as PostgreSQL
    F->>A: Upload opsional dengan sesi, CSRF dan key
    A->>A: Periksa JPG/PNG/PDF, isi dan batas 2 MB
    alt File tidak sah
        A-->>F: Tolak tanpa menulis transaksi uang
    else File sah
        A->>S: Simpan objek staged dengan path UUID
        A->>D: Simpan metadata, checksum dan hasil upload idempoten
        alt Metadata tersimpan
            A-->>F: attachment_id staged
            F->>A: Simpan transaksi memakai attachment_id
            A->>D: Hubungkan file dalam transaksi bisnis atomik
            A-->>F: Hasil simpan atau kegagalan tanpa perubahan uang
        else Penyimpanan metadata gagal
            A->>S: Usahakan hapus objek tanpa metadata
            A-->>F: Upload gagal; saldo tidak berubah
        end
    end
```

Jika transaksi bisnis gagal, metadata staged tetap dapat dipakai retry sampai kedaluwarsa 24 jam. Maintenance membersihkan staged kedaluwarsa/orphan setelah pemeriksaan referensi. Storage dan PostgreSQL tidak memiliki satu transaksi bersama; jangan menjanjikan rollback objek otomatis oleh SQLAlchemy. Lampiran historis yang terhubung tidak dihapus karena pembayaran dibatalkan atau pengeluaran dikoreksi.

### S-04 Pratinjau dan pembukaan WA

UC-09; AC-33–35/39/48.

```mermaid
sequenceDiagram
    actor P as Pengelola
    participant F as Flutter
    participant A as FastAPI
    participant D as PostgreSQL
    participant W as WhatsApp
    P->>F: Pilih pesan dari konteks yang sah
    F->>A: POST messages/preview
    A->>D: Baca pembayaran, alokasi, sisa dan kontak terbaru
    alt Nomor invalid atau konteks tidak sah
        A-->>F: Alasan aksi tidak tersedia
    else Konteks sah
        A-->>F: Penerima, teks dan tautan yang di-encode
        F-->>P: Tampilkan pratinjau
        opt Pengelola memilih Buka WhatsApp
            F->>W: Buka tautan penerima dan teks
            P->>W: Tinjau atau edit lalu tekan Kirim
        end
    end
    Note over F,A: Klik atau kegagalan WA tidak mengubah saldo
    Note over A,W: Tidak ada callback status terkirim atau dibaca
```

### S-05 Login staf dengan identitas Supabase (v1.1)

UC-01/13; AC-52–54/58.

```mermaid
sequenceDiagram
    actor U as Staf
    participant F as Flutter
    participant A as FastAPI
    participant D as PostgreSQL
    participant SB as Supabase Auth
    U->>F: Isi username dan password
    F->>A: GET auth/csrf lalu POST auth/login dengan token CSRF pra-login
    A->>A: Periksa Origin, cookie pra-login dan token CSRF
    A->>D: BEGIN dan kunci jendela percobaan login
    A->>D: Cari akun dari username; nomor HP tetap privat di server
    alt Akun terhubung ke Supabase
        A->>SB: POST token dengan nomor HP dan password
        SB-->>A: Sesi penyedia dan data pengguna
        A->>A: Cocokkan UUID dan nomor yang sudah terkonfirmasi
        A->>SB: Cabut sesi penyedia lokal
    else Akun lama dengan password lokal
        A->>A: Verifikasi hash password lokal
    end
    alt Username atau password salah
        A->>D: Catat kegagalan lalu COMMIT
        A-->>F: 401 LOGIN_REJECTED
    else Benar tetapi belum disetujui
        A->>D: ROLLBACK
        A-->>F: 403 APPROVAL_PENDING
    else Benar dan akun Aktif
        A->>D: INSERT sesi KAMARTHA dengan hash token dan hash CSRF
        A->>D: COMMIT
        A-->>F: Cookie sesi HttpOnly dan token CSRF baru
    end
    Note over A,SB: Sesi KAMARTHA bukan sesi Supabase. Setiap permintaan berikutnya diperiksa FastAPI
```

### S-06 Pengingat WA otomatis uji (v1.1)

UC-14; AC-55–57.

```mermaid
sequenceDiagram
    participant W as Worker
    participant D as PostgreSQL
    participant FN as Fonnte
    participant H as HP penerima
    loop Setiap 60 detik
        W->>W: Hitung tanggal WITA; lewati bila belum jam uji
        W->>D: Sinkronisasi tagihan satu kali per hari bisnis pada mode Aktif
        W->>D: SENDING lebih dari 2 menit menjadi UNKNOWN
        loop Setiap tagihan uji yang disetujui
            W->>D: BEGIN, kunci kos, baca mode, tagihan, sisa dan kontak
            alt Mode bukan Aktif
                W->>D: ROLLBACK dan hentikan putaran
            else Tahap tidak sah, lunas, Batal, kontak tidak pasti atau nomor di luar daftar
                W->>D: Lewati tanpa pesan
            else Kandidat sah
                W->>D: INSERT pengingat SENDING, unik per tagihan dan tahap
                alt Catatan sudah ada
                    W->>D: Lewati sebagai sudah ada
                else Catatan baru
                    W->>D: COMMIT SENDING
                    W->>FN: Kirim pesan uji
                    FN-->>W: Diterima antrean, terkirim, gagal atau tidak pasti
                    W->>D: UPDATE ke ACCEPTED, SENT, FAILED atau UNKNOWN
                end
            end
        end
    end
    FN-->>H: Pesan, di luar kendali aplikasi
    Note over W,H: ACCEPTED dan UNKNOWN bukan bukti terkirim. Bukti berasal dari HP penerima
```

Worker dijalankan sebagai satu proses terpisah. Kegagalan satu putaran dicatat tanpa isi pesan atau nomor dan putaran berikutnya tetap berjalan. Pengelola atau staf dapat memicu proses yang sama lewat endpoint manual; simulasi tanggal hanya diizinkan pada profil lokal.

## 8. Class diagram domain

Diagram dipecah untuk keterbacaan. Kelas dengan nama sama pada panel berbeda adalah kelas domain yang sama, bukan tabel duplikat. Operasi pada kelas mengekspresikan tanggung jawab konseptual; implementasi Python memusatkan orkestrasi transaksi di service. Status turunan tidak harus menjadi kolom yang bisa diedit.

### C-01 Kamar, paket, masa sewa dan penghuni

```mermaid
classDiagram
    direction TB
    class Kamar {
        +UUID id
        +String nomor
        +String tipe
        +int kapasitasDidukung
        +int hargaReferensi
        +statusHunian(tanggal)
    }
    class Paket {
        +UUID id
        +int jenisHunian
        +int periodeBulan
        +bool aktif
    }
    class MasaSewa {
        +UUID id
        +date mulai
        +date akhirEfektif
        +date jangkarPeriode
        +int jenisHunianSnapshot
        +int periodeBulanSnapshot
        +int hargaPerPeriodeSnapshot
        +String asalData
        +statusKontrak(tanggal)
    }
    class Penghunian {
        +UUID id
        +date tanggalMasuk
        +date tanggalKeluar
        +String keadaan
    }
    class Penghuni {
        +UUID id
        +String nama
        +String jenisIdentitas
        +String nomorIdentitas
        +String nomorWA
    }
    class RiwayatPenanggungJawab {
        +UUID id
        +datetime berlakuMulai
        +datetime berlakuSampai
        +String alasan
        +UUID actorId
    }
    Kamar "1" -- "0..*" MasaSewa : dipakai
    Paket "1" -- "0..*" MasaSewa : dipilih
    MasaSewa "1" -- "1..*" Penghunian : riwayat orang
    Penghuni "1" -- "0..*" Penghunian : tinggal
    MasaSewa "1" -- "1..*" RiwayatPenanggungJawab : riwayat kontak
    Penghunian "1" -- "0..*" RiwayatPenanggungJawab : ditunjuk
```

Batas penting: tanggalKeluar boleh kosong selama masih tinggal; keadaan migrasi sudah keluar dapat memiliki tanggal tidak diketahui sesuai PRD. Riwayat kontak tidak menghilang ketika semua orang keluar; kontak terakhir dipertahankan untuk piutang, bukan dianggap masih tinggal. Penanggung jawab yang baru harus menunjuk Penghunian pada masa sewa yang sama dan orang yang masih tinggal. Maksimum hunian bersamaan diperiksa berdasarkan interval, bukan jumlah seluruh row sejarah.

### C-02 Tagihan, pembayaran dan alokasi

```mermaid
classDiagram
    direction TB
    class MasaSewa {
        +UUID id
        +int hargaPerPeriodeSnapshot
    }
    class Tagihan {
        +UUID id
        +date awalPeriode
        +date akhirPeriode
        +date jatuhTempo
        +int nominal
        +int dibayarSebelumSistem
        +String asalData
        +String statusPencatatan
        +String alasanBatal
        +hitungSisa()
        +statusPembayaran(tanggal)
    }
    class Pembayaran {
        +UUID id
        +date tanggalDiterima
        +datetime waktuPencatatan
        +int totalPenerimaan
        +String metode
        +String status
        +String referensi
        +String alasanBatal
        +datetime waktuBatal
        +UUID actorId
    }
    class AlokasiPembayaran {
        +UUID id
        +int nominal
    }
    class Lampiran {
        +UUID id
        +String objectKey
        +String checksum
        +String mimeType
        +int ukuranByte
        +String keadaan
        +datetime dibuatPada
    }
    MasaSewa "1" -- "0..*" Tagihan : periode
    MasaSewa "1" -- "0..*" Pembayaran : penerimaan
    Pembayaran "1" *-- "1..*" AlokasiPembayaran : rincian
    Tagihan "1" -- "0..*" AlokasiPembayaran : menerima bagian
    Pembayaran "0..1" -- "0..1" Lampiran : bukti opsional
```

Satu pembayaran induk dapat mempunyai banyak alokasi ke tagihan pada masa sewa yang sama. Satu tagihan dapat dicicil oleh banyak pembayaran. Jumlah alokasi harus sama dengan totalPenerimaan. Relasi komposisi menyatakan alokasi tidak bermakna tanpa induk, bukan izin cascade delete catatan keuangan dari aplikasi. Metode salah satu CASH/TRANSFER/QRIS, tidak ada gateway.

```text
sisaTagihan = nominal - dibayarSebelumSistem
              - SUM(alokasi.nominal dengan pembayaran induk Valid)
pemasukanKas = SUM(pembayaran.totalPenerimaan dengan status Valid
                   dan tanggalDiterima dalam rentang laporan)
```

Tagihan Batal dikecualikan dari piutang. Jangan menjumlah nominal induk berulang akibat join ke beberapa alokasi. Contoh Rp1.500.000 untuk dua periode tetap pemasukan Rp1.500.000, bukan Rp3.000.000. Membatalkan induk mengecualikan seluruh alokasinya; row alokasi tidak perlu memiliki status terpisah yang bisa bertentangan dengan induk.

### C-03 Pengeluaran dan audit

```mermaid
classDiagram
    direction TB
    class Pengeluaran {
        +UUID id
        +date tanggalPengeluaran
        +int nominal
        +String kategori
        +String keterangan
        +String status
        +int versi
        +String alasanBatal
        +UUID actorId
    }
    class RiwayatPengeluaran {
        +UUID id
        +String tindakan
        +JSON nilaiSebelum
        +JSON nilaiSesudah
        +String alasan
        +datetime waktuServer
        +UUID actorId
    }
    class Lampiran {
        +UUID id
        +String objectKey
        +String checksum
    }
    Pengeluaran "1" -- "0..*" RiwayatPengeluaran : perubahan
    Pengeluaran "0..1" -- "0..1" Lampiran : bukti terkini
    RiwayatPengeluaran "0..*" -- "0..*" Lampiran : referensi historis
```

Lampiran staged belum memiliki pemilik transaksi. Lampiran yang sudah terhubung dimiliki tepat satu pembayaran atau pengeluaran, bukan keduanya; referensi audit hanya pada lampiran milik pengeluaran yang sama. Jika bukti diganti, objek lama tetap terhubung melalui riwayat. Bentuk fisik relasi lampiran/audit dan aturan eksklusivitas ditetapkan di database.md, bukan diasumsikan otomatis dijaga kardinalitas gambar.

### C-04 Komponen aplikasi pendukung

| Konsep | Data/tanggung jawab | Batas |
| --- | --- | --- |
| KonfigurasiKos | Nama, cutover, mode Persiapan/Aktif, row singleton untuk lock | Finalisasi mengunci cutover dan saldo awal |
| Pengelola | Username normalisasi, hash password lokal untuk akun lama. *(v1.1: bukan lagi akun singleton; kolom `is_active`, `is_staff_admin`, `supabase_auth_id`, `staff_whatsapp_number`, `auth_subject` lama. Akun lama dibatasi satu oleh indeks parsial)* | Tidak ada signup publik tanpa persetujuan; staf baru berstatus menunggu sampai admin staf menyetujui |
| IdentitasStaf *(v1.1)* | Identitas, OTP dan password staf di Supabase Auth | Bukan tabel bisnis; hanya diakses FastAPI. Pemetaan username ke nomor HP privat |
| PengingatWA *(v1.1)* | Satu catatan per pasangan tagihan dan tahap H3/DUE: status, nomor tersamar, nominal, tanggal, kode kesalahan | Tidak mengubah saldo; tidak menyimpan nomor lengkap |
| ReminderService *(v1.1)* | Kandidat sah, daftar uji, SENDING sebelum kirim, rekonsiliasi status | Tidak mengirim ulang UNKNOWN secara buta |
| Sesi | Hash token opaque, terakhir aktif, status pencabutan | Cookie HttpOnly; 120 menit tanpa aktivitas |
| IdempotencyRecord | Scope/key unik, hash payload dan hasil tersimpan | Dalam transaksi bisnis yang sama; tidak menyimpan password/cookie |
| LoginAttempt | Counter jendela waktu per username dan IP | Tersimpan server, update atomik |
| ClockBisnis | Tanggal WITA dan waktu server | Dapat dikendalikan saat tes, bukan tanggal dari klien |
| BillingService | Kalender, materialisasi dan status | Tidak mengirim WA otomatis |
| PaymentService | Validasi uang, induk/alokasi dan pembatalan | Kas sekali, semua alokasi atomik |
| LeaseService | Benturan, Penghunian, kontak dan kelanjutan | Keberadaan fisik terpisah dari akhir kontrak |
| InitializationService | Data awal, rekap dan finalisasi | Saldo lama bukan kas baru |
| ExpenseService | Koreksi, versi dan audit | Tidak hapus permanen |
| ReportService | Total/rincian dari satu snapshot baca | Tanggal penerimaan bukan waktu input |
| MessageService | Konteks terbaru, nomor dan template | Tidak menyimpan status terkirim |

Tabel ini melengkapi class domain tanpa memaksakan setiap service menjadi tabel. Tidak ada kelas akun penghuni, payment gateway atau invoice per orang. *(v1.1: pengingat WA otomatis hanya ada sebagai ReminderService/PengingatWA terbatas pada daftar uji; pesan konfirmasi pembayaran tetap lewat MessageService manual.)*

## 9. Status dan transisi

### ST-01 Status tagihan merupakan hasil hitung

```mermaid
flowchart TD
    A["Hitung status pada tanggal bisnis WITA"] --> B{"Pencatatan Batal?"}
    B -->|"Ya"| C["Dibatalkan; bukan piutang"]
    B -->|"Tidak"| D{"Sisa sama dengan nol?"}
    D -->|"Ya"| E["Lunas"]
    D -->|"Tidak"| F{"Hari ini setelah jatuh tempo?"}
    F -->|"Ya"| G["Menunggak"]
    F -->|"Tidak"| H{"Total dibayar lebih dari nol?"}
    H -->|"Ya"| I["Dibayar sebagian"]
    H -->|"Tidak"| J["Belum dibayar"]
```

Pembayaran tepat tanggal tempo bukan alasan menggeser tempo sisa cicilan. Jika Rp400.000 dari Rp900.000 diterima tanggal 10 dan dimasukkan tanggal 12, sisa Rp500.000 tetap Menunggak pada tanggal 12. Jika pelunasan penuh diterima tanggal 10 dan dimasukkan tanggal 12, setelah simpan status Lunas dan kas masuk tanggal 10. Status terhitung saat ini tidak menghapus waktu catat input terlambat.

### ST-02 Pencatatan pembayaran

```mermaid
stateDiagram-v2
    [*] --> Valid: Seluruh validasi dan commit berhasil
    Valid --> Batal: Pembatalan beralasan secara atomik
    Batal --> [*]: Riwayat tetap disimpan
```

Tidak ada status gateway Pending/Berhasil/Gagal. Valid berarti pengelola telah memastikan uang diterima, bukan file bukti otomatis membuktikan transfer. Batal tidak berarti refund, dan tidak ada transisi mengaktifkan kembali catatan Batal; koreksi memakai penerimaan baru.

### ST-03 Mode aplikasi

```mermaid
stateDiagram-v2
    [*] --> Persiapan: Akun awal dan konfigurasi tersedia
    Persiapan --> Persiapan: Isi dan koreksi data awal
    Persiapan --> Aktif: Rekap sah dan finalisasi atomik
    Aktif --> Aktif: Operasional sesuai cutover
```

Tidak ada transisi UI kembali ke Persiapan. Pemulihan/koreksi sesudah finalisasi adalah maintenance terverifikasi dengan backup, bukan reset operasional. Kontrak Berakhir tidak otomatis membuat kamar Kosong; gunakan aturan fisik hunian dan konfirmasi keluar.

### ST-04 Pengingat WA otomatis (v1.1)

```mermaid
stateDiagram-v2
    [*] --> SENDING: Kandidat sah disimpan sebelum menyentuh penyedia
    SENDING --> ACCEPTED: Diterima antrean penyedia
    SENDING --> SENT: Penyedia melaporkan terkirim
    SENDING --> FAILED: Penyedia menolak
    SENDING --> UNKNOWN: Hasil tidak pasti atau lebih dari 2 menit
    UNKNOWN --> SENT: Kuitansi penyedia kemudian terkonfirmasi
    ACCEPTED --> [*]
    SENT --> [*]
    FAILED --> [*]
    UNKNOWN --> [*]
```

Satu catatan per pasangan tagihan dan tahap, sehingga tahap yang sama tidak diproses ulang walau statusnya UNKNOWN atau FAILED. ACCEPTED berarti hanya diterima antrean, bukan sampai ke penerima. Transisi UNKNOWN ke SENT hanya terjadi bila adapter penyedia menyediakan kuitansi. Tabel kendala status ada di migrasi `0009_fonnte_queue`; transisi lain tidak diizinkan oleh kode.

## 10. Matriks diagram ke kebutuhan

| Diagram | Kebutuhan utama | Implementasi calon |
| --- | --- | --- |
| Use case utama dan tabel UC | KF-01–12, UC-01–11 | Router per modul serta alur UI |
| A-01, ST-03 | KF-08/11/12 | auth, initialization |
| A-02, S-01, C-01 | KF-01/02/03/04 | rooms, residents, leases, billing |
| A-03, C-01 | KF-03/10 | leases, riwayat kontak, messaging |
| A-04 | KF-04/09 | billing.synchronize, dashboard |
| A-05, S-02, C-02, ST-01/02 | KF-05/07 | payments, billing, reports |
| A-06, C-03 | KF-06/07 | expenses, reports |
| S-03 | KF-05/06 | attachments, adapter Storage |
| S-04 | KF-10 | messaging, pratinjau Flutter, tautan WA |
| C-04 | KF-08/11/12, KNF-02/03 | core, db, auth, audit dan transaksi |
| A-07, S-05 (v1.1) | KF-08/13; AC-51–54, AC-58 | auth (router, service, identity), halaman login dan Akses staf |
| S-06, ST-04 (v1.1) | KF-14; AC-55–57 | reminders (service, worker, adapter Fonnte), tabel `whatsapp_reminders` |

UC utama tidak bertambah hanya karena diagram lebih rinci. Jumlah gambar tidak sama dengan jumlah fitur, tabel atau endpoint. Simpan ID UC/KF/AC pada test plan dan dokumentasi perubahan agar reviewer dapat menelusuri rancangan ke kode.

## 11. Checklist sebelum implementasi dinyatakan sesuai

- [ ] database.md menetapkan kolom, FK, indeks unik, nullability, schema privat dan relasi lampiran historis.
- [ ] Seluruh mutasi bisnis mengambil lock konfigurasi kos dan mempertahankan hasil idempotency atomik.
- [ ] Kalender dihitung dari jangkar asli; tagihan unik termasuk row Batal dan migrasi periode berjalan.
- [ ] Satu kamar dua nama memiliki satu kontrak dan tagihan per periode; Penghunian menyimpan sejarah per orang.
- [ ] Saldo lama, tanggal penerimaan dan waktu input tidak tercampur dengan kas baru.
- [ ] Proposal/class/activity/sequence lama diganti atau diberi penanda revisi, bukan dianggap sudah selaras.
- [ ] Design layar dan kontrak OpenAPI mendukung pratinjau, error, retry, data awal serta HP.
- [ ] Black box memakai 50 AC; white box memakai fungsi kode aktual dan uji PostgreSQL nyata untuk konkurensi.
- [ ] Nominal tarif mitra, perangkat/browser dan format pengujian dosen diverifikasi sebelum operasional/pengujian formal.
- [ ] *(v1.1)* architecture.md (ADR-05 serta bagian yang menyatakan Supabase Auth tidak dipakai), traceability.md, test-plan.md dan database.md diselaraskan dengan akun staf, Supabase Auth dan pengingat Fonnte.
- [ ] *(v1.1)* Alur daftar, OTP, persetujuan, login, Tagihan, ganti password dan logout dicoba dengan penyedia SMS/OTP sungguhan; bagian yang memakai simulasi respons dinyatakan terpisah dari yang dicoba di HP nyata.
- [ ] *(v1.1)* Pengingat Fonnte dicoba hanya dengan nomor dan tagihan uji yang disetujui; bukti pesan masuk berasal dari HP penerima.

## 12. Riwayat perubahan

| Versi | Perubahan |
| --- | --- |
| 1.0 | Sumber use case PlantUML, enam activity flow, empat sequence, tiga panel class domain, komponen pendukung dan tiga diagram status/alur berdasarkan PRD/arsitektur 1.0. Mencakup dua penghuni, pengganti, alokasi pembayaran, data awal, audit pengeluaran dan WA manual |
| 1.1 | Penyelarasan dengan kode dan PRD 1.1: aktor Staf dan Admin staf, sistem eksternal Supabase Auth dan Fonnte, UC-12 sampai UC-14, A-07, S-05, S-06, ST-04, baris baru C-04 dan penanda v1.1 pada aturan 4 serta A-04. architecture.md, traceability.md, test-plan.md dan database.md belum diselaraskan. Diagram baru belum dirender dan belum diuji. |
