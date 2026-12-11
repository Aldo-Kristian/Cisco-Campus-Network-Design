# Checklist Rename Packet Tracer — 3TIMA

**Status:** rename perangkat PT dan hostname IOS selesai untuk 70 dari 71 perangkat; `PC0` diabaikan sesuai keputusan pemilik. Kunci RSA selesai di 22 perangkat IOS. File `3TIMA-REWORK.pkt` sudah disimpan lewat `pt_save_project`. Layout kanvas dan 24 note selesai; rectangle digambar manual. Pool DHCP Server-PT sudah diganti ke nama baru (10 pool). VLAN name, ACL name, pool AP di core, SSID/AP Group/WLC interface **tidak diubah** sesuai keputusan pemilik untuk tidak memakai CLI atau migrasi GUI WLC.

**Prinsip:** satu perangkat, satu nama. Hostname IOS harus sama dengan nama perangkat di kanvas.

## 1. Perangkat IOS (22)

| No | Nama lama di PT | Nama baru | Hostname command | Catatan |
|---:|---|---|---|---|
| 1 | `CORE-SW1` | `Batam-Core-1` | `hostname Batam-Core-1` | Buat ulang RSA setelah hostname |
| 2 | `CORE-SW2` | `Batam-Core-2` | `hostname Batam-Core-2` | Buat ulang RSA |
| 3 | `EDGE-R1` | `Batam-Edge` | `hostname Batam-Edge` | Buat ulang RSA |
| 4 | `ISP-R1` | `Batam-ISP` | `hostname Batam-ISP` | Buat ulang RSA |
| 5 | `ACC-F1` | `Batam-Access-FTIM` | `hostname Batam-Access-FTIM` | Buat ulang RSA |
| 6 | `ACC-F2` | `Batam-Access-FTDS` | `hostname Batam-Access-FTDS` | Buat ulang RSA |
| 7 | `ACC-F3` | `Batam-Access-FMPL` | `hostname Batam-Access-FMPL` | Buat ulang RSA |
| 8 | `ACC-F4` | `Batam-Access-FBPI` | `hostname Batam-Access-FBPI` | Buat ulang RSA |
| 9 | `ACC-SHARED` | `Batam-Access-Rektorat-IT` | `hostname Batam-Access-Rektorat-IT` | Buat ulang RSA |
| 10 | `ACC-LIB` | `Batam-Access-Perpustakaan` | `hostname Batam-Access-Perpustakaan` | Buat ulang RSA |
| 11 | `ACC-ASRAMA` | `Batam-Access-Asrama` | `hostname Batam-Access-Asrama` | Buat ulang RSA |
| 12 | `CORE-SW1-B` | `Tanjungpinang-Core-1` | `hostname Tanjungpinang-Core-1` | Buat ulang RSA |
| 13 | `CORE-SW2-B` | `Tanjungpinang-Core-2` | `hostname Tanjungpinang-Core-2` | Buat ulang RSA |
| 14 | `EDGE-R1-B` | `Tanjungpinang-Edge` | `hostname Tanjungpinang-Edge` | Buat ulang RSA |
| 15 | `ISP-R1-B` | `Tanjungpinang-ISP` | `hostname Tanjungpinang-ISP` | Buat ulang RSA |
| 16 | `ACC-F1-B` | `Tanjungpinang-Access-FKP` | `hostname Tanjungpinang-Access-FKP` | Buat ulang RSA |
| 17 | `ACC-F2-B` | `Tanjungpinang-Access-FPP` | `hostname Tanjungpinang-Access-FPP` | Buat ulang RSA |
| 18 | `ACC-F3-B` | `Tanjungpinang-Access-FAPP` | `hostname Tanjungpinang-Access-FAPP` | Buat ulang RSA |
| 19 | `ACC-F4-B` | `Tanjungpinang-Access-FKBM` | `hostname Tanjungpinang-Access-FKBM` | Buat ulang RSA |
| 20 | `ACC-SHARED-B` | `Tanjungpinang-Access-Rektorat-IT` | `hostname Tanjungpinang-Access-Rektorat-IT` | Buat ulang RSA |
| 21 | `ACC-ASRAMA-B` | `Tanjungpinang-Access-Asrama` | `hostname Tanjungpinang-Access-Asrama` | Buat ulang RSA |
| 22 | `ACC-LAUT-B` | `Tanjungpinang-Access-Stasiun-Laut` | `hostname Tanjungpinang-Access-Stasiun-Laut` | Buat ulang RSA |

