# Design Brief v2: Perluasan Jaringan Kampus 3TIMA

Dokumen ini adalah sumber kebenaran untuk revisi v2. Kalau dokumen lain bertentangan dengan isi di sini, untuk topik yang dibahas di sini dokumen ini yang dipakai.

Asumsi dasar: **Kampus Batam = Kampus Batam** (`10.30.x.x`), **Kampus Tanjungpinang = Kampus Tanjungpinang** (`10.31.x.x`). Angka kapasitas di bawah adalah asumsi perencanaan. Boleh diubah, asal semua dokumen ikut diubah.

Label Baru, Berubah, Tetap, dan catatan "sebelumnya ..." di brief ini hanya penjelasan untuk penulis. Jangan disalin ke dokumen final. Dokumen final hanya menulis keadaan akhir (aturan keras 12 di `OPENCODE-TASKS.md`).

Keputusan terbaru dari pemilik project: (1) kedua kampus punya asrama. Kampus Batam punya asrama kecil untuk mahasiswa internasional dan penerima beasiswa (sekitar 150 orang, VLAN /23). Kampus Tanjungpinang punya asrama besar untuk mahasiswa dari pulau (sekitar 400 orang, dipecah putra dan putri, masing-masing /22). (2) Luas lahan ikut menentukan desain, lihat bagian 6.

---

## 1. Kenapa ada revisi ini

Dosen memberi empat komentar:

1. Jaringan kurang realistis karena belum ada alasan kuat kenapa jaringan ini dibutuhkan, dan belum jelas melayani berapa orang. Targetnya: lebih dari 1.000 mahasiswa bersamaan.
2. Satu fakultas sebaiknya satu gedung, seperti kampus sungguhan.
3. Dua kampus tidak boleh punya desain yang sama persis. Perbedaannya harus punya alasan dari kebutuhan pengguna di kota masing-masing.
4. Luas lahan harus ikut dipertimbangkan, karena menentukan bentuk gedung, jarak antar gedung, dan jenis kabel.

Dokumentasi juga dinilai terlalu teknis dan terasa seperti tulisan AI. Panduan bahasanya ada di `OPENCODE-TASKS.md`.

## 2. Keputusan utama: di-extend, bukan dibongkar

| Bagian | Status | Keterangan |
|---|---|---|
| Collapsed core (2 core), HSRP, Rapid PVST+, EtherChannel Po1, VLAN 99/100/998/999 | Tetap | Sudah diuji, tidak disentuh |
| Batam-Edge, PAT, Batam-ISP, Internet-Simulasi, DNS, HTTPS portal | Tetap | Hanya ditambah route/ACL untuk subnet baru |
| ACL policy matrix, SSH hanya dari Batam-PC-Pengelola-Jaringan | Tetap | Diperluas ke VLAN baru dengan pola yang sama |
| VLAN 10, 20, 30, 40 (subnet /24) | Tetap | Fungsinya dipersempit jadi "staf dan lab kabel" fakultas. Nama VLAN diganti sesuai nama fakultas asli |
| VLAN Wi-Fi mahasiswa per gedung (11, 21, 31, 41, 61) | **Baru** | Ini inti perluasan kapasitas |
| VLAN 90 (Wi-Fi staf) | **Berubah** | Mask dari /24 jadi /23 supaya muat |
| Batam-Access-Perwifi-perpustakaanan dan Batam-Access-Asrama (Kampus Batam), Tanjungpinang-Access-Asrama dan Tanjungpinang-Access-Stasiun-Laut (Kampus Tanjungpinang) | **Baru** | Memakai slot cadangan yang sudah ada di register SPOF dan slot ekspansi |
| Wireless: AP di tiap gedung, VLAN manajemen AP (95), VLAN Wi-Fi klien hanya lewat WLC | **Baru** dan **Berubah** | Lihat bagian 5.6. Menggantikan gambar topologi sebelumnya yang menulis VLAN Wi-Fi di switch access |
| VLAN khusus tiap kampus | **Baru** | Lihat bagian 8 |

Semua yang baru berstatus **Planned (belum diuji di Packet Tracer)** sampai ada bukti. Begitu juga blok konfigurasi lama yang isinya ikut berubah saat digabung. Pola ini sama dengan yang sudah kamu pakai untuk SLAAC VLAN 30–60.

## 3. Kenapa jaringan ini dibutuhkan

### Kampus Batam (A)
Batam adalah kawasan industri dan perdagangan bebas yang dekat Singapura. Banyak pabrik elektronik, galangan kapal, pelabuhan, dan pusat data. Lulusan yang dicari industri adalah yang sudah terbiasa dengan mesin otomasi, cloud, keamanan siber, dan logistik. Artinya kampus ini punya lab yang berat dan beberapa lab berisi perangkat yang berbahaya kalau tersambung ke jaringan umum (PLC pabrik, alat uji keamanan). Mitra industri dan tamu dari luar negeri juga sering datang, jadi ada portal yang perlu bisa dibuka dari luar. Lahan di pulau industri terbatas dan mahal, sehingga kampus dibangun padat dan bertingkat. Ada asrama kecil untuk mahasiswa internasional dan penerima beasiswa. Mahasiswa lain diasumsikan tinggal di kos sekitar kampus.

Perkiraan: 4.000 mahasiswa terdaftar. Saat puncak, sekitar 1.200 mahasiswa online bersamaan di kampus, ditambah sekitar 150 penghuni asrama di malam hari.

