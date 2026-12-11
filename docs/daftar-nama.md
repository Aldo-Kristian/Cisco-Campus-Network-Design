# Daftar Nama — Sumber Kebenaran Penamaan 3TIMA

**Status:** sumber kebenaran untuk refactor `refactor/naming`. Semua keputusan di sini final; laporan audit lama ada di `docs/naming-audit.md` dan tidak dipakai sebagai nama aktif.

**Prinsip:** `Kota-Peran-Lokasi`; istilah jaringan baku Inggris; tempat dan fungsi lokal Indonesia; kepanjangan wajib ada di dokumen dan di `description`.

**Nama proyek:** `3TIMA` dipertahankan. Kepanjangan: **3TIMA (nama proyek; kepanjangan belum diisi pemilik proyek)**.

---

## 1. Aturan dan Alasan

1. **Kota dulu.** Nama perangkat dimulai dengan `Batam-` atau `Tanjungpinang-`, supaya pembaca tahu lokasi tanpa membuka dokumen lain.
2. **Peran di tengah.** `Core`, `Edge`, `ISP`, `Access`, `AP`, `Server`, `PC`, `Laptop`, `Sensor`, `WLC`.
3. **Lokasi/fungsi di belakang.** Nama fakultas lengkap atau singkatan resmi, `Rektorat-IT`, `Perpustakaan`, `Asrama`, `Stasiun-Laut`, `Lab-Industri`, `Lab-Siber`.
4. **Huruf A/B kampus dihapus.** Kampus A = Batam; Kampus B = Tanjungpinang. Dalam prosa: “Kampus Batam” dan “Kampus Tanjungpinang”.
5. **F1–F4 dihapus.** Urutan fakultas menjadi nama fakultas: FTIM/FTDS/FMPL/FBPI untuk Batam; FKP/FPP/FAPP/FKBM untuk Tanjungpinang.
6. **VLAN memakai huruf besar dan tanda hubung.** Nomor VLAN tidak berubah.
7. **ACL hanya berubah nama.** Isi aturan, urutan baris, dan arah aplikasi tidak berubah. `MASUK` berarti aturan untuk lalu lintas yang masuk ke jaringan.
8. **Pool DHCP mengikuti segmen.** Pool kabel memakai nama VLAN; pool Wi-Fi memakai nama interface WLC; `AP-UTAMA-VLAN95` dan `AP-CADANGAN-VLAN99` adalah pengecualian yang ditetapkan.
9. **Objek WLC memakai huruf kecil dan tanda hubung.** SSID memakai nama kampus di depan.
10. **Kode internal diganti judul.** Nomor urut sederhana hanya untuk log limitasi; rujukan silang memakai judul, bukan kode.
11. **Singkatan teknis diberi kepanjangan di kemunculan pertama.**
12. **Nama yang belum jelas dicatat di “perlu konfirmasi”.** Tidak ada fungsi yang dikarang.

---

## 2. Peta Nama Lama → Nama Baru

### 2.1 Kampus

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `Kampus A` | `Kampus Batam` | Kampus | Kota menggantikan huruf |
| `Kampus B` | `Kampus Tanjungpinang` | Kampus | Kota menggantikan huruf |
| `Campus A` | `Batam` / `Kampus Batam` | Kampus | Tabel memakai `Batam`; prosa memakai `Kampus Batam` |
| `Campus B` | `Tanjungpinang` / `Kampus Tanjungpinang` | Kampus | Tabel memakai `Tanjungpinang`; prosa memakai `Kampus Tanjungpinang` |
| `KampusB` | `Tanjungpinang` | Kampus | Hapus bentuk tempel |
| `A` / `B` sebagai nama kampus | `Batam` / `Tanjungpinang` | Kampus | Hapus huruf kampus |
| `10.30.x.x` | tetap | Kampus | Alamat tidak berubah |
| `10.31.x.x` | tetap | Kampus | Alamat tidak berubah |

### 2.2 Gedung dan Fakultas

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `F1` (Batam) | `FTIM` | Gedung-Fakultas | Fakultas 1 Batam |
| `F1` (Tanjungpinang) | `FKP` | Gedung-Fakultas | Fakultas 1 Tanjungpinang |
| `F2` (Batam) | `FTDS` | Gedung-Fakultas | Fakultas 2 Batam |
| `F2` (Tanjungpinang) | `FPP` | Gedung-Fakultas | Fakultas 2 Tanjungpinang |
| `F3` (Batam) | `FMPL` | Gedung-Fakultas | Fakultas 3 Batam |
| `F3` (Tanjungpinang) | `FAPP` | Gedung-Fakultas | Fakultas 3 Tanjungpinang |
| `F4` (Batam) | `FBPI` | Gedung-Fakultas | Fakultas 4 Batam |
| `F4` (Tanjungpinang) | `FKBM` | Gedung-Fakultas | Fakultas 4 Tanjungpinang |
| `Faculty 1` (Batam) | `Fakultas Teknik Industri dan Manufaktur Cerdas` | Gedung-Fakultas | Nama lengkap |
| `Faculty 2` (Batam) | `Fakultas Teknologi Digital dan Siber` | Gedung-Fakultas | Nama lengkap |
| `Faculty 3` (Batam) | `Fakultas Maritim, Perkapalan dan Logistik` | Gedung-Fakultas | Nama lengkap |
| `Faculty 4` (Batam) | `Fakultas Bisnis dan Perdagangan Internasional` | Gedung-Fakultas | Nama lengkap |
| `Faculty 1` (Tanjungpinang) | `Fakultas Kelautan dan Perikanan` | Gedung-Fakultas | Nama lengkap |
| `Faculty 2` (Tanjungpinang) | `Fakultas Pariwisata dan Perhotelan` | Gedung-Fakultas | Nama lengkap |
| `Faculty 3` (Tanjungpinang) | `Fakultas Administrasi Publik dan Pemerintahan` | Gedung-Fakultas | Nama lengkap |
| `Faculty 4` (Tanjungpinang) | `Fakultas Keguruan dan Budaya Melayu` | Gedung-Fakultas | Nama lengkap |
| `FACULTY_A` | `KABEL-FTIM` | VLAN | Nama VLAN lama |
| `FACULTY_B` | `KABEL-FTDS` | VLAN | Nama VLAN lama |
| `FACULTY_C` | `KABEL-FMPL` | VLAN | Nama VLAN lama |
| `FACULTY_D` | `KABEL-FBPI` | VLAN | Nama VLAN lama |
| `Faculty A` | `Fakultas Teknik Industri dan Manufaktur Cerdas` | Gedung-Fakultas | Label ruangan lama |
| `Faculty B` | `Fakultas Teknologi Digital dan Siber` | Gedung-Fakultas | Label ruangan lama |
| `Faculty C` | `Fakultas Maritim, Perkapalan dan Logistik` | Gedung-Fakultas | Label ruangan lama |
| `Faculty D` | `Fakultas Bisnis dan Perdagangan Internasional` | Gedung-Fakultas | Label ruangan lama |