**Perintah kunci RSA (Packet Tracer):**
```text
crypto key generate rsa general-keys modulus 1024
ip ssh version 2
```

## 2. Access Point (15)

| Nama lama | Nama baru |
|---|---|
| `AP-F1` | `Batam-AP-FTIM-1` |
| `AP-F2` | `Batam-AP-FTDS-1` |
| `AP-F3` | `Batam-AP-FMPL-1` |
| `AP-F4` | `Batam-AP-FBPI-1` |
| `AP-SHARED` | `Batam-AP-Rektorat-IT-1` |
| `AP-LIB` | `Batam-AP-Perpustakaan-1` |
| `AP-ASRAMA` | `Batam-AP-Asrama-1` |
| `AP-F1-B` | `Tanjungpinang-AP-FKP-1` |
| `AP-F2-B` | `Tanjungpinang-AP-FPP-1` |
| `AP-F3-B` | `Tanjungpinang-AP-FAPP-1` |
| `AP-F4-B` | `Tanjungpinang-AP-FKBM-1` |
| `AP-SHARED-B` | `Tanjungpinang-AP-Rektorat-IT-1` |
| `AP-ASRAMA-B1` | `Tanjungpinang-AP-Asrama-Putra-1` |
| `AP-ASRAMA-B2` | `Tanjungpinang-AP-Asrama-Putri-1` |
| `AP-LAUT-B` | `Tanjungpinang-AP-Stasiun-Laut-1` |

## 3. Server, PC, Laptop, Sensor

| Nama lama | Nama baru | Catatan |
|---|---|---|
| `DHCP-DNS-SRV` | `Batam-Server-DHCP-DNS` | Server-PT |
| `DHCP-DNS-SRV-B` | `Tanjungpinang-Server-DHCP-DNS` | Server-PT |
| `WEB-SRV` | `Batam-Server-Web-Portal` | Server-PT |
| `WEB-SRV-B` | `Tanjungpinang-Server-Web-Portal` | Server-PT |
| `DMZ-SRV` | `Batam-Server-Portal-Riset-DMZ` | Server-PT |
| `INET-SRV` | `Internet-Simulasi` | Server-PT; bukan milik kampus |
| `PC-F1` | `Batam-PC-FTIM` | PC-PT |
| `PC-F2` | `Batam-PC-FTDS` | PC-PT |
| `PC-F3` | `Batam-PC-FMPL` | PC-PT |
| `PC-F4` | `Batam-PC-FBPI` | PC-PT |
| `PC-ADMIN` | `Batam-PC-Administrasi-Kampus` | PC-PT |
| `PC-MGMT` | `Batam-PC-Pengelola-Jaringan` | PC-PT |
| `PC-LIB` | `Batam-PC-Perpustakaan` | PC-PT |
| `PC-CYBER` | `Batam-PC-Lab-Siber` | PC-PT |
| `PC-PLC` | `Batam-PLC-Lab-Industri` | PC-PT |
| `PC-F1-B` | `Tanjungpinang-PC-FKP` | PC-PT |
| `PC-F2-B` | `Tanjungpinang-PC-FPP` | PC-PT |
| `PC-F3-B` | `Tanjungpinang-PC-FAPP` | PC-PT |
| `PC-F4-B` | `Tanjungpinang-PC-FKBM` | PC-PT |
| `PC-ADMIN-B` | `Tanjungpinang-PC-Administrasi-Kampus` | PC-PT |
| `PC-MGMT-B` | `Tanjungpinang-PC-Pengelola-Jaringan` | PC-PT |
| `PC-LIB-B` | `Tanjungpinang-PC-Perpustakaan` | PC-PT |
| `PC-SENSOR-B` | `Tanjungpinang-Sensor-Stasiun-Laut` | PC-PT |
| `LAP-CORP` | `Batam-Laptop-Staf` | Laptop-PT |
| `LAP-GUEST` | `Batam-Laptop-Tamu` | Laptop-PT |
| `LAP-ASRAMA` | `Batam-Laptop-Asrama` | Laptop-PT |
| `LAP-MHS` | `Batam-Laptop-Mahasiswa` | Laptop-PT; perangkat uji |
| `LAP-CORP-B` | `Tanjungpinang-Laptop-Staf` | Laptop-PT |
| `LAP-GUEST-B` | `Tanjungpinang-Laptop-Tamu` | Laptop-PT |
| `LAP-ASRAMA-B` | `Tanjungpinang-Laptop-Asrama` | Laptop-PT |
| `LAP-MHS-B` | `Tanjungpinang-Laptop-Mahasiswa` | Laptop-PT; perangkat uji |
| `PC0` | **perlu konfirmasi** | Terhubung ke WLC G2; tidak ada dokumen |

