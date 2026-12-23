# Final Project APL — Attribute-Driven Design 3.0

**Assignment & Assessment KALAM UMI** — Kelompok 08 (A. Ishaq Muhammad, 13020240196; Ilham Saputra, 13020240359)


# BAB I — Pendahuluan


## 1.1 Latar belakang dan masalah utama

Assignment & Assessment adalah layanan pada KALAM UMI untuk pemberian tugas, pengumpulan file, penilaian, dan umpan balik. Penggunanya terutama mahasiswa dan dosen. Proses yang dikaji: dosen membuat tugas, mahasiswa membaca ketentuan, memilih dan mengunggah file, sistem menyimpan file beserta metadata, lalu dosen mengunduh dan menilai.

**Masalah utama** adalah **keterbatasan format dan ukuran file tugas**. File yang melebihi batas atau berformat tidak sesuai harus dikompresi atau dikonversi lebih dulu. Dampaknya: waktu pengumpulan bertambah, percobaan unggah dapat gagal, dan risiko terlambat meningkat. Laporan ini melanjutkan tugas kelompok (analisis konteks A1, karakteristik B1, atribut kualitas B2) dan UTS (U1–U7).

**Tabel 1. Bukti studi kasus**

| Unsur bukti | Keterangan |
|---|---|
| Sumber | Screenshot halaman pengumpulan tugas KALAM UMI yang dirujuk pada laporan UTS |
| Waktu | Diperoleh paling lambat saat penyusunan UTS (11 November 2026) |
| Metode | Pengamatan halaman (bukti awal) |
| Temuan (fakta) | Ukuran file maksimum 2 MB; jumlah file maksimum 20 |
| Belum diketahui | Daftar format yang diizinkan, frekuensi unggah gagal, dan keluhan pengguna belum diukur |

Menurut dokumentasi Moodle, ukuran maksimum pada aktivitas tugas berlaku per file, tidak dapat melebihi batas mata kuliah, dan dosen dapat membatasi tipe file [1]. Alamat dan tampilan KALAM UMI mengindikasikan platform berbasis Moodle; ini **asumsi (ASM-01)** yang harus dikonfirmasi ke pengelola, termasuk apakah batas 2 MB ditetapkan di tingkat tugas, mata kuliah, atau situs.


## 1.2 Tujuan desain dan jenis proyek (Design Purpose)

| Aspek | Isian |
|---|---|
| Tujuan desain | Merancang alur pengumpulan file yang menampilkan ketentuan di awal, memvalidasi konsisten, dan hanya menyatakan berhasil bila file serta metadata benar-benar tersimpan. |
| Jenis proyek | Brownfield, perancangan ulang sebagian: layanan sudah berjalan; yang dirancang ulang hanya alur pengumpulan file. |
| Kedalaman desain | Arsitektur sampai komponen, antarmuka, kelas inti, dan deployment; dilengkapi prototipe logika (bukan implementasi pada KALAM UMI). |
| Kriteria keberhasilan | Target QA-01 sampai QA-05 (BAB II) dapat diuji; setiap driver prioritas tinggi terlacak ke keputusan dan bukti. |


## 1.3 Ruang lingkup dan stakeholder

**Termasuk:** penampilan ketentuan, pemilihan dan unggah file, validasi jumlah, ukuran, ekstensi dan tipe konten, penyimpanan file dan metadata, konfirmasi atau pesan gagal, notifikasi, serta akses unduh dosen. **Tidak termasuk:** perhitungan nilai, kuis, deteksi plagiarisme, sistem akademik, dan perubahan autentikasi KALAM.

**Tabel 2. Stakeholder**

| Stakeholder | Peran | Power | Interest | Concern utama |
|---|---|---|---|---|
| Mahasiswa | Mengumpulkan tugas | Rendah | Tinggi | Ketentuan jelas, unggah berhasil |
| Dosen | Mengatur dan menilai tugas | Tinggi | Tinggi | File lengkap dan dapat dibuka |
| Admin akademik | Mengelola ketentuan | Tinggi | Tinggi | Aturan konsisten |
| Tim IT/pengelola | Mengoperasikan sistem | Tinggi | Tinggi | Keamanan, kapasitas, pemeliharaan |
| Pimpinan fakultas/universitas | Pengambil kebijakan | Tinggi | Rendah | Layanan akademik andal |
| Vendor/komunitas platform | Sumber pembaruan | Rendah | Rendah | Kompatibilitas modul |

![Peta power/interest stakeholder](../diagram/stakeholder.png)

*Gambar 1. Peta power/interest stakeholder • Penempatan adalah penilaian tim.*

Penempatan didasarkan pada kewenangan mengubah aturan atau infrastruktur (power) dan seberapa langsung pihak tersebut terdampak (interest). Mahasiswa paling terdampak tetapi tidak dapat mengubah konfigurasi, sehingga perlu diberi informasi dan dilibatkan dalam uji kegunaan.


# BAB II — Driver arsitektur

Langkah 1 ADD meninjau masukan desain: tujuan, fungsi utama, skenario kualitas, kendala, dan concern [2].


## 2.1 Kebutuhan fungsional utama (Primary Functionality)

**Tabel 3. Use case utama**

| ID | Use case | Deskripsi | Alasan arsitektural |
|---|---|---|---|
| UC-01 | Lihat ketentuan file | Format, ukuran, dan jumlah file tampil sebelum unggah | UI dan validator harus berbagi satu sumber aturan |
| UC-02 | Kumpulkan file tugas | Unggah, simpan, konfirmasi | Melibatkan penyimpanan file dan basis data; rawan kegagalan parsial |
| UC-03 | Validasi file | Periksa jumlah, ukuran, ekstensi, tipe konten | Titik keamanan dan konsistensi; aturan sering berubah |
| UC-05 | Unduh dan periksa file | Dosen membuka file terkumpul | Memerlukan kontrol akses berbasis peran |

UC-04 (atur ketentuan) dan UC-06 (notifikasi) bersifat pendukung dan ditampilkan pada use case diagram.


## 2.2 Skenario atribut kualitas dan utility tree

Atribut mengacu pada ISO/IEC 25010:2023; istilah “usability” pada tugas sebelumnya kini disebut **interaction capability** [3]. Seluruh ukuran respons adalah **target usulan**, bukan hasil pengukuran KALAM UMI. QA-01 sampai QA-03 berasal dari UTS; QA-04 dari B2/ASR-02; QA-05 dari karakteristik maintainability pada B1. Format skenario enam bagian mengikuti [4].

**ID skenario: QA-01  |  Atribut: Interaction capability (usability)  |  Sumber target: UTS U2**