### Kampus Tanjungpinang (B)
Tanjungpinang adalah ibu kota Provinsi Kepulauan Riau. Wilayah ini kepulauan, ekonominya bertumpu pada laut, perikanan, pariwisata (Bintan, Pulau Penyengat), dan pemerintahan. Banyak mahasiswa datang dari pulau-pulau lain dan tinggal di asrama, sehingga beban jaringan malam hari besar. Fakultas Kelautan punya fasilitas di tepi laut yang jauh dari kampus utama. Acara pariwisata dan pemerintahan sering mendatangkan banyak tamu sekaligus. Internet di wilayah kepulauan juga lebih terbatas dan lebih mahal, jadi pemakaiannya harus diatur. Lahan relatif lebih lapang, sehingga gedung lebih rendah dan tersebar lebih jauh.

Perkiraan: 3.000 mahasiswa terdaftar. Saat puncak siang sekitar 1.000 online bersamaan, ditambah sekitar 400 penghuni asrama di malam hari.

### Skenario puncak yang dipakai untuk membuktikan desain
**Ujian berbasis komputer (CBT) serentak.** Seribu lebih mahasiswa membuka server ujian di jam yang sama. Kalau jaringan gagal, ujian batal. Skenario ini dipakai untuk menjustifikasi: jumlah alamat IP, jumlah AP, redundansi dua core, lease DHCP yang pendek, dan aturan bahwa lalu lintas ujian (HTTPS ke VLAN 70) selalu diizinkan.

Catatan untuk penulis dokumen: tambahkan satu atau dua sumber nyata (misalnya situs BP Batam atau pemerintah provinsi) untuk klaim tentang karakter kota. Jangan menulis angka statistik yang tidak ada sumbernya.

## 4. Siapa butuh apa

| Pengguna | Kebutuhan | Fitur jaringan yang menjawabnya |
|---|---|---|
| Mahasiswa | Wi-Fi stabil di kelas, perwifi-perpustakaanan, asrama. Akses SIAKAD, e-learning, ujian CBT | VLAN Wi-Fi per gedung, DHCP lease pendek, HSRP |
| Dosen dan staf | Wi-Fi dan kabel yang aman, akses ke data nilai dan administrasi | VLAN staf kabel per fakultas, VLAN 90, VLAN 50 |
| Dekan fakultas | Lab fakultasnya berjalan tanpa terganggu fakultas lain | VLAN per fakultas, lab khusus di VLAN sendiri |
| Rektorat dan bagian keuangan | Data mahasiswa dan keuangan tidak bisa dibuka dari Wi-Fi umum (UU PDP No. 27 Tahun 2022 menuntut data pribadi dilindungi) | VLAN 50 dengan ACL ketat |
| Tamu dan mitra | Internet saja, tanpa menyentuh jaringan dalam | VLAN 80 guest, ACL guest |
| Tim IT | Satu tempat kelola, tahu titik lemah, bisa menambah gedung tanpa ganti IP | VLAN 99, SSH dari Batam-PC-Pengelola-Jaringan, SPOF register, slot cadangan |

## 5. Ukuran jaringan

### 5.1 Asumsi

| Item | Batam | Tanjungpinang |
|---|---|---|
| Mahasiswa terdaftar | 4.000 | 3.000 |
| Online bersamaan saat puncak | 1.200 siang, sekitar 150 asrama malam | 1.000 siang, sekitar 400 asrama malam |
| Perangkat per mahasiswa (HP + laptop) | 2 (asrama 2) | 2 (asrama 2,5) |
| Perangkat Wi-Fi mahasiswa saat puncak | 2.400 | 2.000 siang |
| Dosen dan staf online bersamaan (Wi-Fi) | sekitar 150 orang, 300 perangkat | sekitar 120 orang, 240 perangkat |
| Perangkat tamu saat puncak siang | sekitar 150 | sekitar 250 (bisa lebih saat acara) |
| Kebutuhan bandwidth (2,5 Mbps per pengguna aktif) | 3 Gbps | 2,5 Gbps |
| Bandwidth Internet yang disediakan | 2 Gbps utama + 1 Gbps cadangan | 1 Gbps (+ cadangan kecil) |

Kampus Tanjungpinang sengaja diberi Internet lebih kecil dari kebutuhan puncak. Itu alasan nyata kenapa Kampus Tanjungpinang butuh pengaturan pemakaian (rate limit untuk guest dan asrama).

### 5.2 Alamat IP: cukupkah?

Rumus: perangkat aktif = mahasiswa aktif × perangkat per mahasiswa. Sisakan minimal 30% alamat kosong saat puncak.

Contoh satu gedung fakultas: 250 mahasiswa aktif × 2 = 500 perangkat. Subnet /23 hanya punya 510 alamat, jadi sudah penuh. Subnet /22 punya 1.022 alamat, terpakai sekitar 49%, sisa lebih dari 50%. Karena itu **Wi-Fi mahasiswa per gedung memakai /22**.

Guest juga dicek. Kampus Batam: 150 perangkat tamu di /24 (254 alamat), terpakai sekitar 59%. Kampus Tanjungpinang: 250 perangkat tamu di /23 (510 alamat), terpakai sekitar 49%. Sisa ruang di B dipakai saat acara besar (R-B3).

Lease DHCP untuk Wi-Fi mahasiswa dibuat **2 jam** supaya alamat milik HP yang sudah pergi cepat kembali. Lease staf 8 jam, kabel 1 hari.

Asrama dihitung dengan cara yang sama. Kampus Batam: 150 penghuni × 2 perangkat = 300 alamat. Subnet /23 punya 510 alamat, terpakai sekitar 59%, sisa 41%. Kampus Tanjungpinang: 400 penghuni × 2,5 perangkat = 1.000 alamat. Satu /22 hanya punya 1.022 alamat, jadi hampir penuh (98%). Karena itu asrama B dipecah jadi dua gedung, putra dan putri. Tiap gedung sekitar 200 penghuni × 2,5 = 500 alamat di subnet /22, terpakai sekitar 49%.

### 5.3 Jumlah AP dan kapasitas WLC

