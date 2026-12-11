# PT Syntax Checklist - Packet Tracer 9.0.1

Dokumen ini hanya untuk instruktur. Tujuannya memisahkan **bukti sintaks/command**
dari **bukti layanan end-to-end**. Jangan menaikkan status test menjadi Verified
hanya karena sebuah command diterima.

- **Tanggal bukti live:** 2026-12-10 (sesi read-only pada PT 9.0.1).
- **Lingkup:** command yang dipakai di dokumen implementasi, verifikasi, dan
  troubleshooting. Tidak ada command baru yang dijalankan untuk tugas dokumentasi
  ini.
- **Arti status:**
  - **Accepted** - command diterima dan output dapat dipakai.
  - **Rejected** - command ditolak atau output tidak dapat dipakai.
  - **Syntax only** - command diterima, tetapi keadaan operasionalnya belum lulus.
  - **Untested** - belum ada bukti live; jangan diklaim.

## 1. Config commands

| Command | Status | Bukti / catatan |
|---|---|---|
| `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443` | Accepted | Diterima pada Batam-Edge; `show ip nat translations` menampilkan `tcp 203.0.113.2:443` -> `10.30.71.10:443`. Ini bukti sintaks, bukan bukti HTTPS dari Internet-Simulasi. |
| `ip nat inside source static` bentuk `interface` (port forwarding) | Rejected | PT 9.0.1 menolak bentuk `interface`; gunakan bentuk alamat global eksplisit. Jangan dipakai lagi (limitasi static NAT bentuk interface ditolak PT). |
| `ipv6 nd ra suppress` | Accepted | Diterima pada core 3560-24PS setelah SDM `dual-ipv4-and-ipv6`. |
| `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` | Accepted | Diterima pada SVI VLAN 10/20 di kedua core. VLAN 30-60 tetap Planned sampai diterapkan dan diuji. |
| `ip dhcp snooping` | Accepted | Diterima pada Batam-Access-FTIM (2960-24TT), termasuk `ip dhcp snooping vlan ...` dan `no ip dhcp snooping information option`. |
| `errdisable recovery cause bpduguard` | Rejected | `% Unrecognized command` pada 2960-24TT. |
| `errdisable recovery cause psecure-violation` | Rejected | `% Unrecognized command` pada 2960-24TT. |
| `errdisable recovery interval 300` | Rejected | `% Unrecognized command` pada 2960-24TT. |
| `channel-group 1 mode active` | Accepted | Diterima dan operational; live `Po1(SU)` dengan member `P` di kedua core. `show lacp neighbor` tidak didukung PT 9.0.1, jadi verifikasi memakai `show etherchannel summary`. |

## 2. Show / verification commands

| Command | Status | Bukti / catatan |
|---|---|---|
| `show ip nat translations` | Accepted | Menampilkan translasi PAT dan static NAT; dipakai sebagai bukti. |
| `show ip nat statistics` | Accepted | Diterima dan output dapat dipakai. Tidak perlu lagi ditandai `[VERIFY-PT]`. |
| `show ip dhcp snooping` | Accepted | Diterima pada Batam-Access-FTIM; output dapat dipakai. |
| `show etherchannel summary` | Accepted | Diterima; live baseline menampilkan `Po1(SU)` dan member `P` dengan LACP `mode active`. |
| `show etherchannel port-channel` | Untested | Wajib dipakai bersama `show etherchannel summary` pada verifikasi. Belum ada bukti live terpisah; jika ditolak, gunakan `show etherchannel summary` dan catat hasilnya. |
| `show etherchannel detail` | Rejected | Tidak didukung PT 9.0.1. Hanya boleh disebut sebagai command yang tidak didukung. |
| `show lacp neighbor` | Rejected | Tidak didukung PT 9.0.1. Hanya boleh disebut sebagai command yang tidak didukung. |
| `show lacp internal` | Rejected | Tidak didukung PT 9.0.1. Hanya boleh disebut sebagai command yang tidak didukung. |
| `show errdisable recovery` | Rejected | Output kosong/tidak dapat dipakai pada 2960-24TT. |
| `show spanning-tree inconsistentports` | Rejected | PT 9.0.1 menolak command ini; gunakan `show spanning-tree vlan <id>` dan `show spanning-tree interface Port-channel1`. |
| `show running-config \| section ...` | MCP limitation | `pt_run_show` menolak pipe `\|`. Ini batasan MCP, belum tentu batasan CLI PT. Jangan memakai pipe untuk evidence. |

## 3. End-to-end tests that remain Pending

| Test | Status | Catatan |
|---|---|---|
| HTTPS from Internet-Simulasi to `203.0.113.2` | Verified | Live PT 9.0.1: portal DMZ tampil dari Internet-Simulasi. Static NAT translation terlihat. |
| Po1 LACP operational (`Po1(SU)`, member `P`) | Verified | Live `Po1(SU)`/member `P` dengan `mode active` di kedua core; verifikasi memakai `show etherchannel summary` karena `show lacp neighbor` tidak didukung. |
| AP join VLAN 95 -> WLC VLAN 99 | Verified fallback | PT 9.0.1 tidak meneruskan client ke dynamic VLAN. Baseline PT: AP static VLAN 99, client DHCP `WIFI-FLAT-VLAN99`. |
| IPv6 SLAAC VLAN 30-60 | Pending | limitasi DHCPv6 tidak didukung/limitasi IPv6 ACL awalnya ditolak template desktop default. Command IPv6 sudah diterima, bukti klien belum ada. |

## 4. Aturan penulisan status

- Tulis **"terverifikasi live PT 9.0.1"** hanya untuk command yang benar-benar
  diterima dan output-nya dapat dipakai.
- Jangan menulis **Verified** atau **Complete** untuk test end-to-end yang belum
  punya screenshot/log.
- `show ip nat statistics`, `ipv6 nd ra suppress`, `ipv6 traffic-filter`, dan
  `ip dhcp snooping` tidak lagi memakai marker `[VERIFY-PT]`.
- Untuk command yang gagal, tulis command aslinya, pesan error, dan fallback yang
  dipakai. Jangan menebak dukungan berdasarkan IOS asli.