| Aspek | Isian |
|---|---|
| Sumber | Mahasiswa |
| Stimulus | Membuka halaman pengumpulan sebelum memilih file |
| Artefak | Area ketentuan dan kontrol unggah |
| Lingkungan | Operasi normal, sudah login, tugas aktif |
| Respons | Menampilkan format, batas ukuran, batas jumlah, dan petunjuk |
| Ukuran respons | Tampil pada 100% halaman uji; pengguna menemukannya ≤ 10 detik |

Metode pengukuran: observasi tugas pada minimal 5 mahasiswa dan pemeriksaan seluruh halaman uji.

**ID skenario: QA-02  |  Atribut: Performance efficiency  |  Sumber target: UTS U2**

| Aspek | Isian |
|---|---|
| Sumber | Mahasiswa |
| Stimulus | Meminta pemeriksaan metadata file |
| Artefak | UploadController dan ValidationService |
| Lingkungan | Beban uji normal yang dicatat |
| Respons | Mengembalikan valid/tidak valid beserta alasan |
| Ukuran respons | P95 ≤ 2 detik pada minimal 100 permintaan |

Metode pengukuran: catat waktu permintaan sampai respons melalui HTTP; transfer isi file tidak termasuk.

**ID skenario: QA-03  |  Atribut: Reliability  |  Sumber target: UTS U2**

| Aspek | Isian |
|---|---|
| Sumber | Mahasiswa dan server |
| Stimulus | File valid/tidak valid dikirim; permintaan diulang; penyimpanan gagal |
| Artefak | SubmissionService, FileStorage, SubmissionRepository |
| Lingkungan | Operasi normal dan simulasi gangguan |
| Respons | Menolak file tidak sesuai; sukses hanya setelah file dan metadata tersimpan |
| Ukuran respons | 100% file melanggar ditolak; 100% status sukses terverifikasi; 0 catatan ganda pada 100 retry |

Metode pengukuran: injeksi kegagalan, lalu cocokkan status, metadata, dan isi penyimpanan.

**ID skenario: QA-04  |  Atribut: Security  |  Sumber target: B2, ASR-02; OWASP**

| Aspek | Isian |
|---|---|
| Sumber | Pengguna terautentikasi yang tidak berhak |
| Stimulus | Mencoba membuka file milik mahasiswa lain |
| Artefak | AccessPolicy dan penyimpanan file |
| Lingkungan | Operasi normal |
| Respons | Menolak akses dan mencatat kejadian |
| Ukuran respons | 0 akses tidak sah pada 100 percobaan uji |

Metode pengukuran: uji otorisasi per peran; file disimpan di luar webroot [5].

**ID skenario: QA-05  |  Atribut: Maintainability (modifiability)  |  Sumber target: Asumsi tim (B1, SP-1)**

| Aspek | Isian |
|---|---|
| Sumber | Admin akademik |
| Stimulus | Mengubah batas ukuran atau daftar format |
| Artefak | Konfigurasi SubmissionPolicy |
| Lingkungan | Saat sistem berjalan |
| Respons | Aturan baru dipakai UI dan validator |
| Ukuran respons | Tanpa perubahan kode; berlaku ≤ 5 menit |

Metode pengukuran: ubah konfigurasi lalu jalankan uji terima.


### Utility tree

![Utility tree](../diagram/utility.png)

*Gambar 2. Utility tree • QA-01–QA-05. Notasi (kepentingan bisnis, kesulitan teknis): H tinggi, M sedang, L rendah.*

**Tabel 4. Prioritas skenario**

| Atribut | Penyempurnaan | ID QA | Penting/sulit | Alasan |
|---|---|---|---|---|
| Reliability | Integritas status | QA-03 | (H,H) | Status keliru berdampak pada nilai; file dan DB tidak satu transaksi |
| Security | Kerahasiaan file | QA-04 | (H,H) | File tugas bersifat pribadi; unggahan adalah permukaan serangan |
| Performance efficiency | Waktu validasi | QA-02 | (H,M) | Berpengaruh saat mendekati tenggat |
| Interaction capability | Kemudahan menemukan aturan | QA-01 | (H,L) | Menjawab masalah utama, mudah diterapkan |
| Maintainability | Aturan dapat diubah | QA-05 | (M,M) | Batas 2 MB mungkin perlu disesuaikan |

**ASR utama** adalah skenario (H,H): QA-03 dan QA-04. QA-01 dan QA-02 tetap diprioritaskan karena langsung menyentuh masalah utama. Kebutuhan UTS dipertahankan: ASR-01 (ketentuan ditampilkan) → UC-01/QA-01; ASR-02 (validasi server) → UC-03/QA-02/QA-04; ASR-03 (konfirmasi setelah tersimpan) → UC-02/QA-03.


## 2.3 Kendala (Constraints)

**Tabel 5. Kendala**

| ID | Kendala | Sumber | Dampak desain |
|---|---|---|---|
| CON-01 | Terintegrasi dengan KALAM UMI dan akunnya | Ruang lingkup | Tidak membuat autentikasi baru |
| CON-02 | Akses melalui browser web | Sistem berjalan | UI web responsif |
| CON-03 | Batas saat ini 2 MB dan 20 file | Screenshot (fakta) | Menjadi nilai awal konfigurasi, bukan konstanta kode |
| CON-04 | Daftar format resmi belum diverifikasi | Catatan UTS | Daftar format wajib dapat dikonfigurasi |
| CON-05 | Data akademik harus dilindungi (UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi) | Regulasi | Kontrol akses, enkripsi transit, audit |

Pilihan bahasa pemrograman, basis data, dan vendor cloud adalah preferensi, bukan kendala.


## 2.4 Concern arsitektural

**Tabel 6. Concern**

| ID | Concern | Jenis | Catatan |
|---|---|---|---|
| CRN-01 | Penanganan kesalahan dan pesan | Umum | Kode alasan baku dari validator ke UI |
| CRN-02 | Logging dan audit | Umum | Catat penolakan dan akses; tanpa isi file |
| CRN-03 | Modularitas aturan validasi | Internal | Aturan baru tidak mengubah aturan lain |
| CRN-04 | File sementara atau yatim | Internal | Kompensasi dan rekonsiliasi berkala |
| CRN-05 | Kapasitas penyimpanan | Operasi | Terburuk 40 MB per mahasiswa per tugas (20 × 2 MB) |


## 2.5 Daftar driver terpilih

**Tabel 7. Daftar driver**