**Kepanjangan resmi (dari `DESIGN-BRIEF-v2.md`):**

| Singkatan | Kepanjangan |
|---|---|
| FTIM | Fakultas Teknik Industri dan Manufaktur Cerdas |
| FTDS | Fakultas Teknologi Digital dan Siber |
| FMPL | Fakultas Maritim, Perkapalan dan Logistik |
| FBPI | Fakultas Bisnis dan Perdagangan Internasional |
| FKP | Fakultas Kelautan dan Perikanan |
| FPP | Fakultas Pariwisata dan Perhotelan |
| FAPP | Fakultas Administrasi Publik dan Pemerintahan |
| FKBM | Fakultas Keguruan dan Budaya Melayu |

### 2.3 Perangkat Jaringan (Hostname)

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `CORE-SW1` | `Batam-Core-1` | Perangkat | Core pertama Batam |
| `CORE-SW2` | `Batam-Core-2` | Perangkat | Core kedua Batam |
| `EDGE-R1` | `Batam-Edge` | Perangkat | Edge router Batam |
| `ISP-R1` | `Batam-ISP` | Perangkat | ISP simulasi Batam |
| `ACC-F1` | `Batam-Access-FTIM` | Perangkat | Access switch gedung FTIM |
| `ACC-F2` | `Batam-Access-FTDS` | Perangkat | Access switch gedung FTDS |
| `ACC-F3` | `Batam-Access-FMPL` | Perangkat | Access switch gedung FMPL |
| `ACC-F4` | `Batam-Access-FBPI` | Perangkat | Access switch gedung FBPI |
| `ACC-LIB` | `Batam-Access-Perpustakaan` | Perangkat | Access switch perpustakaan |
| `ACC-ASRAMA` | `Batam-Access-Asrama` | Perangkat | Access switch asrama |
| `ACC-SHARED` | `Batam-Access-Rektorat-IT` | Perangkat | Access switch rektorat dan IT |
| `WLC` | `Batam-WLC` | Perangkat | Wireless LAN Controller Batam |
| `CORE-SW1-B` | `Tanjungpinang-Core-1` | Perangkat | Core pertama Tanjungpinang |
| `CORE-SW2-B` | `Tanjungpinang-Core-2` | Perangkat | Core kedua Tanjungpinang |
| `EDGE-R1-B` | `Tanjungpinang-Edge` | Perangkat | Edge router Tanjungpinang |
| `ISP-R1-B` | `Tanjungpinang-ISP` | Perangkat | ISP simulasi Tanjungpinang |
| `ACC-F1-B` | `Tanjungpinang-Access-FKP` | Perangkat | Access switch gedung FKP |
| `ACC-F2-B` | `Tanjungpinang-Access-FPP` | Perangkat | Access switch gedung FPP |
| `ACC-F3-B` | `Tanjungpinang-Access-FAPP` | Perangkat | Access switch gedung FAPP |
| `ACC-F4-B` | `Tanjungpinang-Access-FKBM` | Perangkat | Access switch gedung FKBM |
| `ACC-ASRAMA-B` | `Tanjungpinang-Access-Asrama` | Perangkat | Access switch asrama |
| `ACC-LAUT-B` | `Tanjungpinang-Access-Stasiun-Laut` | Perangkat | Access switch Stasiun Laut |
| `ACC-SHARED-B` | `Tanjungpinang-Access-Rektorat-IT` | Perangkat | Access switch rektorat dan IT |
| `WLC-B` | `Tanjungpinang-WLC` | Perangkat | Wireless LAN Controller Tanjungpinang |
| `WLC-A` (nama sistem) | `Batam-WLC` | WLC system name | Sama dengan hostname |
| `WLC 3504-B` | `Tanjungpinang-WLC` | WLC system name | Sama dengan hostname |
| `WLC-PT` | `WLC-PT` (historis) | Perangkat | Hanya catatan platform lama; bukan perangkat aktif |
| `ACC-SHARED2` | `Batam-Access-Rektorat-IT-2` | Perangkat cadangan | Slot switch shared kedua |
| `ACC-Fx` | `Batam-Access-Fakultas` (placeholder) | Placeholder | Hanya di rack plan; ganti dengan nama switch nyata saat dipakai |

**Catatan “Rektorat” dan “IT/Data Center”:** sumber menyebut satu gedung: “Rektorat dan Gedung IT/Data Center” untuk Batam (`DESIGN-BRIEF-v2.md:209`) dan “Rektorat, IT, dan Perpustakaan (satu gedung kecil)” untuk Tanjungpinang (`:221`). Karena itu satu switch `...-Access-Rektorat-IT` per kampus. Tidak ada pemisahan switch.

