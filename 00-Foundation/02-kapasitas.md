# Kapasitas dan Ukuran Jaringan

## Ringkasan
Dokumen ini menghitung apakah jaringan cukup untuk jumlah pengguna di kedua kampus. Angka kapasitas adalah asumsi perencanaan, bukan hasil pengukuran. Perhitungan dipakai untuk menentukan ukuran subnet, jumlah AP, bandwidth, dan rasio uplink. Packet Tracer tidak bisa membuat ribuan klien, jadi bagian akhir menjelaskan apa yang nyata dan apa yang hanya dihitung.

## Asumsi dasar

| Item | Batam | Tanjungpinang |
|---|---|---|
| Mahasiswa terdaftar | 4.000 | 3.000 |
| Online bersamaan saat puncak | 1.200 siang, 150 asrama malam | 1.000 siang, 400 asrama malam |
| Perangkat per mahasiswa | 2 (HP + laptop) | 2 siang, 2,5 di asrama |
| Perangkat Wi-Fi mahasiswa saat puncak | 2.400 | 2.000 |
| Dosen dan staf online | 150 orang, 300 perangkat | 120 orang, 240 perangkat |
| Perangkat tamu saat puncak | 150 | 250 |
| Kebutuhan bandwidth (2,5 Mbps per pengguna aktif) | 3 Gbps | 2,5 Gbps |
| Internet yang disediakan | 2 Gbps utama + 1 Gbps cadangan | 1 Gbps + cadangan kecil |

Kampus Tanjungpinang sengaja diberi Internet lebih kecil dari kebutuhan puncak. Itu alasan nyata kenapa B butuh pengaturan pemakaian untuk guest dan asrama.

## Cara menghitung alamat IP

Rumusnya sederhana:

perangkat aktif = mahasiswa aktif x perangkat per mahasiswa.

Sisakan minimal 30% alamat kosong saat puncak. Artinya pemakaian tidak boleh lebih dari 70%.

Contoh satu gedung fakultas: 250 mahasiswa aktif x 2 perangkat = 500 perangkat. Subnet /23 hanya punya 510 alamat, jadi hampir penuh. Subnet /22 punya 1.022 alamat. Dengan 500 perangkat, terpakai sekitar 49%, sisa lebih dari 50%. Karena itu Wi-Fi mahasiswa per gedung memakai /22.

## Hasil per segmen

| Segmen | Pengguna | Perangkat | Subnet | Terpakai |
|---|---:|---:|---|---:|
| Wi-Fi fakultas A (tiap gedung) | 250 | 500 | /22 (1.022) | 49% |
| Wi-Fi fakultas B (tiap gedung) | 250 | 500 | /22 (1.022) | 49% |
| Perpustakaan A | 250 | 500 | /22 (1.022) | 49% |
| Perpustakaan B (kecil) | 100 | 200 | /23 (510) | 39% |
| Asrama A | 150 | 300 | /23 (510) | 59% |
| Asrama B putra | 200 | 500 | /22 (1.022) | 49% |
| Asrama B putri | 200 | 500 | /22 (1.022) | 49% |
| Guest A | 150 | 150 | /24 (254) | 59% |
| Guest B | 250 | 250 | /23 (510) | 49% |
| Wi-Fi staf A | 150 | 300 | /23 (510) | 59% |
| Wi-Fi staf B | 120 | 240 | /23 (510) | 47% |

## Perpustakaan Kampus Tanjungpinang

Perpustakaan B memakai 100 pengguna aktif x 2 perangkat = 200 alamat. Subnet /23 punya 510 alamat, jadi terpakai sekitar 39%. Angka ini dipakai karena perpustakaan B kecil dan menyatu dengan gedung rektorat (brief bagian 6 dan R-B5). Kalau pengguna aktif lebih dari 175, pemakaian melewati 70% dan subnet perlu /22.

## Kenapa asrama B dipecah dua

Kampus Batam: 150 penghuni x 2 perangkat = 300 alamat. Satu /23 punya 510 alamat, terpakai sekitar 59%.

Kampus Tanjungpinang: 400 penghuni x 2,5 perangkat = 1.000 alamat. Satu /22 hanya punya 1.022 alamat, jadi hampir penuh, sekitar 98%. Karena itu asrama B dipecah menjadi dua gedung, putra dan putri. Tiap gedung sekitar 200 penghuni x 2,5 = 500 alamat di /22, terpakai sekitar 49%.

## Lease DHCP