| ID | Jenis | Ringkasan | Prioritas | Status akhir |
|---|---|---|---|---|
| QA-03 | QA | Status sesuai penyimpanan | Tinggi | Terpenuhi pada prototipe |
| QA-04 | QA | Akses dan unggah aman | Tinggi | Sebagian |
| QA-01 | QA | Ketentuan mudah ditemukan | Tinggi | Didesain, belum diuji |
| QA-02 | QA | Validasi cepat | Tinggi | Sebagian |
| UC-02/03 | Fungsi | Unggah dan validasi | Tinggi | Selesai didesain |
| CON-01 | Kendala | Integrasi KALAM | Tinggi | Perlu konfirmasi ASM-01 |
| QA-05 | QA | Aturan dapat diubah | Sedang | Terpenuhi pada prototipe |
| CRN-04 | Concern | Tanpa file yatim | Sedang | Sebagian |


# BAB III — Peta dan catatan iterasi


## 3.1 Peta iterasi

**Tabel 8. Peta iterasi**

| Iterasi | Tujuan | Driver | Elemen | Keluaran |
|---|---|---|---|---|
| 1 | Struktur keseluruhan | CON-01, QA-03, QA-05 | Layanan pengumpulan | Modul berlapis |
| 2 | Aturan dan validasi | QA-01, QA-02, QA-05 | Lapisan aplikasi/domain | Rantai validasi, API ketentuan |
| 3 | Penyimpanan andal | QA-03, CRN-04 | SubmissionService, data | Kompensasi, idempotency, outbox |
| 4 | Keamanan dan deployment | QA-04, CON-05 | Akses dan alokasi | AccessPolicy, node deployment |


## 3.2 Catatan iterasi 1

Tanggal dokumentasi: 23 Desember 2026  |  Rujukan sebelumnya: BAB II (seluruh driver)


### Langkah 2. Tujuan iterasi dan driver terpilih

**Tujuan:** menetapkan struktur keseluruhan alur pengumpulan. **Alasan pemilihan driver:** CON-01 membatasi ruang solusi; QA-03 dan QA-05 menentukan pembagian tanggung jawab.


### Langkah 3. Elemen yang disempurnakan

| Elemen | Kondisi awal / alasan dipilih |
|---|---|
| Seluruh layanan pengumpulan | Struktur internal KALAM UMI belum diketahui; dipilih sebagai elemen awal ADD |


### Langkah 4. Konsep desain dan alternatif

**Tabel 9. Alternatif iterasi 1**

| Driver | Alternatif | Kelebihan | Kekurangan | Pilihan |
|---|---|---|---|---|
| CON-01 | A. Konfigurasi aktivitas tugas yang ada saja | Murah dan cepat; batas dan tipe file dapat diatur [1] | Tidak menjamin idempotency atau pesan khusus | Langkah awal |
| CON-01 | B. Modul berlapis dalam aplikasi (modular monolith) | Satu deployment, memakai sesi yang ada | Berbagi sumber daya | Dipilih |
| QA-03 | B. Modular monolith | Transaksi metadata lokal | Skala per modul terbatas | Dipilih |
| QA-03 | C. Microservice unggah terpisah | Skala mandiri | Konsistensi terdistribusi, operasi rumit | Ditolak |
| QA-05 | B. Lapisan dan port [6] | Aturan terlokalisasi | Lebih banyak abstraksi | Dipilih |
| QA-05 | D. Aturan tertanam di halaman/controller | Sederhana | Duplikasi, sulit diubah | Ditolak |

Alternatif A layak dilakukan segera (menaikkan batas sesuai kebijakan dan menetapkan tipe file) tanpa menunggu pengembangan. Alternatif B dipilih sebagai arsitektur target; bila ASM-01 benar, B diwujudkan sebagai plugin atau modul, bukan mengubah inti platform. C tidak sebanding dengan skala kebutuhan yang diketahui.


### Langkah 5. Instansiasi elemen, tanggung jawab, dan antarmuka

| Elemen | Tanggung jawab | Antarmuka / kontrak |
|---|---|---|
| Presentation | Menampilkan ketentuan dan hasil | HTTP/JSON |
| Application | Mengatur use case | submit(), check() |
| Domain | Aturan dan entitas | SubmissionPolicy, port |
| Infrastructure | DB, file, notifikasi | SubmissionRepository, FileStorage |


### Langkah 6. Sketsa view dan keputusan desain

![Sketsa iterasi 1](../diagram/iter1.png)

*Gambar 3. Sketsa iterasi 1 • CON-01, QA-03, QA-05 • Modul berlapis; garis putus = dependensi kode.*

| Keputusan / lokasi | Driver | Rasional / asumsi | ID ADR |
|---|---|---|---|
| Modular monolith berlapis di server aplikasi | QA-03, QA-05 | Kompleksitas sebanding kebutuhan; asumsi ASM-01 | ADR-004 |


### Langkah 7. Analisis dan tinjauan

| Driver | Status | Bukti / alasan | Risiko / tindak lanjut |
|---|---|---|---|
| CON-01 | Sebagian | Rancangan modul | Konfirmasi platform dan titik integrasi |
| QA-05 | Sebagian | Aturan dipisah ke domain | Rinci pada iterasi 2 |
| QA-03 | Belum | Baru struktur | Iterasi 3 |

Iterasi 2 menyempurnakan lapisan aplikasi dan domain.


## 3.2 Catatan iterasi 2

Tanggal dokumentasi: 23 Desember 2026  |  Rujukan sebelumnya: Iterasi 1 (lapisan aplikasi dan domain)


### Langkah 2. Tujuan iterasi dan driver terpilih

**Tujuan:** merancang penyajian aturan dan validasi file. **Alasan pemilihan driver:** QA-01 dan QA-02 langsung menjawab masalah utama; QA-05 karena daftar format belum pasti (CON-04).


### Langkah 3. Elemen yang disempurnakan

| Elemen | Kondisi awal / alasan dipilih |
|---|---|
| ValidationService dan SubmissionPolicy | Belum berisi aturan; menjadi satu-satunya sumber ketentuan |


### Langkah 4. Konsep desain dan alternatif

**Tabel 10. Alternatif iterasi 2**

| Driver | Alternatif | Kelebihan | Kekurangan | Pilihan |
|---|---|---|---|---|
| QA-01 | A. Teks statis pada deskripsi tugas | Tanpa pengembangan | Dapat berbeda dari aturan nyata | Ditolak |
| QA-01 | B. API ketentuan dari SubmissionPolicy | UI selalu sinkron | Satu permintaan tambahan | Dipilih |
| QA-02 | C. Validasi server saja | Sederhana | Umpan balik menunggu unggah | Ditolak |
| QA-02 | D. Klien + server | Umpan balik cepat, keputusan tetap di server | Pemeriksaan berulang | Dipilih |
| QA-05 | E. if/else dalam satu fungsi | Ringkas | Perubahan berisiko | Ditolak |
| QA-05 | F. Chain of Responsibility + konfigurasi [7] | Aturan dapat ditambah | Urutan rantai harus dijaga | Dipilih |

