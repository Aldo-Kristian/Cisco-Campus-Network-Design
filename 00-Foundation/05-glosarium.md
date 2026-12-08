# Glosarium

## Ringkasan
Glosarium ini menjelaskan istilah yang dipakai di dokumen lain. Istilah Inggris tetap dipakai karena sudah umum, tetapi artinya ditulis sederhana. Kalau ada istilah yang belum jelas, cari di sini sebelum membaca detail teknis.

| Istilah | Arti sederhana |
|---|---|
| ACL | Daftar izin dan tolak untuk trafik. seperti satpam yang memeriksa tujuan paket |
| Access port | Port switch yang melayani satu VLAN saja, biasanya untuk PC atau AP |
| AP | Access point, alat yang memancarkan Wi-Fi |
| AP group | Grup AP di WLC yang memakai SSID dan VLAN yang sama |
| Bandwidth | Lebar jalur Internet; makin besar, makin banyak data lewat |
| CAPWAP | Terowongan antara AP dan WLC untuk membawa trafik Wi-Fi |
| CBT | Computer-based test, ujian memakai komputer |
| DHCP | Layanan yang memberi alamat IP otomatis ke perangkat |
| DMZ | Area terpisah untuk server yang boleh diakses dari luar |
| EtherChannel | Beberapa kabel fisik digabung menjadi satu jalur logis |
| Fiber multimode | Kabel fiber untuk jarak pendek, sekitar 300 m |
| Fiber single-mode | Kabel fiber untuk jarak jauh, bisa sampai kilometer |
| Guest | Tamu yang hanya boleh memakai Internet |
| Helper address | Alamat server DHCP yang dituju saat klien di VLAN lain minta alamat |
| HSRP | Dua router atau switch berbagi satu alamat gateway; kalau satu mati, yang lain mengambil alih |
| IDF | Ruang kecil di gedung untuk switch dan kabel |
| Lease | Masa berlaku alamat IP yang diberikan DHCP |
| Local mode | Mode WLC di mana trafik klien lewat WLC |
| FlexConnect | Mode WLC di mana trafik klien keluar di switch setempat |
| MDF | Ruang utama untuk core dan perangkat pusat |
| Native VLAN | VLAN yang tidak diberi tag pada trunk |
| PAT | Banyak alamat privat memakai satu alamat publik untuk keluar Internet |
| PoE | Power over Ethernet, listrik lewat kabel jaringan |
| Rapid PVST+ | Protokol STP Cisco yang mencegah loop dan cepat beradaptasi |
| SVI | Interface virtual di switch Layer 3 yang menjadi gateway VLAN |
| SLAAC | Cara perangkat IPv6 membuat alamat sendiri dari iklan router |
| SPOF | Single point of failure, satu titik yang kalau gagal membuat layanan ikut gagal |
| SSID | Nama Wi-Fi yang terlihat di HP atau laptop |
| STP | Spanning Tree Protocol, mencegah loop di jaringan switch |
| Subnet | Pembagian alamat IP dalam satu blok |
| Trunk | Jalur yang membawa banyak VLAN sekaligus |
| VLAN | Kelompok jaringan logis yang terpisah, seperti ruangan berbeda di satu gedung |
| WLC | Wireless LAN Controller, pengatur semua AP |
| Wildcard mask | Kebalikan subnet mask, dipakai di ACL |

## Cara membaca subnet

`/24` berarti 256 alamat, sekitar 254 bisa dipakai.
`/23` berarti 512 alamat, sekitar 510 bisa dipakai.
`/22` berarti 1.024 alamat, sekitar 1.022 bisa dipakai.

Contoh: 500 perangkat di `/22` memakai sekitar 49% alamat. Di `/23`, 500 perangkat memakai hampir seluruh alamat, jadi tidak disarankan.

## Cara membaca status

- **Planned**: sudah dirancang dan ditulis, belum diuji di Packet Tracer.
- **Validated**: sudah diuji dan ada bukti output atau screenshot.
- **Limitasi**: perilaku yang tidak bisa dilakukan di Packet Tracer atau batas desain yang harus diketahui.

Status Planned bukan berarti gagal. Status ini jujur: rancangan siap, bukti belum ada.