Aturan praktis: 50 perangkat per AP. Batam butuh sekitar 56 AP dan Tanjungpinang sekitar 72 AP. Rincian per gedung ada di bagian 5.6.

Cisco WLC 3504 mendukung kira-kira 150 AP dan 3.000 klien (cek datasheet Cisco sebelum dikutip di laporan). Jumlah klien di puncak siang dihitung dari tabel 5.1: mahasiswa + staf + tamu. Batam: 2.400 + 300 + 150 = 2.850 klien, sekitar 95% dari batas, hampir penuh. Tanjungpinang: 2.000 + 240 + 250 = 2.490 klien, sekitar 83%. Puncak asrama terjadi malam hari, jadi tidak ditambahkan ke angka siang. Malam hari klien yang aktif jauh lebih sedikit karena sebagian besar mahasiswa dan staf sudah pulang. Karena itu Batam butuh WLC kedua (HA) atau model lebih besar, sedangkan Tanjungpinang masih cukup dengan satu WLC.

### 5.4 Uplink

Satu gedung fakultas, contoh: 4 switch × 24 port × 1 Gbps = 96 Gbps kapasitas port. Uplink 2 × 10 Gbps = 20 Gbps. Rasio 4,8:1. Pedoman umum Cisco untuk access ke distribution adalah maksimal 20:1, jadi aman.

### 5.5 Yang disimulasikan dan yang hanya dihitung

Packet Tracer tidak bisa membuat ribuan klien. Jadi:

- Yang **dihitung dan didokumentasikan**: jumlah mahasiswa, IP, AP, port, bandwidth, rasio uplink.
- Yang **disimulasikan di PT**: 1–2 klien contoh per VLAN, 2 AP, 1 switch mewakili 1 gedung.
- Tabel "Nyata vs PT" wajib ada di dokumen supaya jujur.

### 5.6 Wireless: WLC dan AP

Singkatnya: AP dicolok langsung ke switch gedungnya, ada tiga jenis VLAN yang terpisah, dan semua AP diatur oleh satu WLC.

**Yang dipilih**

1. **Tiap gedung punya AP sendiri**, dicolok langsung ke port switch gedung itu. Tidak ada "switch anak" di bawah switch access. Alasannya: switch bertingkat menambah titik gagal, membuat uplink makin padat, dan menyulitkan PoE (listrik lewat kabel). Kalau port kurang, di dunia nyata yang ditambah adalah anggota stack di gedung itu. Di PT satu switch tetap mewakili satu gedung.
2. **Tiga jenis VLAN untuk tiga fungsi.** VLAN kabel (10, 20, 30, 40) untuk PC dan lab. VLAN Wi-Fi klien (11, 21, 31, 41, 61, 150, 151) untuk HP dan laptop. VLAN manajemen AP (95, baru) untuk AP itu sendiri. Batas "250 pengguna" adalah batas subnet /24, bukan batas VLAN. VLAN Wi-Fi klien memakai /22 sehingga muat sekitar 1.000 alamat.
3. **Mode local (central switching).** AP membungkus trafik klien dalam terowongan (CAPWAP) menuju WLC, lalu WLC melepasnya ke VLAN klien. Akibatnya VLAN Wi-Fi klien **tidak ada di switch access**. Port AP di switch cukup berupa access port VLAN 95. VLAN Wi-Fi klien hanya ada di jalur WLC ke core: trunk WLC, trunk Batam-Access-Rektorat-IT (atau Tanjungpinang-Access-Rektorat-IT) ke core, dan core.
4. **WLC berada di gedung IT**, terhubung ke Batam-Access-Rektorat-IT lewat trunk (native VLAN 99). Trunk ini membawa VLAN 80, 90, 99, dan semua VLAN Wi-Fi klien kampus itu.

**Dua mode dan kapan dipakai**

| Mode | Trafik klien | Kelebihan | Kekurangan | Dipakai di |
|---|---|---|---|---|
| Local | Lewat WLC | Sederhana, kebijakan terpusat | Semua trafik lewat WLC (bisa jadi hambatan). AP berhenti melayani kalau WLC putus | Baseline kedua kampus |
| FlexConnect | Langsung di switch setempat | WLC tidak jadi hambatan. AP bisa tetap melayani kalau WLC atau link putus | Konfigurasi lebih rumit, VLAN klien harus ada di port AP | Rekomendasi produksi untuk gedung ramai dan Stasiun Laut (B). Hanya desain |

Cek throughput WLC 3504 di datasheet Cisco. Kalau tidak cukup untuk 2.400 klien, jawabannya WLC lebih besar atau FlexConnect untuk gedung yang paling ramai.

**Jumlah AP per gedung** (aturan 50 perangkat per AP)

| Gedung | Kampus Batam | Kampus Tanjungpinang | Catatan |
|---|---|---|---|
| Tiap gedung fakultas (4 gedung) | 10 | 10 | 500 perangkat. A: 2 per lantai × 5. B: 3 sampai 4 per lantai × 3 |
| Perwifi-perpustakaanan | 6 | digabung di bawah | A punya Batam-Access-Perwifi-perpustakaanan sendiri |
| Rektorat dan IT (di B termasuk wifi-perpustakaan) | 4 | 6 | |
| Asrama | 6 | 20 | A: 150 penghuni. B: dua gedung, 10 per gedung |
| Stasiun Laut | tidak ada | 2 | |
| AP outdoor (plaza, area acara) | tidak ada | 4 | Sesuai bentuk kampus yang tersebar |
| **Total** | **56** | **72** | Di bawah batas sekitar 150 AP untuk WLC 3504 |

Port AP di tiap switch sama dengan jumlah AP di gedung itu, dan semuanya butuh PoE. Switch 2960-24TT di Packet Tracer tidak punya PoE. Di dunia nyata dipakai switch PoE. Di PT catat cara AP mendapat daya sebagai limitasi.