Penilaian berbobot dari UTS dipertahankan (skor analitis tim, bukan eksperimen): reliability 0,40; performance 0,30; usability 0,20; kesederhanaan 0,10. Validasi server saja = 0,40×5 + 0,30×3 + 0,20×3 + 0,10×4 = **4,00**; klien + server = 0,40×5 + 0,30×4 + 0,20×5 + 0,10×3 = **4,40**.


### Langkah 5. Instansiasi elemen, tanggung jawab, dan antarmuka

| Elemen | Tanggung jawab | Antarmuka / kontrak |
|---|---|---|
| UploadController | Menerima permintaan | GET /tasks/{id}/policy; POST /tasks/{id}/files/check |
| ValidationService | Menjalankan rantai aturan | check(files, policy): hasil/kode alasan |
| ValidationRule | Satu aturan: jumlah, ukuran, ekstensi, konten | test(files, policy) |
| SubmissionPolicy | allowedTypes, maxBytes, maxFiles | dibaca dari konfigurasi tugas |


### Langkah 6. Sketsa view dan keputusan desain

![Sketsa iterasi 2](../diagram/iter2.png)

*Gambar 4. Sketsa iterasi 2 • QA-01, QA-02, QA-05 • Satu sumber aturan untuk UI dan validator.*

| Keputusan / lokasi | Driver | Rasional / asumsi | ID ADR |
|---|---|---|---|
| Server sebagai otoritas validasi | QA-02, QA-04 | Validasi browser dapat dilewati | ADR-001 |
| Ketentuan tampil dari konfigurasi tugas | QA-01, QA-05 | Mencegah informasi tidak sinkron | ADR-002 |


### Langkah 7. Analisis dan tinjauan

| Driver | Status | Bukti / alasan | Risiko / tindak lanjut |
|---|---|---|---|
| QA-01 | Sebagian | API dan UI dirancang | Uji pengguna |
| QA-02 | Sebagian | UJI-08: fungsi aturan jauh di bawah target | Ukur HTTP ujung ke ujung |
| QA-05 | Selesai | UJI-07: batas diubah lewat konfigurasi | Uji propagasi ≤ 5 menit |

Iterasi 3 menangani penyimpanan setelah file dinyatakan valid.


## 3.2 Catatan iterasi 3

Tanggal dokumentasi: 23 Desember 2026  |  Rujukan sebelumnya: Iterasi 2 (hasil validasi)


### Langkah 2. Tujuan iterasi dan driver terpilih

**Tujuan:** menjamin status pengumpulan sesuai kondisi penyimpanan. **Alasan pemilihan driver:** QA-03 bernilai (H,H); file dan basis data tidak dapat digabung dalam satu transaksi biasa.


### Langkah 3. Elemen yang disempurnakan

| Elemen | Kondisi awal / alasan dipilih |
|---|---|
| SubmissionService, FileStorage, SubmissionRepository | Alur simpan belum dirancang; lokasi terjadinya kegagalan parsial |


### Langkah 4. Konsep desain dan alternatif

**Tabel 11. Alternatif iterasi 3**

| Driver | Alternatif | Kelebihan | Kekurangan | Pilihan |
|---|---|---|---|---|
| QA-03 | A. Simpan BLOB di basis data | Satu transaksi | DB membesar; cadangan berat | Ditolak |
| QA-03 | B. File terpisah + kompensasi + kunci idempotency | DB ringan, retry aman | Kompensasi dapat gagal saat proses mati | Dipilih |
| CRN-04 | C. Hapus manual | Tanpa kode | File yatim menumpuk | Ditolak |
| CRN-04 | D. Kompensasi + rekonsiliasi berkala | Pemulihan otomatis | Perlu pekerjaan terjadwal | Dipilih |
| QA-03 (notifikasi) | E. Panggilan notifikasi sinkron | Mudah dilacak | Gangguan notifikasi menghambat unggah | Ditolak |
| QA-03 (notifikasi) | F. Outbox + Observer | Unggah tidak bergantung notifikasi | Konsistensi akhir; event bisa ganda | Dipilih |

File ditulis ke nama sementara lalu diganti nama; metadata dan baris outbox disimpan dalam satu transaksi. Kunci unik (mahasiswa, tugas, Idempotency-Key) mencegah catatan ganda. Handler harus idempoten karena event dapat terkirim lebih dari sekali.


### Langkah 5. Instansiasi elemen, tanggung jawab, dan antarmuka

| Elemen | Tanggung jawab | Antarmuka / kontrak |
|---|---|---|
| SubmissionService | Orkestrasi dan kompensasi | submit(owner, task, key, files) |
| FileStorage | Simpan/hapus file | save(data): key; delete(key) |
| SubmissionRepository [8] | Metadata dan outbox atomik | find(), save(), ownerOf() |
| OutboxPublisher | Menerbitkan SubmissionStored | subscribe(), publishPending() |


### Langkah 6. Sketsa view dan keputusan desain

![Sketsa iterasi 3](../diagram/iter3.png)

*Gambar 5. Sketsa iterasi 3 • QA-03, CRN-04 • Penyimpanan lalu transaksi; notifikasi asinkron.*

| Keputusan / lokasi | Driver | Rasional / asumsi | ID ADR |
|---|---|---|---|
| Sukses hanya setelah file dan metadata tersimpan | QA-03 | Status dapat dipercaya | ADR-003 |
| Event-driven melalui outbox | QA-03 | Kegagalan notifikasi tidak membatalkan unggah | ADR-004 |


### Langkah 7. Analisis dan tinjauan

| Driver | Status | Bukti / alasan | Risiko / tindak lanjut |
|---|---|---|---|
| QA-03 | Selesai (prototipe) | UJI-01 s.d. UJI-05 lulus | Uji retry serentak dan proses mati |
| CRN-04 | Sebagian | Kompensasi teruji (UJI-04) | Rekonsiliasi belum diimplementasikan |

Iterasi 4 mengamankan akses serta menempatkan komponen pada node.


## 3.2 Catatan iterasi 4

Tanggal dokumentasi: 23 Desember 2026  |  Rujukan sebelumnya: Iterasi 3 (komponen penyimpanan)


### Langkah 2. Tujuan iterasi dan driver terpilih

**Tujuan:** mengamankan unggah dan akses serta menentukan alokasi. **Alasan pemilihan driver:** QA-04 bernilai (H,H) dan CON-05 mewajibkan perlindungan data.


### Langkah 3. Elemen yang disempurnakan

| Elemen | Kondisi awal / alasan dipilih |
|---|---|
| Akses file dan alokasi deployment | Lokasi penyimpanan dan jalur akses belum ditentukan |


### Langkah 4. Konsep desain dan alternatif

**Tabel 12. Alternatif iterasi 4**