| Jenis perangkat | Lease | Alasan |
|---|---|---|
| Wi-Fi mahasiswa | 2 jam | HP yang sudah pergi cepat mengembalikan alamat |
| Wi-Fi asrama | 2 jam | Sama, karena penghuni sering berpindah |
| Wi-Fi staf | 8 jam | Perangkat staf biasanya dipakai sepanjang hari kerja |
| Kabel | 1 hari | Perangkat kabel jarang berpindah |
| Guest B | 1 jam | Tamu acara datang dan pergi cepat |

## Jumlah AP dan kapasitas WLC

Aturan praktis: 50 perangkat per AP. Batam butuh sekitar 56 AP, Tanjungpinang sekitar 72 AP. Rincian per gedung ada di `04-wireless.md`.

Cisco WLC 3504 mendukung kira-kira 150 AP dan 3.000 klien. Angka ini harus dicek di datasheet Cisco sebelum dikutip di laporan.

| Kampus | Klien puncak siang | Kapasitas WLC | Pemakaian | Catatan |
|---|---:|---:|---:|---|
| Batam | 2.400 + 300 + 150 = 2.850 | 3.000 | 95% | Hampir penuh; perlu WLC HA atau model lebih besar |
| Tanjungpinang | 2.000 + 240 + 250 = 2.490 | 3.000 | 83% | Masih cukup dengan satu WLC |

Puncak asrama terjadi malam hari, jadi tidak ditambahkan ke angka siang. Malam hari klien yang aktif jauh lebih sedikit karena sebagian besar mahasiswa dan staf sudah pulang.

## Bandwidth

Kebutuhan dihitung dari 2,5 Mbps per pengguna aktif. Batam membutuhkan sekitar 3 Gbps, tetapi hanya disediakan 2 Gbps utama + 1 Gbps cadangan. Tanjungpinang membutuhkan sekitar 2,5 Gbps, tetapi hanya disediakan 1 Gbps.

Karena itu pemakaian harus diatur. Guest dan asrama diberi rate limit di WLC. Ini hanya desain, tidak disimulasikan di Packet Tracer.

## Uplink

Satu gedung fakultas contoh: 4 switch x 24 port x 1 Gbps = 96 Gbps kapasitas port. Uplink 2 x 10 Gbps = 20 Gbps. Rasio 4,8:1. Pedoman umum Cisco untuk access ke distribution adalah maksimal 20:1, jadi aman.

## Nyata vs Packet Tracer

| Hal | Dunia nyata | Packet Tracer |
|---|---|---|
| Jumlah klien | Ribuan per kampus | 1–2 klien contoh per VLAN |
| Jumlah AP | 56 di A, 72 di B | 15 AP terpasang [VERIFY live] (1 per gedung, 2 di asrama B) |
| Switch per gedung | Beberapa switch bertumpuk | 1 switch mewakili 1 gedung |
| PoE | Switch PoE memberi daya AP | 2960-24TT tidak PoE; AP diberi daya terpisah |
| WLC HA | Dua WLC atau model lebih besar | Satu WLC, HA tidak disimulasikan |
| Rate limit | Diterapkan di WLC | Tidak disimulasikan |
| Fiber, lantai, IDF | Ada | Tidak ada |

**Aturan AP:** 128 AP (56 Kampus Batam + 72 Kampus Tanjungpinang) = kapasitas desain dan jumlah port AP terkonfigurasi. AP yang benar-benar terpasang di Packet Tracer = 15 [VERIFY live] (1 per gedung, 2 di asrama B).
| Kapasitas | Diukur dengan trafik nyata | Dihitung dengan tabel dan rumus |

Kapasitas 1.000+ pengguna dibuktikan lewat perhitungan IP, AP, bandwidth, dan rasio uplink. Packet Tracer dipakai untuk membuktikan logikanya benar pada klien contoh.

## Keputusan desain

**Apa:** Wi-Fi mahasiswa memakai /22 per gedung.
**Kenapa:** satu gedung bisa punya 500 perangkat bersamaan; /23 hanya muat 510 dan hampir penuh.
**Risikonya:** pemakaian alamat lebih boros, tetapi sisa ruang dibutuhkan untuk puncak dan pertumbuhan.

**Apa:** asrama B dipecah menjadi dua VLAN /22.
**Kenapa:** 400 penghuni x 2,5 perangkat hampir memenuhi satu /22.
**Risikonya:** dua subnet harus diatur di WLC dan diberi ACL yang sama.