### 2.4 Access Point

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `AP-F1` | `Batam-AP-FTIM-1` | AP | AP pertama gedung FTIM |
| `AP-F2` | `Batam-AP-FTDS-1` | AP | AP pertama gedung FTDS |
| `AP-F3` | `Batam-AP-FMPL-1` | AP | AP pertama gedung FMPL |
| `AP-F4` | `Batam-AP-FBPI-1` | AP | AP pertama gedung FBPI |
| `AP-LIB` | `Batam-AP-Perpustakaan-1` | AP | AP perpustakaan |
| `AP-ASRAMA` | `Batam-AP-Asrama-1` | AP | AP asrama |
| `AP-SHARED` | `Batam-AP-Rektorat-IT-1` | AP | AP rektorat/IT |
| `AP-F1-B` | `Tanjungpinang-AP-FKP-1` | AP | AP pertama gedung FKP |
| `AP-F2-B` | `Tanjungpinang-AP-FPP-1` | AP | AP pertama gedung FPP |
| `AP-F3-B` | `Tanjungpinang-AP-FAPP-1` | AP | AP pertama gedung FAPP |
| `AP-F4-B` | `Tanjungpinang-AP-FKBM-1` | AP | AP pertama gedung FKBM |
| `AP-SHARED-B` | `Tanjungpinang-AP-Rektorat-IT-1` | AP | AP rektorat/IT |
| `AP-ASRAMA-B1` | `Tanjungpinang-AP-Asrama-Putra-1` | AP | AP asrama putra |
| `AP-ASRAMA-B2` | `Tanjungpinang-AP-Asrama-Putri-1` | AP | AP asrama putri |
| `AP-LAUT-B` | `Tanjungpinang-AP-Stasiun-Laut-1` | AP | AP Stasiun Laut |
| `AP-1`, `AP-2` (diagram) | `Batam-AP-FTIM-1`, `Batam-AP-FTDS-1` | AP | Diagram lama; samakan dengan AP nyata |
| `AP-3` (comment) | `Batam-AP-Rektorat-IT-2` (cadangan) | AP | Komentar port cadangan |

### 2.5 Server, PC, Laptop, Sensor

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `DHCP-DNS-SRV` | `Batam-Server-DHCP-DNS` | Server | DHCP dan DNS Batam |
| `DHCP-DNS-SRV-B` | `Tanjungpinang-Server-DHCP-DNS` | Server | DHCP dan DNS Tanjungpinang |
| `WEB-SRV` | `Batam-Server-Web-Portal` | Server | Portal web Batam |
| `WEB-SRV-B` | `Tanjungpinang-Server-Web-Portal` | Server | Portal web Tanjungpinang |
| `DMZ-SRV` | `Batam-Server-Portal-Riset-DMZ` | Server | Portal riset di DMZ |
| `INET-SRV` | `Internet-Simulasi` | Server | Server internet tiruan, bukan milik kampus |
| `OPS-SRV` | `Batam-Server-Operasional` | Server | Fungsi operasional; perlu konfirmasi |
| `OPS-SRV-B` | `Tanjungpinang-Server-Operasional` | Server | Fungsi operasional; perlu konfirmasi |
| `DNS-SRV` / “Dedicated DNS” | `Batam-Server-DNS-Khusus` / `Tanjungpinang-Server-DNS-Khusus` | Server | Alamat DNS khusus; perlu konfirmasi |
| `PC-F1` | `Batam-PC-FTIM` | PC | PC klien gedung FTIM |
| `PC-F2` | `Batam-PC-FTDS` | PC | PC klien gedung FTDS |
| `PC-F3` | `Batam-PC-FMPL` | PC | PC klien gedung FMPL |
| `PC-F4` | `Batam-PC-FBPI` | PC | PC klien gedung FBPI |
| `PC-F1-B` | `Tanjungpinang-PC-FKP` | PC | PC klien gedung FKP |
| `PC-F2-B` | `Tanjungpinang-PC-FPP` | PC | PC klien gedung FPP |
| `PC-F3-B` | `Tanjungpinang-PC-FAPP` | PC | PC klien gedung FAPP |
| `PC-F4-B` | `Tanjungpinang-PC-FKBM` | PC | PC klien gedung FKBM |
| `PC-ADMIN` | `Batam-PC-Administrasi-Kampus` | PC | PC administrasi kampus |
| `PC-ADMIN-B` | `Tanjungpinang-PC-Administrasi-Kampus` | PC | PC administrasi kampus |
| `PC-MGMT` | `Batam-PC-Pengelola-Jaringan` | PC | PC pengelola jaringan |
| `PC-MGMT-B` | `Tanjungpinang-PC-Pengelola-Jaringan` | PC | PC pengelola jaringan |
| `PC-LIB` | `Batam-PC-Perpustakaan` | PC | PC perpustakaan |
| `PC-LIB-B` | `Tanjungpinang-PC-Perpustakaan` | PC | PC perpustakaan |
| `PC-CYBER` | `Batam-PC-Lab-Siber` | PC | PC lab siber |
| `PC-PLC` | `Batam-PLC-Lab-Industri` | PC/PLC | PLC = Programmable Logic Controller |
| `PC-SENSOR-B` | `Tanjungpinang-Sensor-Stasiun-Laut` | Sensor | Sensor Stasiun Laut |
| `PC-F1A`, `PC-F1B`, `PC-F2A`, `PC-F2B`, `PC-F3A`, `PC-F3B`, `PC-F4A`, `PC-F4B` | `Batam-PC-FTIM-1`, `Batam-PC-FTIM-2`, dst. | PC | Dua PC contoh per fakultas |
| `PC0` | **perlu konfirmasi** | PC | Tidak ada dokumen; terhubung ke WLC G2 |
| `LAP-CORP` | `Batam-Laptop-Staf` | Laptop | Laptop staf |
| `LAP-CORP-B` | `Tanjungpinang-Laptop-Staf` | Laptop | Laptop staf |
| `LAP-GUEST` | `Batam-Laptop-Tamu` | Laptop | Laptop tamu |
| `LAP-GUEST-B` | `Tanjungpinang-Laptop-Tamu` | Laptop | Laptop tamu |
| `LAP-ASRAMA` | `Batam-Laptop-Asrama` | Laptop | Laptop asrama |
| `LAP-ASRAMA-B` | `Tanjungpinang-Laptop-Asrama` | Laptop | Laptop asrama |
| `LAP-MHS` | `Batam-Laptop-Mahasiswa` | Laptop | Laptop mahasiswa; perangkat uji |
| `LAP-MHS-B` | `Tanjungpinang-Laptop-Mahasiswa` | Laptop | Laptop mahasiswa; perangkat uji |