| Driver | Alternatif | Kelebihan | Kekurangan | Pilihan |
|---|---|---|---|---|
| QA-04 | A. Tautan file publik di webroot | Sederhana dan cepat | Kebocoran dan eksekusi file | Ditolak |
| QA-04 | B. Di luar webroot, unduh lewat AccessPolicy | Akses terkendali dan teraudit | Beban unduh lewat aplikasi | Dipilih |
| CON-05 | C. IaaS privat/pusat data kampus | Kendali data penuh | Operasi ditanggung tim IT | Dipilih (awal) |
| CON-05 | D. PaaS dan object storage publik | Elastis, sedikit operasi | Biaya berjalan; kajian lokasi data | Cadangan |

Pengendalian mengikuti OWASP: daftar ekstensi yang diizinkan, pemeriksaan tipe konten tanpa memercayai header, nama file dibuat sistem, batas ukuran, pengguna terotorisasi, dan penyimpanan di luar webroot [5]. Pemindaian malware direkomendasikan, tetapi belum dirancang rinci.


### Langkah 5. Instansiasi elemen, tanggung jawab, dan antarmuka

| Elemen | Tanggung jawab | Antarmuka / kontrak |
|---|---|---|
| AccessPolicy | Izinkan pemilik atau dosen pengampu | can_read(user, role, submission) |
| Reverse proxy | TLS dan batas ukuran permintaan | HTTPS 443 |
| Penyimpanan file | Privat, dicadangkan | Hanya dari server aplikasi |


### Langkah 6. Sketsa view dan keputusan desain

![Sketsa iterasi 4](../diagram/iter4.png)

*Gambar 6. Sketsa iterasi 4 • QA-04, CON-05 • Akses file hanya melalui aplikasi.*

| Keputusan / lokasi | Driver | Rasional / asumsi | ID ADR |
|---|---|---|---|
| File privat dan unduh terotorisasi | QA-04 | Sesuai OWASP | ADR-004 |
| Penerapan IaaS privat | CON-05 | Asumsi kampus memiliki server; perlu konfirmasi | ADR-004 |


### Langkah 7. Analisis dan tinjauan

| Driver | Status | Bukti / alasan | Risiko / tindak lanjut |
|---|---|---|---|
| QA-04 | Sebagian | UJI-06: 100/100 akses ditolak (logika saja) | Uji HTTP, CSRF, malware |
| CON-05 | Sebagian | Rancangan deployment | Kajian kebijakan data |

Hasil empat iterasi dikonsolidasikan pada BAB IV.


# BAB IV — Desain arsitektur dan views


## 4.1 Ikhtisar struktur dan views

Arsitektur target adalah modul pengumpulan berlapis di dalam aplikasi KALAM UMI (modular monolith), dengan validasi otoritatif di server, penyimpanan file privat, metadata dan outbox dalam satu transaksi, serta notifikasi asinkron. **View modul** ditunjukkan class dan package diagram; **komponen-dan-konektor** oleh component, sequence, dan blueprint; **alokasi** oleh deployment diagram. Diagram mengikuti UML 2.5.1 [9]; diagram konteks, utility tree, blueprint, dan diagram gaya/pola bukan diagram UML baku. Elemen adalah rancangan konseptual, bukan modul internal KALAM UMI yang terverifikasi.


### 4.1.1 Diagram konteks

![Diagram konteks](../diagram/context.png)

*Gambar 7. Diagram konteks • CON-01 • Batas sistem, aktor manusia, dan sistem luar.*


### 4.1.2 Gambar arsitektur perangkat lunak (blueprint)

![Blueprint arsitektur](../diagram/blueprint.png)

*Gambar 8. Blueprint arsitektur • QA-03, QA-04 • Struktur menyeluruh, integrasi, dan aliran.*


### 4.1.3 Pemetaan views

Pemetaan mengikuti model 4+1 [10].

**Tabel 13. Pemetaan 4+1**

| View | Diagram / nomor gambar | Driver / uraian |
|---|---|---|
| Logical | Class diagram (Gambar 10) | QA-05; entitas dan aturan |
| Development | Component dan package (Gambar 11–12) | QA-05; struktur kode |
| Process | Sequence, activity, state (Gambar 13–15) | QA-02, QA-03; perilaku |
| Physical | Deployment (Gambar 16) | QA-04, CON-05; alokasi |
| +1 Scenario | Use case (Gambar 9), QA-01–QA-05 | Mengikat keempat view |


### 4.1.4 Use case diagram

![Use case diagram](../diagram/usecase.png)

*Gambar 9. Use case diagram • UC-01–UC-06 • UC-02 menyertakan UC-03; UC-06 memperluas UC-02.*


### 4.1.5 Class diagram

![Class diagram (logical view)](../diagram/class.png)

*Gambar 10. Class diagram (logical view) • QA-03, QA-05 • Batas 1..20 mengikuti konfigurasi awal.*


### 4.1.6 Component diagram

![Component diagram](../diagram/component.png)

*Gambar 11. Component diagram • QA-05 • Lingkaran = provided interface; panah putus = required.*


### 4.1.7 Package diagram

![Package diagram](../diagram/package.png)

*Gambar 12. Package diagram • QA-05 • Dependensi mengarah ke domain.*


### 4.1.8 Sequence diagram

![Sequence diagram pengumpulan file](../diagram/sequence.png)

*Gambar 13. Sequence diagram pengumpulan file • QA-03 • Mencakup retry, penolakan, dan kegagalan penyimpanan.*


### 4.1.9 Activity diagram

![Activity diagram](../diagram/activity.png)

*Gambar 14. Activity diagram • QA-01, QA-02 • Swimlane mahasiswa dan sistem.*


### 4.1.10 State machine diagram

![State machine objek Submission](../diagram/state.png)

*Gambar 15. State machine objek Submission • QA-03 • SUBMITTED hanya dicapai setelah commit.*


### 4.1.11 Deployment diagram

![Deployment diagram](../diagram/deployment.png)

*Gambar 16. Deployment diagram • QA-04, CON-05 • Target usulan, bukan infrastruktur KALAM saat ini.*


## 4.2 Gaya arsitektur dan pola desain terpilih

**Tabel 14. Gaya dan pola**

| Tingkat | Pilihan | Elemen | Driver / alasan / konsekuensi |
|---|---|---|---|
| Gaya arsitektur | Client-server | Browser, server | CON-02; aturan terpusat, bergantung pada jaringan |
| Pola arsitektur | Layered + Event-Driven [6] | Empat lapisan; SubmissionStored | QA-05, QA-03; modular, tetapi ada latensi lapisan dan konsistensi akhir |
| Pola desain 1 | Chain of Responsibility [7] | ValidationRule | QA-05; urutan aturan perlu diuji |
| Pola desain 2 | Repository [8] | SubmissionRepository | QA-03; mudah diuji, satu abstraksi tambahan |
| Pola desain 3 | Observer [7] | OutboxPublisher | QA-03; pelacakan lebih sulit |