## 4. WLC (manual, GUI)

| Objek | Lama | Baru |
|---|---|---|
| Nama sistem WLC Batam | `WLC-A` / `WLC` | `Batam-WLC` |
| Nama sistem WLC Tanjungpinang | `WLC-B` | `Tanjungpinang-WLC` |
| Interface WLC Batam | `mhs-f1`..`f4`, `pustaka`, `corp-int`, `guest-int`, `asrama-int` | `wifi-mahasiswa-ftim`..`fbpi`, `wifi-perpustakaan`, `wifi-staf`, `wifi-tamu`, `wifi-asrama` |
| Interface WLC Tanjungpinang | `mhs-f1`..`f4`, `pustaka`, `corp-int`, `guest-int`, `asrama-putra`, `asrama-putri` | `wifi-mahasiswa-fkp`..`fkbm`, `wifi-perpustakaan`, `wifi-staf`, `wifi-tamu`, `wifi-asrama-putra`, `wifi-asrama-putri` |
| AP Group Batam | `AG-F1`..`F4`, `AG-LIB`, `AG-SHARED`, `AG-ASRAMA` | `grup-ap-ftim`..`fbpi`, `grup-ap-perpustakaan`, `grup-ap-rektorat-it`, `grup-ap-asrama` |
| AP Group Tanjungpinang | `AG-F1`..`F4`, `AG-LIB`, `AG-SHARED`, `AG-LAUT`, `AG-ASRAMA-PUTRA`, `AG-ASRAMA-PUTRI` | `grup-ap-fkp`..`fkbm`, `grup-ap-perpustakaan`, `grup-ap-rektorat-it`, `grup-ap-stasiun-laut`, `grup-ap-asrama-putra`, `grup-ap-asrama-putri` |
| SSID Batam | `Kampus-Mahasiswa`, `Kampus-Staf`, `Kampus-Tamu`, `Kampus-Asrama`, `3TIMA-Corporate`, `3TIMA-Guest` | `Batam-Mahasiswa`, `Batam-Staf`, `Batam-Tamu`, `Batam-Asrama` |
| SSID Tanjungpinang | `Kampus-Mahasiswa`, `Kampus-Staf`, `Kampus-Tamu`, `Kampus-Asrama` | `Tanjungpinang-Mahasiswa`, `Tanjungpinang-Staf`, `Tanjungpinang-Tamu`, `Tanjungpinang-Asrama` |

**Catatan:** `default-group` tetap. `management` dan `virtual` tetap.

## 5. Server-PT (pool DHCP)

| Objek | Lama | Baru | Status |
|---|---|---|---|
| Pool DHCP Server-PT Batam | `FTIM`, `FTDS`, `FMPL`, `FBPI`, `ADMIN`, `LIBRARY`, `GUEST`, `WLAN_CORP`, `CYBER_LAB` | `KABEL-FTIM`, `KABEL-FTDS`, `KABEL-FMPL`, `KABEL-FBPI`, `KABEL-ADMINISTRASI`, `KABEL-PERPUSTAKAAN`, `WIFI-TAMU`, `WIFI-STAF`, `LAB-SIBER` | **Selesai** (9 pool) |
| Pool DHCP Server-PT Tanjungpinang | `FKP` | `KABEL-FKP` | **Selesai** (1 pool) |
| Pool bawaan | `serverPool` | `serverPool` | Tidak dipakai |
| Pool DHCP AP utama | `AP_POOL` | `AP-UTAMA-VLAN95` (di core) | Tidak diubah; butuh CLI |
| Pool DHCP AP cadangan | `MGMT_AP` | `AP-CADANGAN-VLAN99` (di core) | Obsolete 2026-12-12; baseline PT memakai `WIFI-FLAT-VLAN99` |
| Pool Wi-Fi WLC | `guest-int`, `corp-int`, `mhs-f1`..`f4`, `pustaka`, `asrama-int`, `asrama-putra`, `asrama-putri` | `wifi-tamu`, `wifi-staf`, `wifi-mahasiswa-*`, `wifi-perpustakaan`, `wifi-asrama*` | Tidak diubah; GUI WLC |
| DNS record | `portal.3tima.test`, `www.3tima.test`, `dns.3tima.test`, `www.internet.test` | **tidak berubah** | Sesuai aturan |