**Manajemen AP: VLAN 95**

- Kampus Batam: `10.30.95.0/24`. Kampus Tanjungpinang: `10.31.95.0/24`. HSRP Active: Batam-Core-1.
- Pool DHCP `AP-UTAMA-VLAN95` di Batam-Core-2 membagikan alamat .10 sampai .250, dengan option 150 yang menunjuk WLC (`10.X.99.20`). Dengan paling banyak 72 AP, /24 cukup.
- Pool lama `AP-CADANGAN-VLAN99` (VLAN 99, hanya 20 alamat: .100 sampai .119) tidak cukup untuk 56 sampai 72 AP. Pool ini sudah obsolete; baseline PT memakai `WIFI-FLAT-VLAN99` untuk client dan AP static VLAN 99.
- Kenapa dipisah dari VLAN 99: AP jumlahnya banyak dan tersebar di area publik, jadi tidak boleh satu VLAN dengan switch dan Batam-PC-Pengelola-Jaringan. WLC tetap di VLAN 99 (alasan limitasi WLC mengirim management untagged (native VLAN 99)).
- ACL VLAN 95: izinkan DHCP, CAPWAP (UDP 5246 dan 5247) ke WLC, dan ICMP diagnostik. Tolak yang lain. VLAN 95 tidak butuh Internet, jadi tidak masuk ACL PAT dan tidak perlu route balik di Batam-Edge. Kalau VLAN 99 punya ACL, balasan ke VLAN 95 harus diizinkan.
- **Risiko:** AP di VLAN 95 harus bergabung ke WLC di VLAN 99 lewat jalur Layer 3 (option 150). Belum tentu berjalan di PT. Uji paling awal. Kalau gagal, AP dikembalikan ke VLAN 99, pool diperluas menjadi .100 sampai .199 (cek tidak bentrok dengan expansion slot register), dan catat sebagai limitasi baru.

**SSID dan pemetaan VLAN**

| SSID | Pengguna | VLAN klien | Catatan |
|---|---|---|---|
| `Kampus-Mahasiswa-F1` | Mahasiswa FTIM | 11 | SSID per gedung; PT 9.0.1 tidak mendukung override interface AP Group |
| `Kampus-Mahasiswa-F2` | Mahasiswa FTDS | 21 | SSID per gedung |
| `Kampus-Mahasiswa-F3` | Mahasiswa FMPL | 31 | SSID per gedung |
| `Kampus-Mahasiswa-F4` | Mahasiswa FBPI | 41 | SSID per gedung |
| `Kampus-Mahasiswa-Pustaka` | Mahasiswa perpustakaan | 61 | SSID per gedung |
| `Kampus-Staf` | Dosen dan staf | 90 | |
| `Kampus-Tamu` | Tamu | 80 | |
| `Kampus-Asrama` | Penghuni asrama Batam | 150 | |
| `Kampus-Asrama-Putra` | Penghuni asrama putra Tanjungpinang | 150 | |
| `Kampus-Asrama-Putri` | Penghuni asrama putri Tanjungpinang | 151 | |

Di WLC 3504 asli, satu SSID `Kampus-Mahasiswa` dan satu `Kampus-Asrama` bisa di-override per AP Group. PT 9.0.1 mengunci interface per WLAN, jadi SSID dipecah per gedung/putra-putri. Berpindah gedung berarti mendapat IP baru; itu diterima karena mahasiswa jarang berpindah gedung saat sesi panjang.

**Yang harus ikut berubah di konfigurasi**

1. SVI VLAN 95, HSRP, pool `AP-UTAMA-VLAN95`, dan ACL VLAN 95.
2. Port AP di tiap access switch: access VLAN 95 untuk produksi; baseline PT memakai access VLAN 99.
3. WLC: dynamic interface untuk tiap VLAN Wi-Fi klien dan pemetaan SSID.
4. Trunk WLC dan trunk Batam-Access-Rektorat-IT ke core: tambahkan VLAN Wi-Fi klien ke allowed list.
5. Trunk access biasa (Batam-Access-FTIM dan seterusnya): **tidak** membawa VLAN Wi-Fi klien.

## 6. Satu fakultas, satu gedung

Switch Batam-Access-FTIM…F4 sekarang dibaca sebagai **switch utama gedung fakultas**. Di dunia nyata satu gedung berisi beberapa switch bertumpuk (stack); di PT diwakili satu switch.

Kolom VLAN hanya berisi VLAN yang benar-benar ada di switch itu. VLAN Wi-Fi mahasiswa (11, 21, 31, 41, 61, 150, 151) tidak tertulis di sini karena trafik Wi-Fi lewat WLC (bagian 5.6). VLAN 95 adalah VLAN untuk port AP.

### Lahan dan bentuk gedung

Dosen meminta luas lahan dipertimbangkan. Angka lahan di bawah adalah asumsi skenario, bukan data resmi. Kalau kamu mengutip luas lahan sungguhan, beri sumbernya.

| Aspek | Batam | Tanjungpinang |
|---|---|---|
| Lahan (asumsi) | Sempit, sekitar 10 hektar | Lebih lapang, sekitar 25 hektar |
| Bentuk gedung | Bertingkat, 5 lantai, saling berdekatan | 2 sampai 3 lantai, tersebar |
| Jarak antar gedung | Sampai sekitar 300 m | Sekitar 300 sampai 900 m |
| Kabel antar gedung | Fiber multimode (cukup untuk 10 Gbps sampai sekitar 300 m) | Fiber single-mode (bisa sampai 10 km) |
| Switch per gedung (nyata) | 1 switch utama + 1 per lantai | 1 switch utama + 1 per lantai, lantai lebih sedikit |
| Ruang core | Dua ruang berbeda di lantai berbeda dalam satu gedung | Dua ruang di dua gedung berbeda |
| Wi-Fi | AP padat per lantai | Ditambah AP outdoor untuk plaza dan area acara |

