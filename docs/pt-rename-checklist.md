# Checklist Rename Packet Tracer — 3TIMA

**Status:** nama perangkat PT sudah di-rename dan hostname IOS sudah diubah untuk 70 dari 71 perangkat. `PC0` sengaja belum di-rename karena fungsinya belum diketahui. Kunci RSA sudah dibuat ulang di 22 perangkat IOS. GUI WLC, Services Server-PT, VLAN name, ACL name, dan pool DHCP di PT masih menunggu langkah manual di bawah. File `.pkt` harus disimpan manual dari Packet Tracer (`Ctrl+S`) karena MCP tidak menyediakan simpan file.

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

## 5. Server-PT (manual, GUI)

| Objek | Lama | Baru |
|---|---|---|
| Pool DHCP AP utama | `AP_POOL` | `AP-UTAMA-VLAN95` (di core, bukan Server-PT) |
| Pool DHCP AP cadangan | `MGMT_AP` | `AP-CADANGAN-VLAN99` (di core, bukan Server-PT) |
| Pool kabel fakultas | `FTIM`, `FTDS`, `FMPL`, `FBPI`, `FKP`, `FPP`, `FAPP`, `FKBM` | `KABEL-FTIM`, `KABEL-FTDS`, `KABEL-FMPL`, `KABEL-FBPI`, `KABEL-FKP`, `KABEL-FPP`, `KABEL-FAPP`, `KABEL-FKBM` |
| Pool administrasi/perpustakaan/siber | `ADMIN`, `LIBRARY`, `CYBER_LAB` | `KABEL-ADMINISTRASI`, `KABEL-PERPUSTAKAAN`, `LAB-SIBER` |
| Pool Wi-Fi | `guest-int`, `corp-int`, `mhs-f1`..`f4`, `pustaka`, `asrama-int`, `asrama-putra`, `asrama-putri` | `wifi-tamu`, `wifi-staf`, `wifi-mahasiswa-*`, `wifi-perpustakaan`, `wifi-asrama*` |
| DNS record | `portal.3tima.test`, `www.3tima.test`, `dns.3tima.test`, `www.internet.test` | **tidak berubah** |

## 6. Urutan Kerja Manual

1. Buka backup `3TIMA-REWORK.pkt.bak-20261210` (atau backup bertanggal).
2. Rename perangkat di kanvas sesuai tabel.
3. Buka CLI tiap perangkat IOS; jalankan `hostname`, lalu buat ulang RSA.
4. Ganti `description` interface agar memuat kepanjangan (lihat `docs/daftar-nama.md`).
5. Migrasi ACL dan pool sesuai `docs/cli-migration-naming.md`.
6. Ubah WLC: system name, interface, AP Group, SSID.
7. Ubah Server-PT: nama pool, record DNS tetap.
8. Simpan sebagai `3TIMA-REWORK.pkt` (file kerja) dan checkpoint `01-pemasangan-kabel.pkt` tetap.
9. Uji: DHCP client, ping gateway, ping Internet, SSH dari PC pengelola, SSH dari PC fakultas (ditolak), WLC GUI.
10. Catat hasil di `06-Troubleshooting/evidence` atau dokumen bukti.

## 7. Yang Tidak Bisa Diotomatisasi

| Bagian | Alasan |
|---|---|
| Simpan `.pkt` | MCP tidak menyediakan simpan file |
| GUI WLC | Tidak ada API GUI WLC di MCP |
| Server-PT DHCP/DNS | Tidak ada CLI Server-PT |
| Label kanvas/notes | Tidak diekspos MCP |
| Verifikasi end-to-end | Harus dijalankan manual setelah rename |
