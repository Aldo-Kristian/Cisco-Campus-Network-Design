# Session Decisions — 2026-12-12

Dokumen ini merangkum keputusan dan status terakhir agar dokumentasi tidak saling bertentangan. Dokumen ini bukan pengganti CLI/playbook; jika ada konflik, urutannya: keputusan di dokumen ini → `docs/cli-migration-naming.md` → CLI/playbook.

## 1. Nama kanonik VLAN dan ACL

Nama VLAN kanonik mengikuti `03-Addressing/vlan-ip-plan.md`:

- Batam: `KABEL-FTIM`, `KABEL-FTDS`, `KABEL-FMPL`, `KABEL-FBPI`, `KABEL-ADMINISTRASI`, `KABEL-PERPUSTAKAAN`, `SERVER-INTERNAL`, `WIFI-TAMU`, `WIFI-STAF`, `MANAJEMEN-AP`, `MANAJEMEN-PERANGKAT`, `WIFI-MAHASISWA-FTIM/FTDS/FMPL/FBPI`, `WIFI-PERPUSTAKAAN`, `SERVER-DMZ`, `LAB-INDUSTRI`, `LAB-SIBER`, `WIFI-ASRAMA`, `TRANSIT-INTI`, `TIDAK-DIPAKAI`, `NATIVE-TRUNK`.
- Tanjungpinang: padanan gedung (`KABEL-FKP`, `KABEL-FPP`, `KABEL-FAPP`, `KABEL-FKBM`), `WIFI-MAHASISWA-FKP/FPP/FAPP/FKBM`, `STASIUN-LAUT`, `WIFI-ASRAMA-PUTRA`, `WIFI-ASRAMA-PUTRI`.

Nama ACL kanonik memakai tanda hubung, bukan underscore. Pemetaan lama → baru ada di `docs/cli-migration-naming.md`, contoh:

| Lama | Baru |
|---|---|
| `ACL_FACULTY_IN` | `ACL-FAKULTAS-MASUK` |
| `ACL_AP_IN` | `ACL-AP-MASUK` |
| `ACL_LAB_INDUSTRI_IN` | `ACL-LAB-INDUSTRI-MASUK` |
| `ACL_VTY_MGMT` | `ACL-AKSES-REMOTE-ADMIN` |
| `V6_CLIENT_IN` | `ACL-IPV6-KLIEN-MASUK` |

**Sumber rebuild IOS:** `04-Implementation/paste-package/`. Package ini memakai nama kanonik, permit HSRP, port AP **access VLAN 99**, dan DHCP client `WIFI-FLAT-VLAN99`; tidak ada pool AP karena AP static.

**Penting:** rename VLAN/ACL live 2026-12-12 sempat selesai, tetapi insiden power cycle mengembalikan sebagian running-config ke startup-config lama. Jangan mengklaim live sudah memakai nama kanonik tanpa cek ulang `show vlan brief` dan `show running-config | include ^ip access-list`.

## 2. HSRP, STP, Po1

Status live yang terverifikasi sebelum insiden power cycle:

- HSRP VLAN 95/110 Batam: `Batam-Core-1` Active, `Batam-Core-2` Standby.
- HSRP VLAN 95 Tanjungpinang: `Tanjungpinang-Core-1` Active, `Tanjungpinang-Core-2` Standby.
- STP VLAN 11: root `Batam-Core-1` dan `Tanjungpinang-Core-1`.
- STP VLAN 60: root `Batam-Core-2` dan `Tanjungpinang-Core-2`.
- Po1: `Po1(SU)`, LACP `channel-group 1 mode active`, member `Gi0/1(P) Gi0/2(P)`.

**Status Tj live 2026-12-12:** ditemukan STP root split pada VLAN 20/40/60. `Tanjungpinang-Core-1` dan `Tanjungpinang-Core-2` sama-sama mengaku root, `Po1` terblokir di salah satu core, dan HSRP sempat sama-sama Active/Speak. Ini bug RSTP PT 9.0.1 setelah Po1 dibangun ulang, bukan salah prioritas.

Perbaikan yang dimasukkan ke package:

- VLAN 999 ditambahkan ke root-primary `Core-1` dan root-secondary `Core-2` agar root guard tidak memblokir native VLAN.
- Core Tj di package sekarang **mulai PVST dan kembali ke Rapid PVST di akhir config**, jadi satu kali paste sudah memaksa RSTP menghitung ulang. `FINAL-STP-PVST.txt` + `FINAL-STP-RAPID.txt` hanya fallback untuk project lama.

Jangan klaim STP Tj stabil sebelum prosedur ini dijalankan dan `show spanning-tree vlan 20/40/60` menunjukkan root yang benar.

Akar HSRP 95/110 adalah ACL SVI yang memblokir HSRP hello. Permit yang wajib ada sebelum `deny ip any any`:

```text
permit udp any any eq 1985
permit ip any 224.0.0.0 0.0.0.255
```

## 3. Fallback wireless PT 9.0.1 — flat VLAN 99

Keputusan: **client wireless memakai flat VLAN 99**, bukan dynamic VLAN per gedung.

Alasan: WLC 3504 di PT 9.0.1 tidak meneruskan client wireless ke dynamic VLAN 11/21/31/41/61/80/90/150/151. AP bisa terlihat di WLC dan client bisa associate, tetapi client tidak mendapat DHCP dan tidak bisa ping gateway.

### Mengapa VLAN 99, bukan VLAN lain

1. WLC PT hanya bisa memakai management **untagged / `VLAN Identifier 0`**. Memaksa `VLAN Identifier 99` memunculkan error duplicate DHCP server.
2. Port WLC di switch dibuat **trunk native VLAN 99**, sehingga trafik untagged dari WLC masuk ke VLAN 99.
3. Client wireless tidak bisa dilewatkan ke dynamic VLAN per gedung. Yang berhasil hanya client yang berada di L2 yang sama dengan WLC, yaitu VLAN 99.
4. AP di VLAN 95 yang harus join ke WLC VLAN 99 juga gagal pada PT 9.0.1. Karena itu AP ikut dipindah ke VLAN 99 agar AP, WLC, dan client satu L2.
5. Konsekuensinya client memakai DHCP lokal `WIFI-FLAT-VLAN99` di Core-2. Tidak ada segmentasi client-vs-manajemen pada baseline PT; ini kompromi simulator, bukan desain produksi.

Konfigurasi fallback:

- WLC management: `VLAN Identifier 0` (untagged), IP `10.30.99.20` / `10.31.99.20`, gateway `10.30.99.1` / `10.31.99.1`, port 1. **WLC PT tidak bisa management VLAN 99; hanya untagged.**
- Switch port WLC: trunk, native VLAN 99.
- Semua WLAN: `General > Interface = management`.
- AP management PT baseline: **juga VLAN 99**, static IP + static controller. Ini yang membuat AP, WLC, dan client berada di L2 yang sama. Produksi tetap VLAN 95.
- Client DHCP: pool lokal `WIFI-FLAT-VLAN99` di Core-2, network `10.30.99.0/24` / `10.31.99.0/24`, gateway `.1`, DNS `10.30.70.10` / `10.31.70.10`.
- Pool AP (`AP-UTAMA-VLAN95`, `AP-CADANGAN-VLAN99`, `MGMT_AP`) tidak dipakai di baseline PT karena AP sudah static. Subnet VLAN 99 dipakai pool client `WIFI-FLAT-VLAN99`. Pool AP VLAN 95 tetap referensi produksi.

Hasil verifikasi Batam: laptop `Batam-Laptop-Mahasiswa` mendapat `10.30.99.116/24`, ping `10.30.99.1` dan `10.30.70.10` berhasil.

Tanjungpinang belum diverifikasi end-to-end; laptop Tj yang diuji sempat associate ke AP Batam dan mendapat IP Batam. Jangan klaim Tj wireless verified sebelum dicek di WLC Tj.

Desain produksi tetap VLAN per gedung. Flat VLAN 99 hanya baseline PT. Karena client dan perangkat manajemen berada di VLAN yang sama, baseline PT tidak memisahkan trafik client dari perangkat; jangan klaim segmentasi produksi.

### Static IP AP management PT baseline (VLAN 99)