Kenapa lahan berpengaruh pada jaringan: kabel tembaga (UTP) hanya boleh sampai 100 m, jadi gedung bertingkat butuh satu switch di tiap lantai (ruang IDF). Antar gedung memakai fiber, dan jenis fiber ditentukan jarak. Kampus yang tersebar butuh fiber single-mode dan AP outdoor. Kampus yang padat butuh banyak AP dalam satu gedung tinggi dan ruang core yang dipisah supaya satu kebakaran tidak mematikan dua core sekaligus.

Fiber, lantai, dan ruang server tidak ada di Packet Tracer. Bagian ini hanya didokumentasikan, tidak dikonfigurasi.

### Kampus Batam (Batam)

| Gedung | Isi | Switch | VLAN di switch |
|---|---|---|---|
| Fakultas Teknik Industri dan Manufaktur Cerdas (FTIM) | Dosen, lab komputer, Lab Industri/IoT | Batam-Access-FTIM | 10, 110, 95 |
| Fakultas Teknologi Digital dan Siber (FTDS) | Dosen, lab, Cyber Lab | Batam-Access-FTDS | 20, 120, 95 |
| Fakultas Maritim, Perkapalan dan Logistik (FMPL) | Dosen, lab simulasi | Batam-Access-FMPL | 30, 95 |
| Fakultas Bisnis dan Perdagangan Internasional (FBPI) | Dosen, lab | Batam-Access-FBPI | 40, 95 |
| Rektorat dan Gedung IT/Data Center | Admin, server, DMZ, WLC, guest, Wi-Fi staf, manajemen | Batam-Access-Rektorat-IT | 50, 70, 71, 80, 90, 99, 95, dan VLAN Wi-Fi ke WLC |
| Perwifi-perpustakaanan | Komputer wifi-perpustakaan, Wi-Fi baca | Batam-Access-Perwifi-perpustakaanan (baru) | 60, 95 |
| Asrama internasional | Wi-Fi asrama, sekitar 150 penghuni | Batam-Access-Asrama (baru) | 95 |

### Kampus Tanjungpinang (Tanjungpinang)

| Gedung | Isi | Switch | VLAN di switch |
|---|---|---|---|
| Fakultas Kelautan dan Perikanan (FKP) | Dosen, lab | Tanjungpinang-Access-FKP | 10, 95 |
| Fakultas Pariwisata dan Perhotelan (FPP) | Dosen, lab hotel | Tanjungpinang-Access-FPP | 20, 95 |
| Fakultas Administrasi Publik dan Pemerintahan (FAPP) | Dosen, lab | Tanjungpinang-Access-FAPP | 30, 95 |
| Fakultas Keguruan dan Budaya Melayu (FKBM) | Dosen, ruang kuliah | Tanjungpinang-Access-FKBM | 40, 95 |
| Rektorat, IT, dan Perwifi-perpustakaanan (satu gedung kecil) | Admin, perwifi-perpustakaanan, server, WLC, guest, Wi-Fi staf, manajemen | Tanjungpinang-Access-Rektorat-IT | 50, 60, 70, 80, 90, 99, 95, dan VLAN Wi-Fi ke WLC |
| Asrama putra dan putri (dua gedung, satu switch di PT) | Wi-Fi asrama, sekitar 400 penghuni | Tanjungpinang-Access-Asrama (baru) | 95 |
| Stasiun Laut FKP (jauh dari kampus, asumsi sekitar 3 km) | Lab lapangan, sensor | Tanjungpinang-Access-Stasiun-Laut (baru) | 115, 95 |

Kampus Tanjungpinang tidak punya Batam-Access-Perwifi-perpustakaanan karena perwifi-perpustakaanannya kecil dan menyatu dengan gedung rektorat. Itu sengaja, supaya kedua kampus tidak identik.

## 7. Tambahan VLAN dan alamat IP

Subnet besar (/22) dialokasikan dari `10.X.128.0/17` supaya tidak bentrok dengan subnet /24 yang sudah ada. X = 30 untuk Kampus Batam, 31 untuk Kampus Tanjungpinang.

### Dipakai kedua kampus

| VLAN | Nama | Subnet | HSRP Active | Keterangan |
|---:|---|---|---|---|
| 11 | WIFI-MAHASISWA-FTIM | 10.X.128.0/22 | Batam-Core-1 | Wi-Fi mahasiswa gedung fakultas 1 |
| 21 | WIFI-MAHASISWA-FTDS | 10.X.132.0/22 | Batam-Core-2 | gedung fakultas 2 |
| 31 | WIFI-MAHASISWA-FMPL | 10.X.136.0/22 | Batam-Core-1 | gedung fakultas 3 |
| 41 | WIFI-MAHASISWA-FBPI | 10.X.140.0/22 | Batam-Core-2 | gedung fakultas 4 |
| 61 | WIFI-PERPUSTAKAAN | A: 10.30.144.0/22, B: 10.31.144.0/23 | Batam-Core-2 | Wi-Fi perwifi-perpustakaanan |
| 90 | WIFI-STAF | 10.X.90.0/23 (sebelumnya /24) | Batam-Core-1 | Wi-Fi staf, diperbesar |
| 95 | MANAJEMEN-AP | 10.X.95.0/24 | Batam-Core-1 | Manajemen AP (bagian 5.6) |

Aturan HSRP: VLAN baru ikut core yang sama dengan VLAN "kembarannya" (11 ikut 10, 21 ikut 20, dst.). Dengan begitu rute balik di Batam-Edge tetap mudah dipetakan per core dan beban tetap seimbang.