**Description PC:** “komputer klien contoh di gedung <singkatan> (<kepanjangan>)”.
**Description PLC:** “PLC = Programmable Logic Controller, pengendali mesin industri”.
**Description DMZ:** “DMZ = zona terisolasi untuk server yang diakses dari luar”.

### 2.6 VLAN

| VLAN | Lama (Batam) | Baru (Batam) | Lama (Tanjungpinang) | Baru (Tanjungpinang) |
|---:|---|---|---|---|
| 10 | `FTIM` | `KABEL-FTIM` | `FKP` | `KABEL-FKP` |
| 20 | `FTDS` | `KABEL-FTDS` | `FPP` | `KABEL-FPP` |
| 30 | `FMPL` | `KABEL-FMPL` | `FAPP` | `KABEL-FAPP` |
| 40 | `FBPI` | `KABEL-FBPI` | `FKBM` | `KABEL-FKBM` |
| 11 | `WIFI_MHS_F1` | `WIFI-MAHASISWA-FTIM` | `WIFI_MHS_F1` | `WIFI-MAHASISWA-FKP` |
| 21 | `WIFI_MHS_F2` | `WIFI-MAHASISWA-FTDS` | `WIFI_MHS_F2` | `WIFI-MAHASISWA-FPP` |
| 31 | `WIFI_MHS_F3` | `WIFI-MAHASISWA-FMPL` | `WIFI_MHS_F3` | `WIFI-MAHASISWA-FAPP` |
| 41 | `WIFI_MHS_F4` | `WIFI-MAHASISWA-FBPI` | `WIFI_MHS_F4` | `WIFI-MAHASISWA-FKBM` |
| 50 | `ADMIN` | `KABEL-ADMINISTRASI` | `ADMIN` | `KABEL-ADMINISTRASI` |
| 60 | `LIBRARY` | `KABEL-PERPUSTAKAAN` | `LIBRARY` | `KABEL-PERPUSTAKAAN` |
| 61 | `WIFI_PUSTAKA` | `WIFI-PERPUSTAKAAN` | `WIFI_PUSTAKA` | `WIFI-PERPUSTAKAAN` |
| 70 | `SERVER_FARM` | `SERVER-INTERNAL` | `SERVER_FARM` | `SERVER-INTERNAL` |
| 71 | `DMZ` | `SERVER-DMZ` | — | — |
| 80 | `GUEST` | `WIFI-TAMU` | `GUEST` | `WIFI-TAMU` |
| 90 | `WLAN_CORP` | `WIFI-STAF` | `WLAN_CORP` | `WIFI-STAF` |
| 95 | `AP_MGMT` | `MANAJEMEN-AP` | `AP_MGMT` | `MANAJEMEN-AP` |
| 99 | `MANAGEMENT` | `MANAJEMEN-PERANGKAT` | `MANAGEMENT` | `MANAJEMEN-PERANGKAT` |
| 100 | `CORE_TRANSIT` | `TRANSIT-INTI` | `CORE_TRANSIT` | `TRANSIT-INTI` |
| 110 | `LAB_INDUSTRI` | `LAB-INDUSTRI` | — | — |
| 115 | — | — | `STASIUN_LAUT` | `STASIUN-LAUT` |
| 120 | `CYBER_LAB` | `LAB-SIBER` | — | — |
| 150 | `ASRAMA_INTL` | `WIFI-ASRAMA` | `ASRAMA_PUTRA` | `WIFI-ASRAMA-PUTRA` |
| 151 | — | — | `ASRAMA_PUTRI` | `WIFI-ASRAMA-PUTRI` |
| 998 | `PARKING` | `TIDAK-DIPAKAI` | `PARKING` | `TIDAK-DIPAKAI` |
| 999 | `NATIVE` | `NATIVE-TRUNK` | `NATIVE` | `NATIVE-TRUNK` |

**Catatan VLAN 150 Batam:** sumber menyebut asrama internasional (`ASRAMA_INTL`); nama VLAN baru `WIFI-ASRAMA`. Penjelasan “asrama internasional” tetap ditulis di dokumen.