UTS memakai lima lapisan (Presentation, Application, Business Logic, Data Access, Storage). Laporan final menggabungkan Data Access dan Storage menjadi **Infrastructure** serta menamai Business Logic sebagai **Domain**, agar dependensi mengarah ke aturan bisnis.


### Diagram gaya arsitektur terpilih

![Gaya client-server](../diagram/style.png)

*Gambar 17. Gaya client-server • Sumber acuan: [4] • CON-02.*


### Diagram pola arsitektur terpilih

![Pola Layered dan Event-Driven](../diagram/pattern.png)

*Gambar 18. Pola Layered dan Event-Driven • Sumber acuan: [6] • QA-03, QA-05.*


### Diagram kelas pola desain 1: Chain of Responsibility

![Chain of Responsibility](../diagram/chain.png)

*Gambar 19. Chain of Responsibility • QA-05 • Rantai berhenti pada pelanggaran pertama.*


### Diagram kelas pola desain 2: Repository

![Repository](../diagram/repository.png)

*Gambar 20. Repository • QA-03 • Implementasi SQL dapat diganti tiruan saat uji.*


### Diagram kelas pola desain 3: Observer

![Observer](../diagram/observer.png)

*Gambar 21. Observer • QA-03 • Penambahan pelanggan tidak mengubah penerbit.*


## 4.3 Rancangan berbasis komponen dan cloud

**Tabel 15. Komponen dan alokasi**

| Komponen | Disediakan | Dibutuhkan | Node / model layanan |
|---|---|---|---|
| Web UI | Halaman unggah | ISubmissionAPI | Browser |
| UploadController | ISubmissionAPI | IValidation, ISubmission, autentikasi | VM Aplikasi (IaaS) |
| ValidationService | IValidation | SubmissionPolicy | VM Aplikasi |
| SubmissionService | ISubmission | IValidation, IFileStorage, ISubmissionRepository | VM Aplikasi |
| SubmissionRepository | ISubmissionRepository | DBMS | VM Data |
| FileStorageAdapter | IFileStorage | Penyimpanan privat | Storage |
| OutboxPublisher | Penerbitan event | ISubmissionRepository, ISubmissionObserver | VM Aplikasi |
| NotificationHandler | ISubmissionObserver | Layanan notifikasi | VM Aplikasi |

| Aspek | Isian |
|---|---|
| Model layanan dan penerapan | IaaS pada private cloud/pusat data kampus. PaaS dengan object storage menjadi alternatif bila beban tidak dapat ditangani; SaaS tidak dipilih karena perlu integrasi khusus. |
| Dampak kualitas dan biaya | Satu VM aplikasi hemat biaya tetapi menjadi titik kegagalan tunggal. Kelas 100 mahasiswa dapat memerlukan hingga 4.000 MB per tugas pada kasus terburuk. Biaya nyata belum dihitung. |
| Keamanan dan operasi | TLS, hak akses minimum, file privat, audit penolakan/akses, cadangan DB dan file secara konsisten, uji pemulihan, pemantauan ruang disk. |


# BAB V — Evaluasi arsitektur


## 5.1 Evaluasi arsitektur (ATAM/SAAM)

| Aspek | Isian |
|---|---|
| Metode dan alasan | ATAM disederhanakan [11]: cocok untuk mengungkap risiko, sensitivitas, dan trade-off antar-atribut. |
| Ruang lingkup | QA-01 sampai QA-05 pada alur pengumpulan file |
| Peserta / tanggal | Evaluasi penalaran oleh penyusun, 23 Desember 2026. Sesi bersama stakeholder belum dilakukan. |
| Artefak desain | Utility tree, iterasi 1–4, diagram BAB IV, ADR, prototipe |


### Analisis skenario

**Tabel 16. Analisis ATAM**

| Skenario | Pendekatan | Sensitivitas / trade-off | Risiko / non-risiko |
|---|---|---|---|
| QA-01 | Ketentuan dari konfigurasi, pesan spesifik | SP-2: daftar format memengaruhi unggah dan kemampuan dosen membuka file | NR-1: menampilkan aturan berisiko rendah; R-3: informasi tidak sinkron |
| QA-02 | Validasi klien + server | TP-1: umpan balik cepat vs logika ganda | R-1: aturan klien dan server berbeda |
| QA-03 | Kompensasi, idempotency, outbox | Sensitif pada urutan simpan dan commit | R-2: proses mati setelah file tersimpan meninggalkan file yatim |
| QA-04 | File privat, AccessPolicy | Akses terkendali vs beban unduh | R-4: file berbahaya berformat sah belum dipindai |
| QA-05 | Konfigurasi + rantai aturan | SP-1: batas ukuran; TP-2: batas besar vs waktu dan kapasitas | R-5: batas UI, aplikasi, dan proxy tidak sama |

**Sensitivitas SP-1 (perhitungan, bukan pengukuran):** dengan asumsi kecepatan unggah 5 Mbps dan tanpa overhead, 2 MB memerlukan sekitar 3,4 detik, sedangkan 20 file × 2 MB (40 MB) sekitar 67 detik. Menaikkan batas menjawab keluhan ukuran, tetapi memperpanjang jendela gangguan koneksi. Bila batas dinaikkan jauh, unggah bertahap (resumable) perlu dikaji ulang.


### Bukti dan hasil per skenario

Prototipe Python dengan SQLite dan sistem berkas lokal dijalankan pada Linux x86_64, Python 3.12.3, 1 CPU. Format .pdf dan .docx hanya **data uji**. Sumber dan keluaran ada di folder evaluasi/.

**Tabel 17. Hasil per skenario**

| ID | Target | Metode dan bukti | Hasil / status | Tindak lanjut |
|---|---|---|---|---|
| QA-01 | ≤ 10 detik | Penalaran desain | Belum diuji | Uji pengguna |
| QA-02 | P95 ≤ 2 detik | UJI-08: 100× aturan pada file 2 MB | P95 0,003 ms (tanpa HTTP); sebagian | Uji beban HTTP |
| QA-03 | Tolak 100%, sukses terverifikasi, 0 ganda | UJI-01–05 | 7/7 ditolak; 3/3 diterima; 100 retry = 1 catatan; 100 kegagalan = 0 metadata, 0 file yatim | Uji serentak dan proses mati |
| QA-04 | 0 akses tidak sah | UJI-06 | 100/100 ditolak pada fungsi; sebagian | Uji HTTP dan keamanan |
| QA-05 | Tanpa ubah kode | UJI-07 | File 3 MB diterima setelah batas 5 MB; lulus | Uji propagasi |