### Khusus Kampus Batam

| VLAN | Nama | Subnet | HSRP Active |
|---:|---|---|---|
| 71 | SERVER-DMZ | 10.30.71.0/24 | Batam-Core-1 |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | Batam-Core-1 |
| 120 | LAB-SIBER | 10.30.120.0/24 | Batam-Core-2 |
| 150 | WIFI-ASRAMA | 10.30.148.0/23 | Batam-Core-2 |

### Khusus Kampus Tanjungpinang

| VLAN | Nama | Subnet | HSRP Active |
|---:|---|---|---|
| 115 | STASIUN-LAUT | 10.31.115.0/24 | Batam-Core-1 |
| 150 | WIFI-ASRAMA-PUTRA | 10.31.148.0/22 | Batam-Core-2 |
| 151 | WIFI-ASRAMA-PUTRI | 10.31.152.0/22 | Batam-Core-1 |
| 80 | WIFI-TAMU | 10.31.80.0/23 (sebelumnya /24) | Batam-Core-2 |

Catatan: VLAN baru memakai IPv4 dulu. IPv6 SLAAC tetap hanya untuk VLAN 10–60 seperti rencana yang sudah ada. Tuliskan ini sebagai batasan ruang lingkup, bukan kekurangan.

Yang wajib ikut diperbarui untuk setiap VLAN baru: SVI dan HSRP di kedua core, `ip helper-address` dan pool DHCP (kecuali VLAN 110 yang memakai IP statis, lihat bagian 9), trunk allowed list (VLAN Wi-Fi klien hanya di jalur WLC ke core, bukan di trunk access biasa), route balik di Batam-Edge per grup HSRP, ACL 1 untuk PAT, ACL policy matrix.

## 8. Perbedaan Kampus Batam dan B, dan alasannya

### Kampus Batam (Batam)

| ID | Perbedaan | Alasan dari pengguna | Dampak topologi | Bukti di PT |
|---|---|---|---|---|
| R-A1 | VLAN 110 Lab Industri/IoT, terisolasi total | FTIM mengajarkan PLC dan robotika. Perangkat otomasi jarang di-patch, tidak boleh terjangkau dari jaringan lain maupun Internet | 1 VLAN baru di Batam-Access-FTIM, ACL deny semua keluar | PC di VLAN 110 hanya bisa ping gateway. Ping ke VLAN lain dan Internet gagal |
| R-A2 | VLAN 120 Cyber Lab, Internet saja | FTDS melatih serangan dan pertahanan. Alat serangan tidak boleh mengenai jaringan kampus sungguhan | 1 VLAN baru di Batam-Access-FTDS, ACL boleh Internet, deny VLAN kampus | Internet berhasil, ping ke VLAN 10–99 gagal |
| R-A3 | VLAN 71 DMZ dengan static NAT | Portal riset dan mitra industri harus bisa dibuka dari luar, tapi tidak boleh berada di jaringan dalam | VLAN baru di Batam-Access-Rektorat-IT, static NAT di Batam-Edge | Internet-Simulasi membuka portal DMZ. DMZ tidak bisa memulai koneksi ke VLAN klien. **Hasil uji:** PT 9.0.1 menolak bentuk `interface`; bentuk alamat global eksplisit `203.0.113.2` diterima dan tampil di `show ip nat translations`. Uji HTTPS end-to-end dari Internet-Simulasi terverifikasi live PT 9.0.1 (halaman portal DMZ tampil) |
| R-A4 | Batam-Access-Perwifi-perpustakaanan terpisah | Perwifi-perpustakaanan adalah gedung sendiri dengan ratusan pengguna bersamaan | 1 switch baru, pakai slot cadangan. Batam-Access-Perwifi-perpustakaanan membawa VLAN 60 dan 95. VLAN 61 hanya lewat WLC | Ping dan DHCP VLAN 60 dari PC kabel di Batam-Access-Perwifi-perpustakaanan, dan VLAN 61 dari klien Wi-Fi lewat AP di Batam-Access-Perwifi-perpustakaanan |
| R-A5 | WLC dan Internet berlapis (hanya desain) | Hampir di batas 3.000 klien. Industri dan riset butuh uptime tinggi | Tidak diubah di PT, dicatat sebagai rekomendasi produksi dan SPOF | Dokumen saja |
| R-A6 | VLAN 150 Asrama internasional + Batam-Access-Asrama | Mahasiswa internasional dan penerima beasiswa tinggal di asrama kecil di kampus | 1 switch baru dan VLAN /23 | Klien asrama dapat Internet dan portal, ditolak ke VLAN 50, 99, dan server selain portal |
| R-A7 | Gedung bertingkat, switch per lantai, fiber multimode | Lahan sempit sehingga gedung tinggi dan rapat | Hanya dokumentasi (tabel lahan). Di PT satu switch mewakili satu gedung | Dokumen saja |

### Kampus Tanjungpinang (Tanjungpinang)

