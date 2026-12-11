# Migrasi Nama CLI — 3TIMA

Dokumen ini adalah urutan kerja untuk Tahap 2. Semua alamat IP, nomor VLAN, password, passphrase, dan isi aturan ACL tidak berubah. Yang berubah hanya nama objek.

## 1. Urutan umum per perangkat IOS

1. Simpan backup: `copy running-config startup-config`.
2. Ganti hostname: `hostname <nama-baru>`.
3. Pastikan `ip domain-name 3tima.test` tetap ada.
4. Buat kunci RSA baru: `crypto key generate rsa general-keys modulus 1024` (Packet Tracer), lalu `ip ssh version 2`.
5. Buat ACL baru dengan nama baru (isi perintah sama).
6. Pasang ACL baru ke interface: `ip access-group <nama-baru> in` atau `ipv6 traffic-filter <nama-baru> in`.
7. Lepas ACL lama: `no ip access-group <nama-lama> in`.
8. Hapus ACL lama: `no ip access-list <nama-lama>`.
9. Buat pool DHCP baru dengan nama baru dan network yang sama.
10. Pastikan klien mendapat alamat dari pool baru.
11. Hapus pool lama: `no ip dhcp pool <nama-lama>`.
12. `write memory`.

**Jangan menghapus ACL/pool lama sebelum objek baru terpasang dan terverifikasi.** Untuk ACL, urutan aman: buat baru, pasang baru, lepas lama, hapus lama. Untuk pool, buat baru dengan network yang sama, verifikasi binding, lalu hapus lama.

## 2. Ganti Hostname dan Kunci RSA

| Lama | Baru | File konfigurasi | Perintah kunci |
|---|---|---|---|
| `CORE-SW1` | `Batam-Core-1` | `04-Implementation/pt-startup-configs/CORE-SW1.txt` | `crypto key generate rsa general-keys modulus 1024` |
| `CORE-SW2` | `Batam-Core-2` | `CORE-SW2.txt` | sama |
| `ACC-F1` | `Batam-Access-FTIM` | `ACC-F1.txt` | sama |
| `ACC-F2` | `Batam-Access-FTDS` | `ACC-F2.txt` | sama |
| `ACC-F3` | `Batam-Access-FMPL` | `ACC-F3.txt` | sama |
| `ACC-F4` | `Batam-Access-FBPI` | `ACC-F4.txt` | sama |
| `ACC-SHARED` | `Batam-Access-Rektorat-IT` | `ACC-SHARED.txt` | sama |
| `ACC-LIB` | `Batam-Access-Perpustakaan` | `ACC-LIB.txt` | sama |
| `ACC-ASRAMA` | `Batam-Access-Asrama` | `ACC-ASRAMA.txt` | sama |
| `EDGE-R1` | `Batam-Edge` | `EDGE-R1.txt` | sama |
| `ISP-R1` | `Batam-ISP` | `ISP-R1.txt` | sama |
| `CORE-SW1-B` | `Tanjungpinang-Core-1` | `CORE-SW1-B.txt` | sama |
| `CORE-SW2-B` | `Tanjungpinang-Core-2` | `CORE-SW2-B.txt` | sama |
| `ACC-F1-B` | `Tanjungpinang-Access-FKP` | `ACC-F1-B.txt` | sama |
| `ACC-F2-B` | `Tanjungpinang-Access-FPP` | `ACC-F2-B.txt` | sama |
| `ACC-F3-B` | `Tanjungpinang-Access-FAPP` | `ACC-F3-B.txt` | sama |
| `ACC-F4-B` | `Tanjungpinang-Access-FKBM` | `ACC-F4-B.txt` | sama |
| `ACC-SHARED-B` | `Tanjungpinang-Access-Rektorat-IT` | `ACC-SHARED-B.txt` | sama |
| `ACC-ASRAMA-B` | `Tanjungpinang-Access-Asrama` | `ACC-ASRAMA-B.txt` | sama |
| `ACC-LAUT-B` | `Tanjungpinang-Access-Stasiun-Laut` | `ACC-LAUT-B.txt` | sama |
| `EDGE-R1-B` | `Tanjungpinang-Edge` | `EDGE-R1-B.txt` | sama |
| `ISP-R1-B` | `Tanjungpinang-ISP` | `ISP-R1-B.txt` | sama |

