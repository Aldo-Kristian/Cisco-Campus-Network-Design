# Master Evidence Index - FLT-01 sampai FLT-06

Baseline "before" tidak ada di folder ini; baseline milik instruktur ada di `_instructor/baseline/`. Semua file di bawah adalah PNG yang diambil siswa mengikuti tutorial worksheet.

| ID | Fault | Step | Stage | Device | Deskripsi | Status |
|---|---|---:|---|---|---|---|
| `EV-FLT-01-01-symptom-Batam-PC-FTIM-ipconfig-all.png` | FLT-01 | 1 | 01-symptom | Batam-PC-FTIM | IP configuration dan ping awal | [ ] |
| `EV-FLT-01-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png` | FLT-01 | 2 | 02-diagnosis | Batam-Access-FTIM | Status port access dan uplink | [ ] |
| `EV-FLT-01-03-diagnosis-Batam-Access-FTIM-show-interfaces-trunk.png` | FLT-01 | 3 | 02-diagnosis | Batam-Access-FTIM | Allowed VLAN hanya 20 pada kedua trunk | [ ] |
| `EV-FLT-01-04-diagnosis-Batam-Core-1-show-ip-interface-brief.png` | FLT-01 | 4 | 02-diagnosis | Batam-Core-1 | SVI Vlan10 dan interface routed normal | [ ] |
| `EV-FLT-01-05-diagnosis-Batam-Core-1-show-cdp-neighbors.png` | FLT-01 | 5 | 02-diagnosis | Batam-Core-1 | CDP neighbor Batam-Access-FTIM pada F0/1 | [ ] |
| `EV-FLT-01-06-fix-Batam-Access-FTIM-show-interfaces-trunk.png` | FLT-01 | 6 | 03-fix | Batam-Access-FTIM | Command fix dan trunk setelah perbaikan | [ ] |
| `EV-FLT-01-07-after-Batam-Access-FTIM-show-interfaces-trunk.png` | FLT-01 | 7 | 04-after | Batam-Access-FTIM | Verifikasi allowed VLAN 10,95,99,110 | [ ] |
| `EV-FLT-01-08-after-Batam-PC-FTIM-ping-gateway.png` | FLT-01 | 8 | 04-after | Batam-PC-FTIM | Ping gateway dan Batam-Server-Web-Portal berhasil | [ ] |
| `EV-FLT-02-01-symptom-Batam-PC-FTIM-ping-internet.png` | FLT-02 | 1 | 01-symptom | Batam-PC-FTIM | Internal berhasil, Internet gagal | [ ] |
| `EV-FLT-02-02-diagnosis-Batam-Core-1-show-ip-interface-brief.png` | FLT-02 | 2 | 02-diagnosis | Batam-Core-1 | Vlan10, F0/24, Vlan100 up | [ ] |
| `EV-FLT-02-03-diagnosis-Batam-Core-1-show-etherchannel-summary.png` | FLT-02 | 3 | 02-diagnosis | Batam-Core-1 | Po1 SU dan member P | [ ] |
| `EV-FLT-02-04-diagnosis-Batam-Core-1-show-ip-route.png` | FLT-02 | 4 | 02-diagnosis | Batam-Core-1 | Tidak ada default route `S*` | [ ] |
| `EV-FLT-02-05-diagnosis-Batam-Edge-show-ip-route.png` | FLT-02 | 5 | 02-diagnosis | Batam-Edge | Default ISP dan return route | [ ] |
| `EV-FLT-02-06-fix-Batam-Core-1-show-ip-route.png` | FLT-02 | 6 | 03-fix | Batam-Core-1 | Command fix dan default route | [ ] |
| `EV-FLT-02-07-after-Batam-Core-1-show-ip-route.png` | FLT-02 | 7 | 04-after | Batam-Core-1 | Default route utama setelah fix | [ ] |
| `EV-FLT-02-08-after-Batam-Edge-show-ip-nat-translations.png` | FLT-02 | 7 | 04-after | Batam-Edge | Translasi NAT setelah fix | [ ] |
| `EV-FLT-02-09-after-Batam-PC-FTIM-ping-internet.png` | FLT-02 | 8 | 04-after | Batam-PC-FTIM | Ping internal dan Internet berhasil | [ ] |
| `EV-FLT-03-01-symptom-Batam-PC-FTIM-ipconfig-all.png` | FLT-03 | 1 | 01-symptom | Batam-PC-FTIM | Tidak ada lease, alamat 169.254.x.x | [ ] |
| `EV-FLT-03-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png` | FLT-03 | 2 | 02-diagnosis | Batam-Access-FTIM | F0/11 VLAN10 up | [ ] |
| `EV-FLT-03-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png` | FLT-03 | 3 | 02-diagnosis | Batam-Access-FTIM | VLAN10 aktif dan F0/11 terdaftar | [ ] |
| `EV-FLT-03-04-diagnosis-Batam-Core-1-show-ip-interface-vlan10.png` | FLT-03 | 4 | 02-diagnosis | Batam-Core-1 | Vlan10 tanpa helper address | [ ] |
| `EV-FLT-03-05-diagnosis-Batam-Core-2-show-ip-interface-vlan10.png` | FLT-03 | 5 | 02-diagnosis | Batam-Core-2 | Vlan10 tanpa helper address | [ ] |
| `EV-FLT-03-06-diagnosis-Batam-Server-DHCP-DNS-dhcp-scope.png` | FLT-03 | 6 | 02-diagnosis | Batam-Server-DHCP-DNS | Scope DHCP VLAN10 normal | [ ] |
| `EV-FLT-03-07-fix-Batam-Core-1-show-ip-interface-vlan10.png` | FLT-03 | 7 | 03-fix | Batam-Core-1 | Command fix dan helper SW1 | [ ] |
| `EV-FLT-03-08-fix-Batam-Core-2-show-ip-interface-vlan10.png` | FLT-03 | 7 | 03-fix | Batam-Core-2 | Command fix dan helper SW2 | [ ] |
| `EV-FLT-03-09-after-Batam-PC-FTIM-ipconfig-all.png` | FLT-03 | 8 | 04-after | Batam-PC-FTIM | Lease VLAN10 dan ping berhasil | [ ] |
| `EV-FLT-04-01-symptom-Batam-PC-FTIM-ipconfig-all.png` | FLT-04 | 1 | 01-symptom | Batam-PC-FTIM | IPv4 normal, IPv6 hanya link-local | [ ] |
| `EV-FLT-04-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png` | FLT-04 | 2 | 02-diagnosis | Batam-Access-FTIM | F0/11 VLAN10 up | [ ] |
| `EV-FLT-04-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png` | FLT-04 | 3 | 02-diagnosis | Batam-Access-FTIM | VLAN10 aktif dan F0/11 | [ ] |
| `EV-FLT-04-04-diagnosis-Batam-Core-1-show-ipv6-interface-brief.png` | FLT-04 | 4 | 02-diagnosis | Batam-Core-1 | Vlan10 tanpa alamat global IPv6 | [ ] |
| `EV-FLT-04-05-diagnosis-Batam-Core-1-show-ipv6-interface-vlan10.png` | FLT-04 | 5 | 02-diagnosis | Batam-Core-1 | RA tidak dikirim, ACL normal | [ ] |
| `EV-FLT-04-06-fix-Batam-Core-1-show-ipv6-interface-vlan10.png` | FLT-04 | 6 | 03-fix | Batam-Core-1 | Command fix dan alamat global | [ ] |
| `EV-FLT-04-07-after-Batam-Core-1-show-ipv6-interface-vlan10.png` | FLT-04 | 7 | 04-after | Batam-Core-1 | Alamat, RA, dan ACL setelah fix | [ ] |
| `EV-FLT-04-08-after-Batam-PC-FTIM-ping-ipv6-gateway.png` | FLT-04 | 8 | 04-after | Batam-PC-FTIM | SLAAC dan ping IPv6 berhasil | [ ] |
| `EV-FLT-05-01-symptom-Batam-PC-FTIM-ipconfig-ping-gateway.png` | FLT-05 | 1 | 01-symptom | Batam-PC-FTIM | Lease VLAN10 ada, ping gateway gagal | [ ] |
| `EV-FLT-05-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png` | FLT-05 | 2 | 02-diagnosis | Batam-Access-FTIM | F0/11 err-disabled, AP F0/1 VLAN95 up | [ ] |
| `EV-FLT-05-03-diagnosis-Batam-Access-FTIM-show-port-security-interface-fa0-11.png` | FLT-05 | 3 | 02-diagnosis | Batam-Access-FTIM | Secure-shutdown, violation count | [ ] |
| `EV-FLT-05-04-diagnosis-Batam-Access-FTIM-show-port-security-address.png` | FLT-05 | 4 | 02-diagnosis | Batam-Access-FTIM | Static MAC dead.beef.0001 | [ ] |
| `EV-FLT-05-05-diagnosis-Batam-Access-FTIM-show-port-security.png` | FLT-05 | 5 | 02-diagnosis | Batam-Access-FTIM | Hanya F0/11 violation | [ ] |
| `EV-FLT-05-06-fix-Batam-Access-FTIM-show-port-security-interface-fa0-11.png` | FLT-05 | 6 | 03-fix | Batam-Access-FTIM | Command fix dan Secure-up | [ ] |
| `EV-FLT-05-07-after-Batam-PC-FTIM-ping-gateway.png` | FLT-05 | 7 | 04-after | Batam-PC-FTIM | Ping gateway dan Batam-Server-Web-Portal berhasil | [ ] |
| `EV-FLT-05-08-after-Batam-Core-1-show-standby-brief.png` | FLT-05 | 8 | 04-after | Batam-Core-1 | HSRP normal (Bagian B) | [ ] |
| `EV-FLT-06-01-symptom-Batam-PC-FTIM-ping-internet.png` | FLT-06 | 1 | 01-symptom | Batam-PC-FTIM | Internal berhasil, Internet gagal | [ ] |
| `EV-FLT-06-02-diagnosis-Batam-Edge-show-ip-interface-brief.png` | FLT-06 | 2 | 02-diagnosis | Batam-Edge | G0/0, G0/1, G0/2 up | [ ] |
| `EV-FLT-06-03-diagnosis-Batam-Core-1-show-etherchannel-summary.png` | FLT-06 | 3 | 02-diagnosis | Batam-Core-1 | Po1 SU dan member P | [ ] |
| `EV-FLT-06-04-diagnosis-Batam-Core-1-show-ip-route.png` | FLT-06 | 4 | 02-diagnosis | Batam-Core-1 | Default route via 10.30.100.2 | [ ] |
| `EV-FLT-06-05-diagnosis-Batam-Edge-show-ip-route.png` | FLT-06 | 5 | 02-diagnosis | Batam-Edge | Default ISP, return route, ACL | [ ] |
| `EV-FLT-06-06-diagnosis-Batam-Edge-show-ip-nat-translations.png` | FLT-06 | 6 | 02-diagnosis | Batam-Edge | Tidak ada translasi PAT | [ ] |
| `EV-FLT-06-07-fix-Batam-Edge-show-ip-nat-translations.png` | FLT-06 | 7 | 03-fix | Batam-Edge | Command fix dan translasi | [ ] |
| `EV-FLT-06-08-after-Batam-PC-FTIM-ping-internet.png` | FLT-06 | 8 | 04-after | Batam-PC-FTIM | Ping Internet dan internal berhasil | [ ] |
| `EV-FLT-06-09-after-Batam-Edge-show-ip-nat-translations.png` | FLT-06 | 8 | 04-after | Batam-Edge | Translasi 10.30.x.x ke 203.0.113.2 | [ ] |

**Total: 51 evidence.**