Mask `255.255.255.0`; gateway `10.30.99.1` / `10.31.99.1`; controller `10.30.99.20` / `10.31.99.20`.

| Batam AP | IP |
|---|---|
| `Batam-AP-FTIM-1` | `10.30.99.101` |
| `Batam-AP-FTDS-1` | `10.30.99.102` |
| `Batam-AP-FMPL-1` | `10.30.99.103` |
| `Batam-AP-FBPI-1` | `10.30.99.104` |
| `Batam-AP-Rektorat-IT-1` | `10.30.99.105` |
| `Batam-AP-Perpustakaan-1` | `10.30.99.106` |
| `Batam-AP-Asrama-1` | `10.30.99.107` |

| Tanjungpinang AP | IP |
|---|---|
| `Tanjungpinang-AP-FKP-1` | `10.31.99.101` |
| `Tanjungpinang-AP-FPP-1` | `10.31.99.102` |
| `Tanjungpinang-AP-FAPP-1` | `10.31.99.103` |
| `Tanjungpinang-AP-FKBM-1` | `10.31.99.104` |
| `Tanjungpinang-AP-Rektorat-IT-1` | `10.31.99.105` |
| `Tanjungpinang-AP-Asrama-Putra-1` | `10.31.99.106` |
| `Tanjungpinang-AP-Asrama-Putri-1` | `10.31.99.107` |
| `Tanjungpinang-AP-Stasiun-Laut-1` | `10.31.99.108` |

PT baseline memakai AP management VLAN 99 dengan `10.30.99.101-107` / `10.31.99.101-108`, gateway `.99.1`, dan port AP access VLAN 99. Produksi tetap memakai AP management VLAN 95.

## 4. Error “Duplicate IP Address” di management WLC

Saat mengubah `management` VLAN Identifier ke 99, WLC PT menampilkan:

> Duplicate IP Address! Primary and secondary DHCP servers have the same IP Address

Primary/Secondary DHCP memang kosong; error ini bug validasi PT karena field Secondary tidak bisa dipakai pada management interface. Jangan dipaksa. Gunakan `VLAN Identifier 0/untagged` dengan switch native VLAN 99, atau buat dynamic interface `flat99` jika perlu angka 99.

## 5. Insiden power cycle

Power cycle di PT = reboot/reload. Device membaca **startup-config**, bukan running-config yang belum disimpan.

Akibat insiden 2026-12-12:

- WLC Batam/Tj kembali ke default `192.168.1.1/28`.
- Nama VLAN/ACL di core kembali ke nama lama.
- AP kehilangan IP/static config; beberapa AP kembali tanpa IP.
- Test laptop (15 unit) tidak ada di backup 75-device; backup terakhir yang dipakai hanya 75 device/101 link.

Aturan wajib sebelum power cycle/reload:

1. Di setiap IOS device: `write memory` (atau `copy running-config startup-config`).
2. Di WLC: pastikan konfigurasi interface/WLAN sudah diterapkan; simpan project.
3. Simpan project PT.
4. Verifikasi `show startup-config` / buka ulang project sebelum power cycle.

File recovery:

- `08-Packet-Tracer/3TIMA-REWORK-before-rename-20261212.pkt` — backup 75 device, WLC config lengkap `10.30.99.20`/`10.31.99.20`.
- `08-Packet-Tracer/3TIMA-REWORK-damaged-powercycle-20261212.pkt` — snapshot setelah insiden.
- `08-Packet-Tracer/3TIMA-REWORK-recovered-20261212.pkt` — hasil buka backup dan simpan ulang.

Status recovery saat dokumen ini dibuat: WLC config berhasil dipulihkan dari backup; core masih memakai nama VLAN/ACL lama; AP static IP perlu diisi ulang; test laptop perlu ditambahkan lagi. Jangan mengklaim rename/fallback live selesai sampai diverifikasi ulang.

## 6. Pending

- Reapply rename VLAN/ACL ke project recovery, lalu `write memory`.
- Isi static IP semua AP dan controller.
- Verifikasi Tj wireless end-to-end.
- Verifikasi ulang HSRP/STP/Po1 setelah recovery.
- Update test matrix dan final report jika status berubah.