**Catatan:** kunci RSA lama tidak bisa diganti nama; kunci harus dibuat ulang setelah hostname berubah. Kunci baru akan memakai `hostname.3tima.test`. Uji SSH dari PC pengelola jaringan setelah kunci dibuat.

## 3. Migrasi ACL

| Nama lama | Nama baru |
|---|---|
| `ACL_FACULTY_IN` | `ACL-FAKULTAS-MASUK` |
| `ACL_ADMIN_IN` | `ACL-ADMINISTRASI-MASUK` |
| `ACL_LIBRARY_IN` | `ACL-PERPUSTAKAAN-MASUK` |
| `ACL_GUEST_IN` | `ACL-TAMU-MASUK` |
| `ACL_CORP_IN` | `ACL-STAF-MASUK` |
| `ACL_MGMT_IN` | `ACL-MANAJEMEN-MASUK` |
| `ACL_VTY_MGMT` | `ACL-AKSES-REMOTE-ADMIN` |
| `V6_CLIENT_IN` | `ACL-IPV6-KLIEN-MASUK` |
| `ACL_AP_IN` | `ACL-AP-MASUK` |
| `ACL_WIFI_MHS_IN` | `ACL-WIFI-MAHASISWA-MASUK` |
| `ACL_ASRAMA_IN` | `ACL-ASRAMA-MASUK` |
| `ACL_DMZ_IN` | `ACL-DMZ-MASUK` |
| `ACL_LAB_INDUSTRI_IN` | `ACL-LAB-INDUSTRI-MASUK` |
| `ACL_CYBER_IN` | `ACL-LAB-SIBER-MASUK` |
| `ACL_LAUT_IN` | `ACL-STASIUN-LAUT-MASUK` |

Urutan per core:
```text
ip access-list extended ACL-FAKULTAS-MASUK
 ! isi sama dengan ACL_FACULTY_IN
exit
interface Vlan10
 ip access-group ACL-FAKULTAS-MASUK in
 no ip access-group ACL_FACULTY_IN in
exit
no ip access-list extended ACL_FACULTY_IN
```
Ulangi untuk setiap ACL dan setiap SVI yang memakainya.

## 4. Migrasi Pool DHCP

| Nama lama | Nama baru | Catatan |
|---|---|---|
| `AP_POOL` | `AP-UTAMA-VLAN95` | network dan option 150 sama |
| `MGMT_AP` | `AP-CADANGAN-VLAN99` | network dan option 150 sama |
| `FTIM` | `KABEL-FTIM` | pool Server-PT |
| `FTDS` | `KABEL-FTDS` | pool Server-PT |
| `FMPL` | `KABEL-FMPL` | pool Server-PT |
| `FBPI` | `KABEL-FBPI` | pool Server-PT |
| `FKP` | `KABEL-FKP` | pool Server-PT |
| `FPP` | `KABEL-FPP` | pool Server-PT |
| `FAPP` | `KABEL-FAPP` | pool Server-PT |
| `FKBM` | `KABEL-FKBM` | pool Server-PT |
| `ADMIN` | `KABEL-ADMINISTRASI` | pool Server-PT |
| `LIBRARY` | `KABEL-PERPUSTAKAAN` | pool Server-PT |
| `CYBER_LAB` | `LAB-SIBER` | pool Server-PT |
| `guest-int` | `wifi-tamu` | pool Server-PT |
| `corp-int` | `wifi-staf` | pool Server-PT |
| `mhs-f1` | `wifi-mahasiswa-ftim` / `wifi-mahasiswa-fkp` | pool Server-PT per kampus |
| `mhs-f2` | `wifi-mahasiswa-ftds` / `wifi-mahasiswa-fpp` | pool Server-PT per kampus |
| `mhs-f3` | `wifi-mahasiswa-fmpl` / `wifi-mahasiswa-fapp` | pool Server-PT per kampus |
| `mhs-f4` | `wifi-mahasiswa-fbpi` / `wifi-mahasiswa-fkbm` | pool Server-PT per kampus |
| `pustaka` | `wifi-perpustakaan` | pool Server-PT |
| `asrama-int` | `wifi-asrama` | pool Server-PT Batam |
| `asrama-putra` | `wifi-asrama-putra` | pool Server-PT Tanjungpinang |
| `asrama-putri` | `wifi-asrama-putri` | pool Server-PT Tanjungpinang |