### 2.7 ACL

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `ACL_FACULTY_IN` | `ACL-FAKULTAS-MASUK` | ACL | Fakultas, arah masuk |
| `ACL_ADMIN_IN` | `ACL-ADMINISTRASI-MASUK` | ACL | Administrasi, arah masuk |
| `ACL_LIBRARY_IN` | `ACL-PERPUSTAKAAN-MASUK` | ACL | Perpustakaan, arah masuk |
| `ACL_GUEST_IN` | `ACL-TAMU-MASUK` | ACL | Tamu, arah masuk |
| `ACL_CORP_IN` | `ACL-STAF-MASUK` | ACL | Staf, arah masuk |
| `ACL_MGMT_IN` | `ACL-MANAJEMEN-MASUK` | ACL | Manajemen, arah masuk |
| `ACL_VTY_MGMT` | `ACL-AKSES-REMOTE-ADMIN` | ACL | Akses remote admin |
| `V6_CLIENT_IN` | `ACL-IPV6-KLIEN-MASUK` | ACL | IPv6, klien, arah masuk |
| `ACL_AP_IN` | `ACL-AP-MASUK` | ACL | AP, arah masuk |
| `ACL_WIFI_MHS_IN` | `ACL-WIFI-MAHASISWA-MASUK` | ACL | Wi-Fi mahasiswa, arah masuk |
| `ACL_ASRAMA_IN` | `ACL-ASRAMA-MASUK` | ACL | Asrama, arah masuk |
| `ACL_DMZ_IN` | `ACL-DMZ-MASUK` | ACL | DMZ, arah masuk |
| `ACL_LAB_INDUSTRI_IN` | `ACL-LAB-INDUSTRI-MASUK` | ACL | Lab industri, arah masuk |
| `ACL_CYBER_IN` | `ACL-LAB-SIBER-MASUK` | ACL | Lab siber, arah masuk |
| `ACL_LAUT_IN` | `ACL-STASIUN-LAUT-MASUK` | ACL | Stasiun Laut, arah masuk |

**Catatan:** `MASUK` = aturan untuk lalu lintas yang masuk ke jaringan. Isi aturan tidak berubah.

### 2.8 DHCP Pool

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `AP_POOL` | `AP-UTAMA-VLAN95` | Pool | Pool AP utama di VLAN 95 |
| `MGMT_AP` | `AP-CADANGAN-VLAN99` | Pool | Obsolete 2026-12-12; digantikan `WIFI-FLAT-VLAN99` (client) di baseline PT |
| `FTIM` (Batam) | `KABEL-FTIM` | Pool | Nama segmen VLAN |
| `FTDS` | `KABEL-FTDS` | Pool | Nama segmen VLAN |
| `FMPL` | `KABEL-FMPL` | Pool | Nama segmen VLAN |
| `FBPI` | `KABEL-FBPI` | Pool | Nama segmen VLAN |
| `FKP` | `KABEL-FKP` | Pool | Nama segmen VLAN |
| `FPP` | `KABEL-FPP` | Pool | Nama segmen VLAN |
| `FAPP` | `KABEL-FAPP` | Pool | Nama segmen VLAN |
| `FKBM` | `KABEL-FKBM` | Pool | Nama segmen VLAN |
| `ADMIN` | `KABEL-ADMINISTRASI` | Pool | Nama segmen VLAN |
| `LIBRARY` | `KABEL-PERPUSTAKAAN` | Pool | Nama segmen VLAN |
| `CYBER_LAB` | `LAB-SIBER` | Pool | Nama segmen VLAN |
| `GUEST` (lama) | `WIFI-TAMU` | Pool | Nama segmen VLAN |
| `WLAN_CORP` (lama) | `WIFI-STAF` | Pool | Nama segmen VLAN |
| `guest-int` | `wifi-tamu` | Pool | Nama interface WLC |
| `corp-int` | `wifi-staf` | Pool | Nama interface WLC |
| `mhs-f1` | `wifi-mahasiswa-ftim` | Pool | Interface WLC / fakultas |
| `mhs-f2` | `wifi-mahasiswa-ftds` | Pool | Interface WLC / fakultas |
| `mhs-f3` | `wifi-mahasiswa-fmpl` | Pool | Interface WLC / fakultas |
| `mhs-f4` | `wifi-mahasiswa-fbpi` | Pool | Interface WLC / fakultas |
| `pustaka` | `wifi-perpustakaan` | Pool | Interface WLC |
| `asrama-int` | `wifi-asrama` | Pool | Interface WLC |
| `asrama-putra` | `wifi-asrama-putra` | Pool | Interface WLC |
| `asrama-putri` | `wifi-asrama-putri` | Pool | Interface WLC |
| `serverPool` | `serverPool` (bawaan PT) | Pool | Jangan dipakai; bukan nama proyek |

### 2.9 Objek WLC

| Lama | Baru | Kategori | Alasan |
|---|---|---|---|
| `mhs-f1` | `wifi-mahasiswa-ftim` | WLC interface | Fakultas FTIM |
| `mhs-f2` | `wifi-mahasiswa-ftds` | WLC interface | Fakultas FTDS |
| `mhs-f3` | `wifi-mahasiswa-fmpl` | WLC interface | Fakultas FMPL |
| `mhs-f4` | `wifi-mahasiswa-fbpi` | WLC interface | Fakultas FBPI |
| `pustaka` | `wifi-perpustakaan` | WLC interface | Perpustakaan |
| `corp-int` | `wifi-staf` | WLC interface | Staf |
| `guest-int` | `wifi-tamu` | WLC interface | Tamu |
| `asrama-int` | `wifi-asrama` | WLC interface | Asrama Batam |
| `asrama-putra` | `wifi-asrama-putra` | WLC interface | Asrama putra |
| `asrama-putri` | `wifi-asrama-putri` | WLC interface | Asrama putri |
| `AG-F1` | `grup-ap-ftim` | AP Group | FTIM |
| `AG-F2` | `grup-ap-ftds` | AP Group | FTDS |
| `AG-F3` | `grup-ap-fmpl` | AP Group | FMPL |
| `AG-F4` | `grup-ap-fbpi` | AP Group | FBPI |
| `AG-LIB` | `grup-ap-perpustakaan` | AP Group | Perpustakaan |
| `AG-SHARED` | `grup-ap-rektorat-it` | AP Group | Rektorat/IT |
| `AG-ASRAMA` | `grup-ap-asrama` | AP Group | Asrama |
| `AG-ASRAMA-PUTRA` | `grup-ap-asrama-putra` | AP Group | Asrama putra |
| `AG-ASRAMA-PUTRI` | `grup-ap-asrama-putri` | AP Group | Asrama putri |
| `AG-LAUT` | `grup-ap-stasiun-laut` | AP Group | Stasiun Laut |
| `default-group` | `default-group` | AP Group | Bawaan Packet Tracer |