**Verifikasi pool:** `network`, `start`, `gateway`, `dns`, dan `max_users` kesepuluh pool di atas identik dengan nilai sebelum rename. Perubahan hanya pada nama pool.

## 6. Status Pekerjaan

| Langkah | Status | Catatan |
|---|---|---|
| Rename perangkat di kanvas | **Selesai 70/71** | `PC0` diabaikan sesuai keputusan pemilik |
| `hostname` IOS | **Selesai 22/22** | Sama dengan nama perangkat |
| RSA key | **Selesai 22/22** | `crypto key generate rsa general-keys modulus 1024` |
| `description` interface | Tidak dijalankan | Membutuhkan CLI |
| VLAN name | Tidak dijalankan | Membutuhkan CLI; keputusan pemilik |
| ACL name + binding | Tidak dijalankan | Butuh buat ACL baru, pasang, hapus lama; keputusan pemilik |
| Pool DHCP Server-PT | **Selesai 10 pool** | Lihat bagian 5 |
| Pool DHCP AP di core | Tidak dijalankan | Butuh CLI |
| WLC: system name, interface, AP Group, SSID | Tidak dijalankan | GUI WLC; keputusan pemilik |
| Simpan file kerja | **Selesai** | `08-Packet-Tracer/3TIMA-REWORK.pkt` lewat `pt_save_project` |
| Layout kanvas + note | **Selesai** | Lihat `docs/pt-layout-map.md` |
| Rectangle gedung/kampus | **Manual** | Spesifikasi di `docs/pt-layout-map.md` |
| Uji DHCP/ping/SSH/WLC | Belum | Dijalankan setelah rectangle selesai |

**Backup:** `3TIMA-REWORK.pkt.bak-20261210` (sebelum rename) dan `3TIMA-REWORK.pkt.bak-20261210-1605` (sebelum layout) berada di luar repo.

## 7. Kapabilitas dan Batas MCP

| Bagian | Status |
|---|---|
| Rename perangkat | Bisa; selesai 70/71 |
| `hostname` IOS + RSA | Bisa via `pt_cli`; selesai 22/22 |
| Posisi perangkat | Bisa via `pt_move_device`; selesai 71 |
| Note kanvas | Bisa via `pt_add_note`; selesai 24 note |
| Simpan `.pkt` | Bisa via `pt_save_project`; selesai |
| Pool DHCP Server-PT | Bisa via `pt_server_dhcp`; selesai 10 pool |
| Rectangle | **Tidak bisa**; API PT tidak menyediakan drawing tool yang andal |
| GUI WLC (SSID/AP Group/interface) | **Tidak bisa** via MCP; manual |
| VLAN/ACL | Bisa via `pt_cli`, tetapi **tidak dijalankan** sesuai keputusan pemilik |
| Uji end-to-end | Belum; butuh GUI dan verifikasi manual |

## 8. Layout Kanvas

Posisi 71 perangkat, daftar 24 note, dan spesifikasi 23 rectangle ada di `docs/pt-layout-map.md`.

| Item | Hasil |
|---|---|
| Dua blok kampus | Batam kiri, Tanjungpinang kanan |
| Alur vertikal | WAN → ISP → Edge → Core → Access → AP/PC → layanan |
| Gedung per kolom | 7 kolom per kampus |
| Note gedung + VLAN + kepanjangan fakultas | Terpasang di legenda kampus |
| Device label | Disembunyikan agar tidak bertumpuk |
| Rectangle | Menunggu digambar manual |