**Keterbatasan dan mitigasi:** prototipe tidak memuat jaringan, browser, autentikasi, atau KALAM UMI; retry diuji berurutan, bukan serentak. Pada retry serentak, batasan unik mencegah catatan ganda, tetapi salah satu permintaan dapat menerima FAILED dan perlu diperbaiki agar mengembalikan hasil lama. R-1 dan R-5 dimitigasi dengan satu sumber konfigurasi dan uji kesesuaian; R-2 dengan rekonsiliasi; R-4 dengan pemindaian malware.


## 5.2 Architecture Decision Record (ADR)

Keputusan berdampak terbesar disajikan berikut; keempat ADR tersedia pada Lampiran A.

| Aspek | Isian |
|---|---|
| Judul dan nomor | ADR-004: Modular monolith berlapis dengan event melalui outbox |
| Status dan tanggal | Diusulkan — 23 Desember 2026 |
| Konteks | Alur unggah perlu andal dan mudah diubah di dalam KALAM UMI yang sudah berjalan. |
| Alternatif | Konfigurasi saja; modular monolith; microservice unggah |
| Keputusan | Modul berlapis satu deployment; file privat; notifikasi asinkron melalui outbox. Konfigurasi aktivitas tugas dilakukan sebagai langkah awal. |
| Rasional | Memenuhi QA-03 dan QA-05 dengan beban operasi lebih rendah daripada microservice. |
| Konsekuensi | Berbagi sumber daya dengan aplikasi utama; event dapat ganda; bergantung pada validasi ASM-01. |
| Rujukan | Iterasi 1, 3, 4; [2]; [4]; adr/ADR-004-modular-monolith-outbox.md |


## 5.3 Pelacakan driver ke keputusan

**Tabel 18. Matriks pelacakan**

| Driver | Iterasi | Keputusan / ADR | Diagram (gambar) | Evaluasi / status |
|---|---|---|---|---|
| QA-03 | 1, 3 | ADR-003, ADR-004 | 5, 13, 15, 20, 21 | UJI-01–05; prototipe lulus |
| QA-04 | 4 | ADR-001, ADR-004 | 6, 16 | UJI-06; sebagian |
| QA-01 | 2 | ADR-002 | 9, 14 | Belum diuji |
| QA-02 | 2 | ADR-001 | 4, 13, 14 | UJI-08; sebagian |
| UC-02/03 | 2, 3 | ADR-001, ADR-003 | 9, 13, 19 | UJI-01–02 |
| CON-01 | 1 | ADR-004 | 3, 7 | Menunggu konfirmasi ASM-01 |


# BAB VI — Penutup


## 6.1 Kesimpulan dan rekomendasi

Perancangan ADD 3.0 dalam empat iterasi menghasilkan modul pengumpulan file berlapis yang menampilkan ketentuan sebelum unggah, memvalidasi di klien dan server dengan server sebagai penentu, serta hanya menyatakan berhasil setelah file dan metadata tersimpan. Prototipe mendukung logika QA-03 dan QA-05; QA-02 dan QA-04 baru sebagian terbukti, sedangkan QA-01 belum diuji. Dengan demikian, masalah keterbatasan format dan ukuran file **belum dapat dinyatakan selesai** pada KALAM UMI. Desain ini membuat batas lebih jelas dan dapat disesuaikan, tetapi penetapan nilai batas tetap merupakan kebijakan pengelola.

**Rekomendasi:** (1) konfirmasi platform, sumber batas 2 MB, dan format resmi; (2) tampilkan tipe file yang diterima pada pengaturan tugas dan naikkan batas bila kapasitas serta kebijakan mengizinkan; (3) lakukan wawancara dan uji kegunaan; (4) jalankan uji beban, keamanan, dan kegagalan serentak pada lingkungan uji; (5) tambahkan rekonsiliasi file dan pemindaian malware.


## Daftar pustaka

[1] Moodle, “Assignment settings,” MoodleDocs. [Online]. Available: https://docs.moodle.org/en/mod/assignment/upload. Accessed: Dec. 23, 2026.

[2] H. Cervantes and R. Kazman, Designing Software Architectures: A Practical Approach. Boston, MA, USA: Addison-Wesley, 2016.

[3] ISO/IEC 25010:2023, Systems and Software Engineering — SQuaRE — Product Quality Model. Geneva, Switzerland: ISO, 2023.

[4] L. Bass, P. Clements, and R. Kazman, Software Architecture in Practice, 4th ed. Boston, MA, USA: Addison-Wesley, 2021.

[5] OWASP, “File Upload Cheat Sheet,” OWASP Cheat Sheet Series. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html. Accessed: Dec. 23, 2026.

[6] F. Buschmann, R. Meunier, H. Rohnert, P. Sommerlad, and M. Stal, Pattern-Oriented Software Architecture: A System of Patterns. Chichester, U.K.: Wiley, 1996.

[7] E. Gamma, R. Helm, R. Johnson, and J. Vlissides, Design Patterns: Elements of Reusable Object-Oriented Software. Reading, MA, USA: Addison-Wesley, 1994.

[8] M. Fowler, Patterns of Enterprise Application Architecture. Boston, MA, USA: Addison-Wesley, 2002.

[9] Object Management Group, Unified Modeling Language, version 2.5.1, 2017. [Online]. Available: https://www.omg.org/spec/UML/2.5.1

[10] P. B. Kruchten, “The 4+1 View Model of architecture,” IEEE Software, vol. 12, no. 6, pp. 42–50, Nov. 1995.

[11] R. Kazman, M. Klein, and P. Clements, “ATAM: Method for architecture evaluation,” Software Engineering Institute, Pittsburgh, PA, USA, Tech. Rep. CMU/SEI-2000-TR-004, 2000.



## Lampiran A. ADR lengkap

**ADR-001: Validasi akhir pada sisi server**

| Aspek | Isian |
|---|---|
| Status / tanggal | Diterima sebagai keputusan rancangan (UTS) — diperbarui 23 Desember 2026 |
| Konteks | Validasi browser dapat dilewati atau dimanipulasi. |
| Alternatif | Validasi server saja; klien + server |
| Keputusan | Server menjadi otoritas jumlah, ukuran, ekstensi, tipe konten, dan aturan tugas; klien hanya umpan balik awal. |
| Konsekuensi | Konsisten dan lebih aman; ada pemeriksaan berulang. |

**ADR-002: Menampilkan ketentuan sebelum unggah**