| ID | Perbedaan | Alasan dari pengguna | Dampak topologi | Bukti di PT |
|---|---|---|---|---|
| R-B1 | Tanjungpinang-Access-Stasiun-Laut di Stasiun Laut, **hanya satu uplink** | FKP punya lab lapangan jauh di tepi laut. Di wilayah kepulauan biasanya hanya ada satu link (wireless bridge atau fiber sewa) | Pengecualian dari aturan "dua uplink ke dua core". Masuk SPOF register sebagai risiko yang diterima | Sensor di VLAN 115 hanya bisa DHCP, DNS, dan HTTPS ke server di VLAN 70. Link putus: stasiun terputus, kampus tidak terganggu |
| R-B2 | VLAN 150 dan 151 Asrama putra dan putri + Tanjungpinang-Access-Asrama | Mahasiswa dari pulau lain tinggal di asrama. Puncak malam hari (streaming), berlawanan dengan puncak siang. 400 penghuni × 2,5 perangkat = 1.000 alamat, hampir memenuhi satu /22, jadi dipecah dua gedung | 1 switch baru dan 2 VLAN /22 | Klien asrama dapat Internet dan portal, ditolak ke VLAN 50, 99, dan server selain portal |
| R-B3 | Guest diperbesar jadi /23, lease 1 jam | Acara pariwisata dan pemerintah mendatangkan banyak tamu sekaligus | Hanya ubah mask VLAN 80 dan pool | Pool guest menunjukkan kapasitas lebih besar |
| R-B4 | Pengaturan pemakaian (rate limit guest dan asrama), hanya desain | Internet 1 Gbps, kebutuhan puncak 2,5 Gbps | Dicatat sebagai desain QoS di WLC. Tidak disimulasikan | Dokumen saja |
| R-B5 | Tidak ada Batam-Access-Perwifi-perpustakaanan | Perwifi-perpustakaanan kecil, satu gedung dengan rektorat | VLAN 60 tetap di Tanjungpinang-Access-Rektorat-IT. VLAN 61 hanya lewat WLC | Ping dan DHCP VLAN 60 dari PC kabel, dan VLAN 61 dari klien Wi-Fi lewat AP di Tanjungpinang-Access-Rektorat-IT |
| R-B6 | Gedung rendah dan tersebar, fiber single-mode, AP outdoor | Lahan lebih lapang, jarak antar gedung jauh, ada plaza untuk acara | Hanya dokumentasi (tabel lahan). Di PT satu switch mewakili satu gedung | Dokumen saja |
| R-B7 | FlexConnect untuk AP di Stasiun Laut (hanya desain) | Link ke kampus utama satu-satunya dan bisa putus. Stasiun tetap perlu Wi-Fi lokal | Tidak disimulasikan di PT | Dokumen saja |

## 9. Aturan keamanan untuk VLAN baru

| VLAN | DHCP, DNS | HTTPS portal | Server lain | Antar-VLAN klien | Internet | VLAN 99 |
|---|---|---|---|---|---|---|
| 11, 21, 31, 41, 61 | Ya | Ya | Tidak | Tidak | Ya | Tidak |
| 150 Asrama (A), 150 dan 151 Asrama (B) | Ya | Ya | Tidak | Tidak | Ya | Tidak |
| 110 Lab Industri (A) | Tidak (IP statis) | Tidak | Tidak | Tidak | **Tidak** | Tidak |
| 120 Cyber Lab (A) | Ya | Tidak | Tidak | Tidak | Ya | Tidak |
| 71 DMZ (A) | Ya | Dari luar saja | Hanya port tertentu ke VLAN 70 | Tidak memulai | Ya | Tidak |
| 115 Stasiun Laut (B) | Ya | Ya | Hanya HTTPS ke VLAN 70 | Tidak | Terbatas | Tidak |
| 95 MANAJEMEN-AP (A dan B) | Hanya DHCP | Tidak | Tidak | Tidak | Tidak | Hanya CAPWAP (UDP 5246, 5247) dan ICMP ke WLC |
| 80 Guest (A /24, B /23) | Ya | Tidak | Tidak | Tidak | Ya | Tidak |

VLAN 110 memakai IP statis. Perangkat PLC dan robot di lab industri biasanya memang diberi alamat tetap, dan tanpa DHCP aturan ACL-nya paling sederhana: hanya ICMP ke gateway yang diizinkan. Karena itu VLAN 110 tidak punya pool DHCP dan tidak memakai `ip helper-address`. Alamat statis diambil dari .10 sampai .200, gateway tetap alamat HSRP.

Baris VLAN 80 hanya pengingat supaya semua VLAN ada di satu tabel. Aturan ACL guest lama tetap berlaku. Yang berubah hanya mask dan lease guest Kampus Tanjungpinang (R-B3). Kalau isi baris ini berbeda dengan ACL guest lama yang sudah diuji, ACL lama yang dipakai.

Jalur ujian CBT (HTTPS dari VLAN Wi-Fi mahasiswa ke server ujian di VLAN 70) wajib dicatat sebagai izin eksplisit di policy matrix.

## 10. Tambahan SPOF register

| Titik lemah | Mitigasi di produksi | Status di proyek |
|---|---|---|
| Satu switch per gedung | Stack dua anggota atau dua switch | Diterima (PT mewakili satu switch) |
| Tanjungpinang-Access-Stasiun-Laut satu uplink | Link cadangan LTE atau radio kedua | Risiko diterima, stasiun mandiri sementara |
| Batam-Edge tunggal | Dua edge router (HSRP/GLBP) | Sudah ada di SPOF, dipertahankan |
| Batam-Server-DHCP-DNS tunggal | Dua server dengan DHCP failover | Dicatat, penting untuk CBT |
| WLC tunggal | WLC HA (SSO) | Dicatat, mendesak untuk Batam |
| Satu ISP | Dua ISP berbeda | Rekomendasi produksi (di luar build) |
| Server DMZ tunggal (A) | Dua server di belakang load balancer | Dicatat |
| Dua core dalam satu gedung (A, lahan sempit) | Pisahkan ke dua ruang tahan api atau dua lantai | Dicatat |

## 11. Perubahan requirement