> **WLAN status (2026-12-11):** student Wi-Fi uses one SSID per building because Packet Tracer 9.0.1 locks a WLAN to one interface: `Kampus-Mahasiswa-F1` (FTIM, VLAN 11), `Kampus-Mahasiswa-F2` (FTDS, 21), `Kampus-Mahasiswa-F3` (FMPL, 31), `Kampus-Mahasiswa-F4` (FBPI, 41), and `Kampus-Mahasiswa-Pustaka` (61). `Kampus-Staf` (90) and `Kampus-Tamu` (80) stay campus-wide; Batam uses `Kampus-Asrama` (150), and Tanjungpinang uses `Kampus-Asrama-Putra` (150) and `Kampus-Asrama-Putri` (151). A production WLC can use one `Kampus-Mahasiswa` SSID with per-AP-group interface overrides. The `Batam-*`/`Tanjungpinang-*` names in the table below are historical; the active names are the `Kampus-*` names in the left column. Use `04-Implementation/playbook-*.md` and `03-Addressing/vlan-ip-plan.md` for current WLAN objects.

| Lama | Baru (historis) | Kategori | Alasan |
|---|---|---|---|
| `Kampus-Mahasiswa` | `Batam-Mahasiswa` / `Tanjungpinang-Mahasiswa` | SSID | Nama kampus di depan |
| `Kampus-Staf` | `Batam-Staf` / `Tanjungpinang-Staf` | SSID | Nama kampus di depan |
| `Kampus-Tamu` | `Batam-Tamu` / `Tanjungpinang-Tamu` | SSID | Nama kampus di depan |
| `Kampus-Asrama` | `Batam-Asrama` / `Tanjungpinang-Asrama` | SSID | Nama kampus di depan |
| `Kampus-Mahasiswa-F1` | `Batam-Mahasiswa-FTIM` | SSID per gedung | Fakultas |
| `Kampus-Mahasiswa-F2` | `Batam-Mahasiswa-FTDS` | SSID per gedung | Fakultas |
| `Kampus-Mahasiswa-F3` | `Batam-Mahasiswa-FMPL` | SSID per gedung | Fakultas |
| `Kampus-Mahasiswa-F4` | `Batam-Mahasiswa-FBPI` | SSID per gedung | Fakultas |
| `Kampus-Mahasiswa-Pustaka` | `Batam-Mahasiswa-Perpustakaan` | SSID per gedung | Perpustakaan |
| `Kampus-Asrama-Putra` | `Tanjungpinang-Asrama-Putra` | SSID | Asrama putra |
| `Kampus-Asrama-Putri` | `Tanjungpinang-Asrama-Putri` | SSID | Asrama putri |
| `3TIMA-Corporate` | `Batam-Staf` | SSID lama | Samakan dengan SSID baru |
| `3TIMA-Guest` | `Batam-Tamu` | SSID lama | Samakan dengan SSID baru |

**Batas panjang SSID:** 32 karakter. Diperiksa di tabel panjang nama.

### 2.10 Nama File

| Lama | Baru | Alasan |
|---|---|---|
| `campus-network-device-playbook.md` | `playbook-batam.md` | Nama kota dan jenis dokumen |
| `campus-network-device-playbook-KampusB.md` | `playbook-tanjungpinang.md` | Nama kota dan jenis dokumen |
| `campus-cli-per-device.md` | `cli-batam.md` | Nama kota dan jenis dokumen |
| `campus-cli-per-device-KampusB.md` | `cli-tanjungpinang.md` | Nama kota dan jenis dokumen |
| `A-physical.pkt` | `01-pemasangan-kabel.pkt` | Tahap 1 dan isi |
| `B-base.pkt` … `L-expansion-B.pkt` | **tidak dibuat** | File tidak ada; hanya daftar referensi |
| `3TIMA-REWORK.pkt` | `3TIMA-REWORK.pkt` (tetap) | Nama proyek + status rework; file aktif |
| `3TIMA-REWORK - Copy.pkt` | tidak disentuh | Salinan; di luar scope |
| `test.pkt` | tidak ada | File hilang; laporkan |

**Catatan:** `docs/naming-audit.md` tetap sebagai audit historis; nama lama di dalamnya tidak dipakai sebagai nama aktif.

---

## 3. Kode Lama → Judul

### 3.1 FR (functional requirement)

| Kode | Judul |
|---|---|
| FR-01 | Konfigurasi dasar perangkat |
| FR-02 | Konsep switching |
| FR-03 | VLAN |
| FR-04 | Routing antar-VLAN |
| FR-05 | STP |
| FR-06 | EtherChannel |
| FR-07 | DHCPv4 |
| FR-08 | SLAAC dan DHCPv6 |
| FR-09 | FHRP |
| FR-10 | Konsep keamanan LAN |
| FR-11 | Keamanan switch |
| FR-12 | Konsep WLAN |
| FR-13 | Konfigurasi WLAN |
| FR-14 | Konsep routing |
| FR-15 | Static routing |
| FR-16 | Troubleshooting static/default route |
| FR-17 | Layanan DNS |
| FR-18 | Portal HTTPS kampus |
| FR-19 | Simulasi jaringan eksternal dan NAT/PAT |
| FR-20 | Matriks kebijakan akses antar-VLAN |
| FR-21 | Kontrol akses management plane |
| FR-22 | Paritas keamanan IPv6 |
| FR-23 | Register SPOF dan slot ekspansi |
| FR-24 | Kapasitas |
| FR-25 | Satu fakultas satu gedung |
| FR-26 | Kebutuhan khusus kampus |
| FR-27 | Desain wireless realistis |