| Aspek | Isian |
|---|---|
| Status / tanggal | Diterima sebagai keputusan rancangan (UTS) — diperbarui 23 Desember 2026 |
| Konteks | Mahasiswa perlu tahu aturan sebelum memilih file. |
| Alternatif | Teks statis; API ketentuan |
| Keputusan | UI menampilkan format, ukuran, dan jumlah dari konfigurasi tugas. |
| Konsekuensi | Informasi sinkron; konfigurasi harus dipelihara. |

**ADR-003: Konfirmasi setelah file dan metadata tersimpan**

| Aspek | Isian |
|---|---|
| Status / tanggal | Diterima sebagai keputusan rancangan (UTS) — diperbarui 23 Desember 2026 |
| Konteks | Status sukses terlalu dini menyesatkan. |
| Alternatif | BLOB di DB; file terpisah + kompensasi |
| Keputusan | Sukses hanya setelah file tersimpan dan transaksi metadata commit; retry memakai Idempotency-Key. |
| Konsekuensi | Status dapat dipercaya; perlu kompensasi dan rekonsiliasi. |

**ADR-004: Modular monolith berlapis dengan event melalui outbox**

| Aspek | Isian |
|---|---|
| Status / tanggal | Diusulkan — diperbarui 23 Desember 2026 |
| Konteks | Alur unggah perlu andal dan mudah diubah dalam sistem yang sudah berjalan. |
| Alternatif | Konfigurasi saja; modular monolith; microservice |
| Keputusan | Modul berlapis satu deployment, file privat, notifikasi asinkron via outbox. |
| Konsekuensi | Operasi sederhana; berbagi sumber daya; event dapat ganda. |

Repository: https://github.com/a-ishaq-muhammad-196/apl-tugas1-kelompok-08 (folder adr/).


## Lampiran B. Bukti studi kasus

**B.1 Halaman pengumpulan tugas.** Temuan: maksimum ukuran file 2 MB dan maksimum 20 file. Berkas screenshot asli tidak tersedia di repository saat laporan disusun dan harus dilampirkan sebelum pengumpulan. Belum ada data wawancara atau survei.

**B.2 Keluaran pengujian prototipe (23 Desember 2026).**

```
UJI-01 ditolak: 7/7
UJI-02 diterima (termasuk tepat 2 MB dan 20 file): 3/3
UJI-03 100 retry: catatan=1, id unik=1
UJI-04 gagal storage: FAILED=50/50, metadata=0, file yatim=0
UJI-04 gagal database: FAILED=50/50, metadata=0, file yatim=0
UJI-05 notifikasi gagal -> SUBMITTED
UJI-06 akses mahasiswa lain ditolak: 100/100; pemilik=True
UJI-07 batas 5 MB via konfigurasi, file 3 MB -> SUBMITTED
UJI-08 validasi 100x file 2 MB: P95=0.003 ms, median=0.002 ms
Lingkungan: Linux x86_64 Python 3.12.3 CPU 1
```


## Lampiran C. Matriks pekerjaan kelompok

Tanggal pembaruan: 23/12/2026  |  Verifikator: belum diverifikasi koordinator. A1 = A. Ishaq Muhammad; A2 = Ilham Saputra. PIC berikut adalah **usulan** dan wajib disesuaikan dengan kontribusi nyata. Status Selesai berarti keluaran ada dalam laporan ini.

| ID | Item / topik | PIC | Status | Bukti / keluaran | Alasan / tindak lanjut |
|---|---|---|---|---|---|
| T01 | Konteks dan stakeholder | A1 | Selesai | Bagian 1.1–1.3 | - |
| T02 | Bukti observasi/wawancara | A1, A2 | Tunda | Lampiran B | Lampirkan screenshot; wawancara |
| T03 | Kebutuhan fungsional | A1 | Selesai | 2.1 | - |
| T04 | Skenario atribut kualitas | A1 | Selesai | 2.2 | - |
| T05 | Utility tree dan prioritas | A1 | Selesai | Gambar 2 | - |
| T06 | Kendala, concern, driver | A1 | Selesai | 2.3–2.5 | - |
| T07 | Iterasi ADD 1 | A1 | Selesai | Gambar 3 | - |
| T08 | Iterasi ADD 2 | A1 | Selesai | Gambar 4 | - |
| T09 | Iterasi ADD 3 | A1 | Selesai | Gambar 5 | - |
| T10 | Diagram konteks | A1 | Selesai | Gambar 7 | - |
| T11 | Use case diagram | A1 | Selesai | Gambar 9 | - |
| T12 | Class diagram | A1 | Selesai | Gambar 10 | - |
| T13 | Sequence diagram | A1 | Selesai | Gambar 13 | - |
| T14 | Activity diagram | A1 | Selesai | Gambar 14 | - |
| T15 | State machine diagram | A1 | Selesai | Gambar 15 | - |
| T16 | Component diagram | A1 | Selesai | Gambar 11 | - |
| T17 | Package diagram | A1 | Selesai | Gambar 12 | - |
| T18 | Deployment diagram | A1 | Selesai | Gambar 16 | - |
| T19 | Blueprint arsitektur | A1 | Selesai | Gambar 8 | - |
| T20 | Gaya arsitektur | A1 | Selesai | Gambar 17 | - |
| T21 | Pola arsitektur | A1 | Selesai | Gambar 18 | - |
| T22 | Pola desain 1: Chain of Responsibility | A1 | Selesai | Gambar 19 | - |
| T23 | Pola desain 2: Repository | A1 | Selesai | Gambar 20 | - |
| T24 | Pola desain 3: Observer | A1 | Selesai | Gambar 21 | - |
| T25 | 4+1 view dan pemetaan cloud | A1 | Selesai | 4.1.3, 4.3 | - |
| T26 | Evaluasi ATAM dan ADR | A1 | Selesai | 5.1–5.2, adr/ | Evaluasi penalaran penyusun |
| T27 | Matriks pelacakan driver | A1 | Selesai | 5.3 | - |
| T28 | Pengujian aktual skenario QA | A1 | Tunda | evaluasi/ (prototipe) | Uji pada lingkungan uji KALAM |
| T29 | Repository dan bukti kontribusi | A1, A2 | Tunda | Riwayat commit | Tiap anggota commit; unggah berkas final |
| T30 | Kesimpulan, referensi, finalisasi | A1 | Tunda | BAB VI | Lengkapi kelas dan verifikasi |
| T31 | Iterasi ADD 4 | A1 | Selesai | Gambar 6 | - |

**Tabel 19. Rekap status**

| Selesai | Tunda | Gagal | Total item |
|---|---|---|---|
| 27 | 4 | 0 | 31 |

Bukti kontribusi yang sudah ada: commit A1 (ffee863), B1 (7a1677d), B2 (d002225) oleh A. Ishaq Muhammad; pembaruan README (f2f7e4e) oleh ilhamsaputra023.