- Naikkan versi: Requirements v1.4. Catat di Revision History yang ringkas (satu baris per CHG). Ini satu-satunya tempat riwayat perubahan.
- Perubahan baru: CHG-17 sampai seterusnya (satu per perubahan besar: kapasitas, gedung, VLAN khusus A, VLAN khusus B, pemecahan Batam-Access-Rektorat-IT, asrama kedua kampus, bentuk gedung dan kabel sesuai lahan, desain wireless (VLAN 95, AP per gedung, WLC), perubahan mask VLAN 90 dan guest B).
- FR baru: **kapasitas** Kapasitas (minimal 1.000 pengguna bersamaan per kampus, dibuktikan dengan perhitungan dan tabel). **satu fakultas satu gedung** Satu fakultas satu gedung (pemetaan gedung ke switch ke VLAN, plus bentuk gedung dan kabel sesuai luas lahan). **kebutuhan khusus kampus** Kebutuhan khusus kampus (R-A1…R-A7, R-B1…R-B7). **desain wireless realistis** Desain wireless realistis (AP di tiap gedung, VLAN manajemen AP terpisah, VLAN Wi-Fi klien per gedung, pemetaan WLC dan SSID).
- Bagian 4.2 (out of scope): dual-ISP tetap di luar build, tapi boleh dibahas sebagai rekomendasi. Pastikan kalimat "branch campus terpisah" tidak bertentangan dengan keberadaan Kampus Tanjungpinang. Tuliskan bahwa Kampus Tanjungpinang adalah kampus mandiri dengan jaringan sendiri.
- Perbarui juga: RTM, test matrix, SPOF register, expansion slot register, daftar alamat lengkap, alur Fase build, acceptance criteria.
- Jangan ubah ID lama (konfigurasi dasar perangkat…register SPOF dan slot ekspansi, V-xx, CHG-01…CHG-16, AR-xx).

## 12. Batasan simulasi (harus ditulis jujur)

- PT tidak mensimulasikan ribuan klien. Kapasitas dibuktikan dengan perhitungan, tabel, dan klien contoh.
- WLC HA, dual-ISP, rate limit, dan wireless bridge tidak disimulasikan.
- Static NAT untuk DMZ memakai alamat global eksplisit karena PT 9.0.1 menolak bentuk `interface`; HTTPS end-to-end dari Internet-Simulasi terverifikasi live PT 9.0.1 (halaman portal DMZ tampil).
- Lantai, ruang IDF, jenis fiber, dan AP outdoor tidak ada di PT. Hanya dokumentasi.
- Di PT belum tentu didukung: AP join lintas VLAN (VLAN 95 ke WLC di VLAN 99), AP group, FlexConnect, dan PoE pada 2960-24TT. Uji yang pertama lebih awal, catat sisanya sebagai limitasi.
- Semua hal baru berstatus Planned sampai ada screenshot atau output perintah.

## 13. Pertanyaan yang mungkin ditanyakan dosen

**Kenapa pakai dua core dan bukan satu?** Kalau satu core mati saat ujian, seluruh kampus mati. Dua core dengan HSRP membuat gateway tetap hidup. Biayanya satu switch tambahan, jauh lebih murah daripada ujian yang batal.

**Kenapa Wi-Fi mahasiswa dipisah dari VLAN fakultas?** Staf dan lab kabel punya data yang lebih sensitif. Kalau digabung dengan ratusan HP mahasiswa, satu masalah di Wi-Fi bisa mengganggu lab, dan sulit membuat aturan keamanan yang berbeda.

**Kenapa /22?** Satu gedung bisa punya 500 perangkat bersamaan. /23 hanya muat 510, jadi penuh. /22 muat 1.022, terpakai sekitar separuh.

**Kamu hanya menyimulasikan beberapa PC. Bagaimana membuktikan 1.000 mahasiswa?** Kapasitas dibuktikan lewat perhitungan IP, AP, bandwidth, dan rasio uplink. Packet Tracer dipakai untuk membuktikan logikanya benar (VLAN, DHCP, routing, ACL, failover) pada klien contoh.

**Kenapa dua kampus berbeda?** Kebutuhan penggunanya berbeda. Batam punya lab industri dan siber yang harus diisolasi dan portal mitra yang harus terbuka dari luar. Tanjungpinang punya asrama, stasiun laut yang jauh, dan Internet yang lebih kecil.

**Kenapa Stasiun Laut hanya punya satu uplink?** Di wilayah kepulauan biasanya hanya ada satu jalur ke lokasi terpencil. Kami tidak menyembunyikannya: risikonya tercatat di SPOF register beserta mitigasi untuk produksi.

**Kenapa bentuk gedung Batam dan Tanjungpinang berbeda?** Lahan Batam sempit dan mahal, jadi gedung tinggi dan rapat, dengan fiber multimode dan satu switch per lantai. Lahan Tanjungpinang lebih lapang, jadi gedung rendah dan tersebar, dengan fiber single-mode dan AP outdoor.

**Kenapa asrama Tanjungpinang dua VLAN?** Satu /22 hanya muat 1.022 alamat, sedangkan 400 penghuni dengan 2,5 perangkat butuh sekitar 1.000. Hampir penuh. Dipecah jadi putra dan putri, masing-masing sekitar 500 alamat, terpakai sekitar separuh.

**Kenapa AP dicolok langsung ke switch gedung dan tidak lewat switch kecil lagi?** Switch bertingkat menambah titik gagal, membuat uplink padat, dan menyulitkan PoE. Kalau port kurang, tambah anggota stack di gedung itu.

**Kenapa VLAN Wi-Fi tidak ada di switch access?** Di mode local, AP mengirim trafik klien lewat terowongan ke WLC. VLAN klien baru muncul saat keluar dari WLC menuju core. Port AP produksi cukup access VLAN 95; baseline PT memakai access VLAN 99.

**Kenapa AP punya VLAN sendiri (95)?** AP banyak dan tersebar di area publik, jadi dipisah dari VLAN manajemen switch. ACL VLAN 95 hanya mengizinkan DHCP dan CAPWAP ke WLC.

**Apa yang belum selesai?** Semua yang berstatus Planned. Itu tertulis jelas di dokumen, termasuk apa yang tidak bisa disimulasikan PT.
