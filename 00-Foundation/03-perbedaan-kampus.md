# Perbedaan Kampus Batam dan Tanjungpinang

## Ringkasan
Kedua kampus tidak dirancang identik. Perbedaan mengikuti kebutuhan pengguna dan bentuk lahan di masing-masing kota. Batam padat dan industri, Tanjungpinang tersebar dan dekat laut. Dokumen ini menjelaskan perbedaan itu beserta alasannya, supaya desain tidak terlihat seperti salinan.

## Lahan dan bentuk gedung

Angka luas lahan adalah asumsi skenario, bukan data resmi. Kalau mengutip luas sungguhan, sumbernya harus ditulis.

| Aspek | Batam | Tanjungpinang |
|---|---|---|
| Lahan (asumsi) | Sempit, sekitar 10 hektar | Lebih lapang, sekitar 25 hektar |
| Bentuk gedung | Bertingkat, 5 lantai, saling berdekatan | 2–3 lantai, tersebar |
| Jarak antar gedung | Sampai sekitar 300 m | Sekitar 300–900 m |
| Kabel antar gedung | Fiber multimode, cukup untuk 10 Gbps sampai sekitar 300 m | Fiber single-mode, bisa sampai 10 km |
| Switch per gedung (nyata) | 1 switch utama + 1 per lantai | 1 switch utama + 1 per lantai, lantai lebih sedikit |
| Ruang core | Dua ruang di lantai berbeda dalam satu gedung | Dua ruang di dua gedung berbeda |
| Wi-Fi | AP padat per lantai | Ditambah AP outdoor untuk plaza dan acara |

Kenapa lahan berpengaruh: kabel tembaga UTP hanya boleh sampai 100 m. Gedung bertingkat butuh satu switch di tiap lantai, di ruang IDF. Antar gedung memakai fiber, dan jenis fiber ditentukan jarak. Kampus yang tersebar butuh fiber single-mode dan AP outdoor. Kampus yang padat butuh banyak AP dalam satu gedung tinggi dan ruang core yang dipisah supaya satu kebakaran tidak mematikan dua core sekaligus.

Fiber, lantai, dan ruang server tidak ada di Packet Tracer. Bagian ini hanya didokumentasikan, tidak dikonfigurasi.

## Perbedaan yang disengaja

### Kampus Batam

| ID | Perbedaan | Alasan | Dampak |
|---|---|---|---|
| R-A1 | VLAN 110 Lab Industri, terisolasi total | FTIM mengajarkan PLC dan robotika; alat otomasi tidak boleh terjangkau dari jaringan lain | ACL hanya izinkan ICMP ke gateway |
| R-A2 | VLAN 120 Cyber Lab, Internet saja | FTDS melatih serangan dan pertahanan; alat uji tidak boleh mengenai jaringan kampus | ACL izinkan Internet, tolak VLAN kampus |
| R-A3 | VLAN 71 DMZ dengan static NAT | Portal riset dan mitra industri harus bisa dibuka dari luar, tapi tidak boleh di jaringan dalam | Static NAT di Batam-Edge; DMZ tidak bisa memulai koneksi ke klien |
| R-A4 | Batam-Access-Perpustakaan terpisah | Perpustakaan adalah gedung sendiri dengan ratusan pengguna bersamaan | Switch baru, VLAN 60 dan 95 |
| R-A5 | WLC dan Internet berlapis | Hampir di batas 3.000 klien; industri dan riset butuh uptime tinggi | Hanya rekomendasi produksi, tidak diubah di PT |
| R-A6 | VLAN 150 Asrama internasional + Batam-Access-Asrama | Mahasiswa internasional dan penerima beasiswa tinggal di asrama kecil di kampus | Switch baru dan VLAN /23 |
| R-A7 | Gedung bertingkat, switch per lantai, fiber multimode | Lahan sempit sehingga gedung tinggi dan rapat | Hanya dokumentasi; PT memakai satu switch per gedung |

### Kampus Tanjungpinang