### 3.2 V (limitasi)

| Kode | Judul |
|---|---|
| V5 | DHCPv6 tidak didukung |
| V13 | IPv6 ACL awalnya ditolak template desktop default |
| V18 | WLC 3504 dan AP 3702i berbeda dari controller asli |
| V19 | WLC mengirim management untagged; native VLAN 99 |
| V20 | AP discovery butuh DHCP option 150, bukan option 43 |
| V21 | Static NAT bentuk interface ditolak PT; bentuk alamat global diterima |
| V22 | AP join VLAN 95 ke WLC VLAN 99 gagal di PT; baseline memakai AP static VLAN 99 |
| V23 | AP group mungkin tidak didukung |
| V24 | FlexConnect hanya desain |
| V25 | Switch 2960-24TT tidak punya PoE |
| V26 | Batam dekat batas klien WLC |
| V27 | Stasiun Laut hanya satu uplink |
| V28 | Satu switch mewakili satu gedung |
| V29 | Rate limit hanya desain |
| V30 | WLC HA tidak disimulasikan |
| V31 | VLAN baru IPv4 saja |
| V32 | AP outdoor dan fiber hanya dokumentasi |
| V33 | Kapasitas dibuktikan lewat perhitungan, bukan ribuan klien PT |
| V34 | errdisable recovery ditolak di 2960-24TT |
| V35 | `show lacp neighbor` ditolak PT 9.0.1; verifikasi LACP memakai `show etherchannel summary` (Po1 SU/P) |
| V36 | Wizard WLC tidak membuat interface dinamis maupun WLAN Guest |
| V37 | PT memuat 15 AP total, bukan 56/72 desain |

### 3.3 Blok dan Fase

| Lama | Baru |
|---|---|
| Blok S | Ganti template memori switch untuk IPv6 |
| Blok A | Pengaturan dasar switch |
| Blok A-R | Pengaturan dasar router |
| Blok V | Batasi remote login hanya dari PC pengelola jaringan |
| Blok P | Aturan akses antar-jaringan (ACL IPv4) |
| Blok P-6 | Aturan akses antar-jaringan (ACL IPv6) |
| Blok 0 | Ganti template memori switch untuk IPv6 |
| Blok 2 | Konfigurasi IPv6 |
| Blok 3 | Perluasan IPv6 VLAN fakultas 3 sampai 6 |
| Blok G2 | Perluasan IPv6 untuk VLAN fakultas 3 sampai 6 |
| Fase A | Tahap 1: Pemasangan kabel |
| Fase B | Tahap 2: Konfigurasi dasar |
| Fase C | Tahap 3: Layer 2 |
| Fase D | Tahap 4: Layer 3 |
| Fase E | Tahap 5: Jaringan eksternal |
| Fase F | Tahap 6: Layanan |
| Fase G | Tahap 7: IPv6 |
| Fase H | Tahap 8: Wireless |
| Fase I | Tahap 9: Kebijakan akses |
| Fase J | Tahap 10: Koneksi antar-kampus |
| Fase K | Tahap 11: Perluasan Batam |
| Fase L | Tahap 12: Perluasan Tanjungpinang |

### 3.4 IP, EXP, MGT, WL, RED, AR

| Kode | Status |
|---|---|
| IP-01 … IP-25 | Diganti judul tes IPv4; lihat tabel di `03-Addressing/vlan-ip-plan.md` bagian verifikasi |
| IP-001 … IP-018 | Diganti judul tes IPv4; lihat `03-Addressing/ipv4-plan.md` bagian verifikasi |
| EXP-01 … EXP-12 | Diganti judul tes ekspansi; lihat `05-Verification/test-matrix.xlsx` (XLSX tidak diubah) |
| MGT-01, MGT-02 | Diganti judul tes manajemen; XLSX tidak diubah |
| WL-01 … WL-06 | Diganti judul tes wireless; XLSX tidak diubah |
| RED-01 … RED-06 | Diganti judul tes redundansi; XLSX tidak diubah |
| AR-01 … AR-22 | TIDAK DIKETAHUI; hanya ada di XLSX yang tidak diubah; perlu konfirmasi |

---

## 4. Singkatan dan Kepanjangan