**IOS pool:**
```text
ip dhcp pool AP-UTAMA-VLAN95
 network 10.30.95.0 255.255.255.0
 default-router 10.30.95.1
 option 150 ip 10.30.99.20
 lease 0 8
exit
no ip dhcp pool AP_POOL
```
Lakukan hal yang sama untuk `AP-CADANGAN-VLAN99`.

> **Update 2026-12-12:** `AP-CADANGAN-VLAN99` sudah obsolete. Baseline PT memakai AP static VLAN 99 dan pool client `WIFI-FLAT-VLAN99`; pool AP produksi tetap `AP-UTAMA-VLAN95`.

**Server-PT:** buat pool baru dengan nama baru, Start IP dan mask sama, lalu hapus pool lama. Pool `serverPool` bawaan tidak dipakai.

## 5. Objek GUI yang Tidak Bisa Lewat CLI

| Objek | Tempat | Perubahan |
|---|---|---|
| Nama sistem WLC | GUI WLC | `Batam-WLC` / `Tanjungpinang-WLC` |
| Interface dinamis WLC | Controller → Interfaces | `wifi-mahasiswa-ftim`, dst. |
| AP Group | WLANs → Advanced → AP Groups | `grup-ap-ftim`, dst. |
| SSID/WLAN | WLANs | `Batam-Mahasiswa`, `Tanjungpinang-Mahasiswa`, dst. |
| Pool DHCP Server-PT | Services → DHCP | nama pool baru |
| DNS record | Services → DNS | tidak berubah (`3tima.test` dan record tetap) |

## 6. Verifikasi Tahap 2

1. Setiap ACL yang dipakai di `ip access-group`, `access-class`, atau `ipv6 traffic-filter` punya definisi di file yang sama.
2. Setiap pool yang dipakai punya definisi `ip dhcp pool` atau entri Server-PT.
3. Tidak ada rujukan nama lama di `cli-batam.md`, `cli-tanjungpinang.md`, startup config, atau paste package.
4. Urutan paste: definisi ACL/pool sebelum pemasangan; `no` lama setelah baru terpasang.
5. SSH dari PC pengelola jaringan berhasil; SSH dari PC fakultas ditolak.
6. `show running-config` menampilkan hostname baru dan kunci RSA baru.

## 7. Status eksekusi dan peringatan power cycle

Rename VLAN/ACL live 2026-12-12 sempat selesai dan diverifikasi, termasuk permit HSRP dan Po1 `SU/P`. Namun power cycle tanpa `write memory` mengembalikan sebagian device ke startup-config lama; WLC juga kembali ke default `192.168.1.1/28`. Karena itu:

- Jangan mengklaim rename live selesai tanpa cek ulang `show vlan brief` dan `show running-config | include ^ip access-list`.
- Sebelum power cycle: `write memory` di semua IOS device, terapkan config WLC, simpan project PT, dan cek `show startup-config`.
- Untuk rebuild, gunakan `04-Implementation/paste-package/` yang sudah memakai nama kanonik dan permit HSRP.
- Keputusan fallback wireless flat VLAN 99 dan status recovery ada di `07-Documentation/session-decisions-20261212.md`.