| ID | Perbedaan | Alasan | Dampak |
|---|---|---|---|
| R-B1 | Tanjungpinang-Access-Stasiun-Laut di Stasiun Laut, hanya satu uplink | FKP punya lab lapangan jauh di tepi laut; di kepulauan biasanya hanya ada satu link | Pengecualian aturan dua uplink; masuk SPOF register |
| R-B2 | VLAN 150 dan 151 Asrama putra dan putri + Tanjungpinang-Access-Asrama | Mahasiswa dari pulau lain tinggal di asrama; 400 penghuni x 2,5 perangkat hampir memenuhi satu /22 | Satu switch baru dan dua VLAN /22 |
| R-B3 | Guest diperbesar jadi /23, lease 1 jam | Acara pariwisata dan pemerintah mendatangkan banyak tamu sekaligus | Ubah mask VLAN 80 dan pool |
| R-B4 | Rate limit guest dan asrama | Internet 1 Gbps, kebutuhan puncak 2,5 Gbps | Hanya desain QoS di WLC; tidak disimulasikan |
| R-B5 | Tidak ada Batam-Access-Perpustakaan | Perpustakaan kecil, satu gedung dengan rektorat | VLAN 60 tetap di Tanjungpinang-Access-Rektorat-IT |
| R-B6 | Gedung rendah dan tersebar, fiber single-mode, AP outdoor | Lahan lebih lapang, jarak antar gedung jauh, ada plaza untuk acara | Hanya dokumentasi |
| R-B7 | FlexConnect untuk AP di Stasiun Laut | Link ke kampus utama satu-satunya dan bisa putus; stasiun tetap perlu Wi-Fi lokal | Hanya desain, tidak disimulasikan |

## Gedung dan switch

| Kampus | Gedung | Switch | VLAN utama |
|---|---|---|---|
| Batam | FTIM | Batam-Access-FTIM | 10, 95, 110, 99 |
| Batam | FTDS | Batam-Access-FTDS | 20, 95, 120, 99 |
| Batam | FMPL | Batam-Access-FMPL | 30, 95, 99 |
| Batam | FBPI | Batam-Access-FBPI | 40, 95, 99 |
| Batam | Rektorat dan IT | Batam-Access-Rektorat-IT | 50, 60, 70, 71, 80, 90, 95, 99, Wi-Fi |
| Batam | Perpustakaan | Batam-Access-Perpustakaan | 60, 95, 99 |
| Batam | Asrama internasional | Batam-Access-Asrama | 95, 99 |
| Tanjungpinang | FKP | Tanjungpinang-Access-FKP | 10, 95, 99 |
| Tanjungpinang | FPP | Tanjungpinang-Access-FPP | 20, 95, 99 |
| Tanjungpinang | FAPP | Tanjungpinang-Access-FAPP | 30, 95, 99 |
| Tanjungpinang | FKBM | Tanjungpinang-Access-FKBM | 40, 95, 99 |
| Tanjungpinang | Rektorat, IT, perpustakaan | Tanjungpinang-Access-Rektorat-IT | 50, 60, 70, 80, 90, 95, 99, Wi-Fi |
| Tanjungpinang | Asrama putra dan putri | Tanjungpinang-Access-Asrama | 95, 99 |
| Tanjungpinang | Stasiun Laut | Tanjungpinang-Access-Stasiun-Laut | 115, 95, 99 |

Kampus Tanjungpinang tidak punya Batam-Access-Perpustakaan karena perpustakaannya kecil dan menyatu dengan gedung rektorat. Itu sengaja, supaya kedua kampus tidak identik.

## Keputusan desain

**Apa:** Batam memakai fiber multimode, Tanjungpinang fiber single-mode.
**Kenapa:** jarak antar gedung di Batam pendek, di Tanjungpinang jauh.
**Risikonya:** biaya fiber single-mode lebih tinggi, dan jenis kabel tidak bisa diuji di Packet Tracer.

**Apa:** Stasiun Laut hanya punya satu uplink.
**Kenapa:** lokasi terpencil di kepulauan biasanya hanya punya satu jalur.
**Risikonya:** kalau link putus, stasiun terputus. Risiko diterima dan dicatat di SPOF register.

**Apa:** Kampus Tanjungpinang punya asrama putra dan putri, Kampus Batam hanya asrama internasional kecil.
**Kenapa:** jumlah penghuni dan kebutuhan malam hari berbeda.
**Risikonya:** B butuh dua subnet /22 dan lebih banyak AP.