| Singkatan | Kepanjangan | Konteks |
|---|---|---|
| ACL | Access Control List (daftar kendali akses) | Aturan izin/tolak trafik |
| AP | Access Point | Titik akses Wi-Fi |
| AP Group | Access Point Group | Grup AP di WLC |
| CAPWAP | Control and Provisioning of Wireless Access Points | Terowongan AP–WLC |
| CBT | Computer-Based Test | Ujian berbasis komputer |
| CLI | Command-Line Interface | Antarmuka baris perintah |
| DHCP | Dynamic Host Configuration Protocol | Pemberi alamat IP otomatis |
| DMZ | Demilitarized Zone | Zona terisolasi untuk server yang diakses dari luar |
| DNS | Domain Name System | Sistem nama domain |
| FHRP | First Hop Redundancy Protocol | Protokol redundansi gateway |
| HSRP | Hot Standby Router Protocol | Gateway cadangan Cisco |
| IDF | Intermediate Distribution Frame | Ruang distribusi lantai |
| LACP | Link Aggregation Control Protocol | Penggabung link |
| MDF | Main Distribution Frame | Ruang distribusi utama |
| NAT | Network Address Translation | Penerjemah alamat jaringan |
| PAT | Port Address Translation | NAT dengan port |
| PLC | Programmable Logic Controller | Pengendali mesin industri |
| PoE | Power over Ethernet | Listrik lewat kabel jaringan |
| SPOF | Single Point of Failure | Satu titik gagal |
| SSID | Service Set Identifier | Nama Wi-Fi |
| STP | Spanning Tree Protocol | Pencegah loop |
| SVI | Switch Virtual Interface | Interface virtual switch |
| VLAN | Virtual Local Area Network | Jaringan logis terpisah |
| WLC | Wireless LAN Controller | Pengendali Wi-Fi |
| WLAN | Wireless Local Area Network | Jaringan nirkabel lokal |
| IP | Internet Protocol | Protokol internet |
| IPv6 | Internet Protocol version 6 | Protokol internet versi 6 |
| DHCPv6 | Dynamic Host Configuration Protocol version 6 | DHCP versi 6 |
| SLAAC | Stateless Address Autoconfiguration | Konfigurasi alamat tanpa server |
| RA | Router Advertisement | Iklan router |
| ND | Neighbor Discovery | Penemuan tetangga |
| DAD | Duplicate Address Detection | Deteksi alamat ganda |
| SDM | Switching Database Manager | Manajer basis data switching |
| VTP | VLAN Trunking Protocol | Protokol trunk VLAN |
| DTP | Dynamic Trunking Protocol | Protokol trunk dinamis |
| BPDU | Bridge Protocol Data Unit | Unit data protokol jembatan |
| DAI | Dynamic ARP Inspection | Pemeriksaan ARP dinamis |
| IPSG | IP Source Guard | Penjaga sumber IP |
| WPA2 | Wi-Fi Protected Access 2 | Standar keamanan Wi-Fi |
| PSK | Pre-Shared Key | Kunci bersama |
| AES | Advanced Encryption Standard | Standar enkripsi |
| TLS | Transport Layer Security | Keamanan transport |
| PKI | Public Key Infrastructure | Infrastruktur kunci publik |
| AAA | Authentication, Authorization, Accounting | Autentikasi, otorisasi, akuntansi |
| RADIUS | Remote Authentication Dial-In User Service | Layanan autentikasi remote |
| NTP | Network Time Protocol | Protokol waktu jaringan |
| Syslog | System Logging | Pencatatan sistem |
| OPS | Operations | Operasional |
| INET | Internet | Internet |
| 3TIMA | 3TIMA (nama proyek; kepanjangan belum diisi pemilik proyek) | Nama proyek |

---

## 5. Perlu Konfirmasi Pemilik

| Nama | Yang sudah ditemukan | Yang belum jelas |
|---|---|---|
| `Batam-Server-Operasional` / `Tanjungpinang-Server-Operasional` | Slot AAA/RADIUS, Syslog, NTP; belum dibangun | Fungsi resmi dan apakah tetap dipakai |
| `Batam-PC...` `PC0` | Terhubung ke `WLC GigabitEthernet2`; tidak ada dokumen | Fungsi dan apakah boleh digabung dengan PC pengelola jaringan |
| `3TIMA` | Nama proyek di 69 file | Kepanjangan resmi |
| `Rektorat-IT` | Sumber menyebut satu gedung “Rektorat dan Gedung IT/Data Center” (Batam) dan “Rektorat, IT, dan Perpustakaan” (Tanjungpinang) | Apakah ada pemisahan switch di masa depan |
| `Batam-Server-DNS-Khusus` / `Tanjungpinang-Server-DNS-Khusus` | Alamat `.11` reserved; belum dibangun | Apakah server DNS terpisah benar-benar dipakai |
| `Batam-Access-Rektorat-IT-2` | Slot `ACC-SHARED2` | Apakah switch kedua dipasang |
| `Internet-Simulasi` | Server web eksternal tiruan | Apakah nama ini dipakai di DNS/hostname |
| `AR-01..AR-22` | Hanya di XLSX | Arti kode |

---

## 6. Ruang Lingkup File Aktif

**Diubah:** `README.md`, `DESIGN-BRIEF-v2.md`, `00-Foundation/*.md`, `01-Requirements/project-requirements.md`, `02-Architecture/*.md`, `02-Architecture/*.tex`, `02-Architecture/diagrams/**/*.json`, `02-Architecture/diagrams/rendered/*.svg`, `03-Addressing/*.md`, `04-Implementation/*.md`, `04-Implementation/paste-package/**/*.txt`, `04-Implementation/pt-startup-configs/**/*.txt`, `06-Troubleshooting/**/*.md`, `07-Documentation/final-report.md`, `07-Documentation/final-report.tex`, `07-Documentation/project-master-blueprint.md`, `docs/daftar-nama.md`, `docs/pt-rename-checklist.md`, `docs/naming-audit-sesudah.md`.

**Tidak diubah:** `_arsip/`, `_opencode/`, `3TIMA-REWORK - Copy.pkt`, seluruh XLSX/PDF/PNG, file `.pkt` selain salinan kerja, `docs/naming-audit.md` (audit historis).

**Catatan konflik aturan:** `_opencode/check_consistency.py` tidak diubah karena aturan keras 3 melarang perubahan `_opencode/`; pengecekan baru dibuat di `tools/check_consistency_naming.py` agar aturan lama tetap utuh. Ini dilaporkan sebagai konflik aturan, bukan kontradiksi konfigurasi.

---

## 7. Batas Panjang Nama

| Jenis | Batas | Catatan |
|---|---:|---|
| Hostname IOS | 63 karakter | Cisco IOS |
| Nama VLAN | 32 karakter | Cisco IOS |
| SSID | 32 karakter | 802.11 |
| Nama AP Group | 32 karakter | WLC |
| Nama interface WLC | 32 karakter | WLC |
| Nama file | 255 karakter | Sistem file |

Tabel panjang karakter untuk nama > 24 ada di `docs/daftar-nama-panjang.md` (dibuat pada verifikasi).
