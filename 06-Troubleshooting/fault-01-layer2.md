# FLT-01 - Kehilangan Konektivitas VLAN Lokal (Layer 2)

> **Status di lab:** Tutorial terdokumentasi. Ikuti langkah berurutan, ketik command persis seperti tertulis, dan ambil screenshot pada setiap langkah yang ditandai.

## 1. Ringkasan skenario

| Item | Nilai |
|---|---|
| ID | FLT-01 |
| Layer OSI | Layer 2 |
| Tingkat kesulitan | Mudah |
| Estimasi waktu | 20-25 menit |
| File `.pkt` | `FLT-01-fault.pkt` |
| Titik awal | PC-F1 dan AP-F1 kehilangan konektivitas ke VLAN lokal |
| Root cause yang disengaja | `Gi0/1` dan `Gi0/2` di ACC-F1 hanya mengizinkan VLAN 20, bukan `10,95,99,110` |
| Perbaikan | Kembalikan allowed VLAN pada kedua trunk ACC-F1 |

Tutorial ini memandu Anda dari gejala sampai verifikasi. Command perbaikan sudah diberikan pada Langkah 6.

## 2. Kondisi awal (Initial Condition)

Pada kondisi normal:

- PC-F1 terhubung ke `ACC-F1 FastEthernet0/11` pada VLAN 10.
- PC-F1 memperoleh alamat `10.30.10.21` sampai `10.30.10.254` dari DHCP server `10.30.70.10`.
- Gateway PC-F1 adalah `10.30.10.1` (HSRP virtual IP), DNS `10.30.70.10`.
- `ACC-F1 Gi0/1` menuju `CORE-SW1 F0/1` dan `ACC-F1 Gi0/2` menuju `CORE-SW2 F0/1`.
- Kedua trunk ACC-F1 memakai native VLAN `999` dan allowed VLAN `10,95,99,110`.
- AP-F1 berada pada VLAN 95 dan dapat mencapai WLC.
- WEB-SRV `10.30.70.12` dapat diakses dari PC-F1.

Nilai normal ini menjadi pembanding saat membaca output. Jangan mengubah konfigurasi sebelum Langkah 6.

## 3. Alur kerja troubleshooting langkah-demi-langkah

### 3.1 Langkah 1: Catat gejala dari PC-F1

- **Device:** PC-F1
- **Command/aksi:**

```text
! ===== PC-F1 =====
Desktop > Command Prompt
ipconfig /all
ping 10.30.10.1
ping 10.30.70.12
```

- **Expected output:**
  - `IPv4 Address` berada di `10.30.10.21-10.30.10.254`.
  - `Subnet Mask` `255.255.255.0`.
  - `Default Gateway` `10.30.10.1`.
  - `DNS Server` `10.30.70.10`.
  - Ping ke `10.30.10.1` dan `10.30.70.12` **gagal** dengan `Request timed out` atau `Destination host unreachable`.
  - Jika PC masih memegang lease lama, alamat tetap ada tetapi ping tetap gagal.
- **Jika output berbeda:** Jika ping gateway berhasil, PC-F1 tidak sedang mengalami FLT-01. Hentikan tutorial dan periksa apakah file `.pkt` yang dibuka sudah benar.
- **Evidence wajib:**
  > **EV-FLT-01-01-symptom-PC-F1-ipconfig-all.png** - simpan di `evidence/FLT-01/01-symptom/`. Harus terlihat: nama PC-F1, output `ipconfig /all`, dan hasil kedua ping.

### 3.2 Langkah 2: Periksa status port PC dan uplink ACC-F1

- **Device:** ACC-F1
- **Command/aksi:**

```text
! ===== ACC-F1 =====
enable
show interfaces status
show interfaces FastEthernet0/11
```

- **Expected output:**
  - `FastEthernet0/11` berstatus `connected`, VLAN `10`, dan `up/up`.
  - `GigabitEthernet0/1` dan `GigabitEthernet0/2` berstatus `connected`.
  - Tidak ada port yang `err-disabled` atau `administratively down`.
  - Jika F0/11 `notconnect`, masalahnya kabel/port, bukan skenario VLAN ini.
- **Jika output berbeda:** Jika uplink `notconnect`, periksa kabel atau port di Packet Tracer terlebih dahulu. Jangan lanjut ke Langkah 3 sebelum kedua uplink `connected`.
- **Evidence wajib:**
  > **EV-FLT-01-02-diagnosis-ACC-F1-show-interfaces-status.png** - simpan di `evidence/FLT-01/02-diagnosis/`. Harus terlihat: F0/11, Gi0/1, Gi0/2, status, dan VLAN.

### 3.3 Langkah 3: Temukan mismatch allowed VLAN pada trunk ACC-F1

- **Device:** ACC-F1
- **Command/aksi:**

```text
! ===== ACC-F1 =====
show vlan brief
show interfaces trunk
```

- **Expected output:**
  - `show vlan brief` tetap menampilkan VLAN `10`, `95`, `99`, dan `110` aktif.
  - F0/11 terdaftar pada VLAN 10.
  - Pada `show interfaces trunk`, native VLAN kedua trunk adalah `999`.
  - **Nilai yang menunjukkan masalah:** kolom `Vlans allowed on trunk` untuk `Gi0/1` dan `Gi0/2` hanya berisi `20`, bukan `10,95,99,110`.
  - `Vlans allowed and active` juga hanya menunjukkan VLAN 20.
- **Jika output berbeda:** Jika allowed VLAN sudah `10,95,99,110` pada kedua trunk, root cause bukan di sini. Lanjutkan ke Langkah 4 dan 5 untuk memeriksa core.
- **Evidence wajib:**
  > **EV-FLT-01-03-diagnosis-ACC-F1-show-interfaces-trunk.png** - simpan di `evidence/FLT-01/02-diagnosis/`. Harus terlihat: kedua trunk, native VLAN, `Vlans allowed on trunk`, dan `Vlans allowed and active`.

### 3.4 Langkah 4: Pastikan SVI dan HSRP VLAN 10 di core normal

- **Device:** CORE-SW1
- **Command/aksi:**

```text
! ===== CORE-SW1 =====
show ip interface brief
show ip interface Vlan10
show standby brief
```

- **Expected output:**
  - `Vlan10` berstatus `up/up` dengan alamat `10.30.10.2`.
  - `FastEthernet0/24` berstatus `up/up` dengan alamat `10.30.100.1`.
  - `show standby brief` menampilkan group `10`, virtual IP `10.30.10.1`, prioritas `110`, dan state `Active` di CORE-SW1.
  - Tidak ada masalah IP/HSRP di core; ini membuktikan gangguan berada di jalur Layer 2 ACC-F1.
- **Jika output berbeda:** Jika `Vlan10` down atau HSRP tidak Active, catat sebagai temuan tambahan dan jangan mengubah trunk ACC-F1 sebelum masalah core dipahami.
- **Evidence wajib:**
  > **EV-FLT-01-04-diagnosis-CORE-SW1-show-ip-interface-brief.png** - simpan di `evidence/FLT-01/02-diagnosis/`. Harus terlihat: Vlan10, F0/24, dan interface uplink utama.

### 3.5 Langkah 5: Bandingkan sisi core dan access

- **Device:** CORE-SW1
- **Command/aksi:**

```text
! ===== CORE-SW1 =====
show cdp neighbors
show interfaces trunk
```

- **Expected output:**
  - CDP menampilkan `ACC-F1` sebagai tetangga pada `FastEthernet0/1`.
  - Trunk `F0/1` di CORE-SW1 memakai native VLAN `999` dan allowed VLAN `10,95,99,110`.
  - Perbandingan ini menunjukkan core sudah benar; satu-satunya mismatch ada pada allowed VLAN di ACC-F1.
- **Jika output berbeda:** Jika core juga hanya mengizinkan VLAN 20, perbaiki kedua sisi pada Langkah 6. Jika CDP tidak muncul, periksa kabel/port sebelum menyimpulkan fault VLAN.
- **Evidence wajib:**
  > **EV-FLT-01-05-diagnosis-CORE-SW1-show-cdp-neighbors.png** - simpan di `evidence/FLT-01/02-diagnosis/`. Harus terlihat: nama tetangga ACC-F1 dan port F0/1.

### 3.6 Langkah 6: Perbaiki allowed VLAN pada kedua trunk ACC-F1

- **Device:** ACC-F1
- **Fix command:**

```text
! ===== ACC-F1 =====
enable
configure terminal
interface GigabitEthernet0/1
 switchport trunk allowed vlan 10,95,99,110
 exit
interface GigabitEthernet0/2
 switchport trunk allowed vlan 10,95,99,110
 exit
end
show interfaces trunk
```

- **Expected output:**
  - Kedua command diterima tanpa `% Invalid input`.
  - Setelah `end`, `show interfaces trunk` menampilkan `Vlans allowed on trunk` berisi `10,95,99,110` pada Gi0/1 dan Gi0/2.
  - Native VLAN tetap `999`; tidak ada VLAN lain yang ditambahkan.
- **Kriteria lulus:**
  - Kedua trunk mengizinkan VLAN `10,95,99,110`.
  - VLAN `10` aktif dan F0/11 tetap berada di VLAN 10.
- **Jika output berbeda:** Jika hanya satu trunk yang berubah, ulangi command pada interface yang belum diperbaiki. Jika command ditolak, periksa nama interface dengan `show interfaces status`.
- **Evidence wajib:**
  > **EV-FLT-01-06-fix-ACC-F1-show-interfaces-trunk.png** - simpan di `evidence/FLT-01/03-fix/`. Harus terlihat: command yang Anda ketik dan output `show interfaces trunk` sesudahnya.

### 3.7 Langkah 7: Verifikasi konfigurasi trunk setelah fix

- **Device:** ACC-F1 dan CORE-SW1
- **Command verifikasi:**

```text
! ===== ACC-F1 =====
show interfaces trunk
show vlan brief
! ===== CORE-SW1 =====
show interfaces trunk
```

- **Expected output:**
  - Kedua trunk ACC-F1 dan trunk CORE-SW1 `F0/1` menampilkan allowed VLAN `10,95,99,110`.
  - Native VLAN `999`.
  - VLAN 10 aktif dan F0/11 tetap pada VLAN 10.
  - Tidak ada port yang menjadi `err-disabled` setelah perubahan.
- **Kriteria lulus:** Semua nilai di atas terpenuhi pada kedua sisi.
- **Jika output berbeda:** Jika allowed VLAN benar tetapi VLAN 10 tidak aktif, periksa database VLAN. Jika trunk kembali ke VLAN 20, ulangi Langkah 6 dan pastikan tidak ada konfigurasi lain yang menimpa.
- **Evidence wajib:**
  > **EV-FLT-01-07-after-ACC-F1-show-interfaces-trunk.png** - simpan di `evidence/FLT-01/04-after/`. Harus terlihat: kedua trunk dan allowed VLAN setelah fix.

### 3.8 Langkah 8: Uji konektivitas pengguna setelah fix

- **Device:** PC-F1
- **Command/aksi:**

```text
! ===== PC-F1 =====
ipconfig /all
ping 10.30.10.1
ping 10.30.70.12
ping 10.30.70.10
```

- **Expected output:**
  - PC-F1 memiliki alamat VLAN 10, gateway `10.30.10.1`, dan DNS `10.30.70.10`.
  - Ping gateway, WEB-SRV, dan DHCP/DNS server berhasil.
  - Jika AP-F1 tersedia, AP pada VLAN 95 kembali dapat mencapai WLC.
- **Kriteria lulus:** Ketiga ping berhasil dan tidak ada perubahan VLAN/port lain.
- **Jika output berbeda:** Jika gateway berhasil tetapi WEB-SRV gagal, lanjutkan pemeriksaan L3/ACL secara terpisah. Jika AP VLAN95 masih gagal, periksa kembali allowed VLAN 95 pada trunk.
- **Evidence wajib:**
  > **EV-FLT-01-08-after-PC-F1-ping-gateway.png** - simpan di `evidence/FLT-01/04-after/`. Harus terlihat: `ipconfig`, ping gateway, dan hasil ping WEB-SRV.

## 4. Alur gejala -> cek -> temuan -> fix -> verifikasi

```text
GEJALA
  PC-F1/AP-F1 tidak dapat menjangkau VLAN lokal
    |
    v
CEK 1 - PC-F1 ipconfig/ping
  IP VLAN10 ada, gateway 10.30.10.1, ping gagal
    |
    v
CEK 2 - ACC-F1 status port
  F0/11 up VLAN10, kedua uplink connected
    |
    v
CEK 3 - ACC-F1 trunk
  TEMUAN: allowed VLAN hanya 20, bukan 10,95,99,110
    |
    v
CEK 4 - CORE-SW1 SVI/HSRP
  Vlan10 up, HSRP Active, core sehat
    |
    v
FIX - ACC-F1
  switchport trunk allowed vlan 10,95,99,110 pada Gi0/1 dan Gi0/2
    |
    v
VERIFIKASI
  show interfaces trunk -> 10,95,99,110
  PC-F1 ping gateway/WEB/DNS -> berhasil
```

## 5. Checklist evidence

| No | Nama file | Langkah | Stage | Device | Command/Aksi | Harus terlihat | Sudah? |
|---:|---|---:|---|---|---|---|---|
| 1 | `EV-FLT-01-01-symptom-PC-F1-ipconfig-all.png` | 1 | 01-symptom | PC-F1 | `ipconfig /all`, ping gateway/WEB | IP, gateway, DNS, ping gagal | [ ] |
| 2 | `EV-FLT-01-02-diagnosis-ACC-F1-show-interfaces-status.png` | 2 | 02-diagnosis | ACC-F1 | `show interfaces status` | F0/11 VLAN10, uplink connected | [ ] |
| 3 | `EV-FLT-01-03-diagnosis-ACC-F1-show-interfaces-trunk.png` | 3 | 02-diagnosis | ACC-F1 | `show interfaces trunk` | allowed VLAN hanya 20 | [ ] |
| 4 | `EV-FLT-01-04-diagnosis-CORE-SW1-show-ip-interface-brief.png` | 4 | 02-diagnosis | CORE-SW1 | `show ip interface brief` | Vlan10 dan F0/24 up | [ ] |
| 5 | `EV-FLT-01-05-diagnosis-CORE-SW1-show-cdp-neighbors.png` | 5 | 02-diagnosis | CORE-SW1 | `show cdp neighbors` | ACC-F1 pada F0/1 | [ ] |
| 6 | `EV-FLT-01-06-fix-ACC-F1-show-interfaces-trunk.png` | 6 | 03-fix | ACC-F1 | fix command + `show interfaces trunk` | command dan allowed VLAN baru | [ ] |
| 7 | `EV-FLT-01-07-after-ACC-F1-show-interfaces-trunk.png` | 7 | 04-after | ACC-F1 | `show interfaces trunk` | 10,95,99,110 di kedua trunk | [ ] |
| 8 | `EV-FLT-01-08-after-PC-F1-ping-gateway.png` | 8 | 04-after | PC-F1 | `ipconfig`, ping gateway/WEB | ping berhasil | [ ] |

## 6. Laporan

### 6.1 Initial Condition

Sebelum fault, PC-F1 terhubung ke ACC-F1 F0/11 pada VLAN 10 dan memperoleh alamat dari DHCP server `10.30.70.10`. Gateway PC-F1 adalah HSRP virtual IP `10.30.10.1`; DNS `10.30.70.10`. ACC-F1 memiliki dua trunk, yaitu Gi0/1 ke CORE-SW1 F0/1 dan Gi0/2 ke CORE-SW2 F0/1. Kedua trunk memakai native VLAN 999 dan mengizinkan VLAN `10,95,99,110`. AP-F1 pada VLAN 95 dapat mencapai WLC, dan WEB-SRV `10.30.70.12` dapat diakses dari PC-F1.

### 6.2 Symptom

Gejala yang terlihat adalah PC-F1 dan AP-F1 kehilangan konektivitas ke VLAN lokal. PC-F1 masih dapat menampilkan alamat IPv4 VLAN 10 jika lease lama masih ada, tetapi ping ke gateway `10.30.10.1` dan WEB-SRV `10.30.70.12` gagal. AP-F1 tidak dapat mencapai WLC. Gejala ini muncul pada seluruh endpoint di ACC-F1 karena kedua trunk ke core tidak lagi membawa VLAN yang dibutuhkan.

[Observasi aktual: tulis alamat IP PC-F1, hasil ping, dan waktu pengambilan screenshot.]

### 6.3 Evidence Collected

![Symptom PC-F1](evidence/FLT-01/01-symptom/EV-FLT-01-01-symptom-PC-F1-ipconfig-all.png)

*Gambar 1. IP configuration dan ping PC-F1 saat gejala muncul.*

![Status interface ACC-F1](evidence/FLT-01/02-diagnosis/EV-FLT-01-02-diagnosis-ACC-F1-show-interfaces-status.png)

*Gambar 2. Status port access dan uplink ACC-F1.*

![Trunk ACC-F1](evidence/FLT-01/02-diagnosis/EV-FLT-01-03-diagnosis-ACC-F1-show-interfaces-trunk.png)

*Gambar 3. Allowed VLAN pada kedua trunk ACC-F1.*

![SVI CORE-SW1](evidence/FLT-01/02-diagnosis/EV-FLT-01-04-diagnosis-CORE-SW1-show-ip-interface-brief.png)

*Gambar 4. Status SVI dan interface routed CORE-SW1.*

![CDP neighbor](evidence/FLT-01/02-diagnosis/EV-FLT-01-05-diagnosis-CORE-SW1-show-cdp-neighbors.png)

*Gambar 5. Tetangga CDP pada port uplink CORE-SW1.*

![Perbaikan trunk](evidence/FLT-01/03-fix/EV-FLT-01-06-fix-ACC-F1-show-interfaces-trunk.png)

*Gambar 6. Command perbaikan dan trunk setelah perbaikan.*

![Verifikasi trunk](evidence/FLT-01/04-after/EV-FLT-01-07-after-ACC-F1-show-interfaces-trunk.png)

*Gambar 7. Verifikasi allowed VLAN setelah perbaikan.*

![Verifikasi ping](evidence/FLT-01/04-after/EV-FLT-01-08-after-PC-F1-ping-gateway.png)

*Gambar 8. Ping gateway dan WEB-SRV setelah perbaikan.*

### 6.4 Diagnostic Procedure

1. Dari PC-F1, jalankan `ipconfig /all` dan ping gateway/WEB-SRV. Hasil yang ditemukan: alamat VLAN 10 ada, gateway `10.30.10.1`, tetapi kedua ping gagal.
2. Dari ACC-F1, jalankan `show interfaces status` dan `show interfaces FastEthernet0/11`. Hasil: F0/11 `connected` pada VLAN 10, Gi0/1 dan Gi0/2 `connected`.
3. Dari ACC-F1, jalankan `show vlan brief` dan `show interfaces trunk`. Hasil: VLAN 10/95/99/110 ada di database, tetapi `Vlans allowed on trunk` hanya `20` pada kedua trunk.
4. Dari CORE-SW1, jalankan `show ip interface brief`, `show ip interface Vlan10`, dan `show standby brief`. Hasil: Vlan10 `up/up` `10.30.10.2`, HSRP group 10 Active dengan vIP `10.30.10.1`.
5. Dari CORE-SW1, jalankan `show cdp neighbors` dan `show interfaces trunk`. Hasil: ACC-F1 terlihat pada F0/1 dan trunk core mengizinkan `10,95,99,110`. Mismatch terisolasi pada ACC-F1.
6. Perbaiki kedua trunk ACC-F1 dengan `switchport trunk allowed vlan 10,95,99,110`.
7. Verifikasi dengan `show interfaces trunk` pada ACC-F1 dan CORE-SW1, lalu uji ping dari PC-F1.

[Observasi aktual: tempelkan nilai output yang Anda lihat pada setiap langkah.]

### 6.5 Diagnostic Hypothesis

Hipotesis yang diuji: konektivitas VLAN 10/95/99/110 terputus karena kedua trunk ACC-F1 hanya mengizinkan VLAN 20. Bukti pendukung: `show vlan brief` menunjukkan VLAN 10/95/99/110 ada, port F0/11 berada di VLAN 10, SVI dan HSRP core normal, tetapi `show interfaces trunk` di ACC-F1 hanya mengizinkan VLAN 20 pada Gi0/1 dan Gi0/2. Bukti yang menolak hipotesis DHCP/server: PC masih memiliki alamat VLAN 10 dan gateway yang benar, sehingga masalah bukan pada DHCP.

### 6.6 Root Cause

`ACC-F1 GigabitEthernet0/1` dan `GigabitEthernet0/2` dikonfigurasi dengan `switchport trunk allowed vlan 20`, sehingga VLAN 10, 95, 99, dan 110 tidak dibawa oleh trunk. Akibatnya PC-F1 dan AP-F1 tidak dapat menjangkau gateway, WEB-SRV, atau WLC.

### 6.7 Corrective Action and Verification

Perbaikan dilakukan pada ACC-F1:

```text
! ===== ACC-F1 =====
enable
configure terminal
interface GigabitEthernet0/1
 switchport trunk allowed vlan 10,95,99,110
 exit
interface GigabitEthernet0/2
 switchport trunk allowed vlan 10,95,99,110
 exit
end
```

Verifikasi:

1. `show interfaces trunk` di ACC-F1 dan CORE-SW1 harus menampilkan allowed VLAN `10,95,99,110` dan native VLAN `999`.
2. `show vlan brief` harus menampilkan VLAN 10 aktif dengan F0/11.
3. Dari PC-F1, `ipconfig /all` harus menampilkan gateway `10.30.10.1` dan DNS `10.30.70.10`.
4. Ping `10.30.10.1`, `10.30.70.12`, dan `10.30.70.10` harus berhasil.
5. AP-F1 pada VLAN 95 harus kembali dapat mencapai WLC.

Kriteria lulus: seluruh ping berhasil, kedua trunk membawa VLAN yang benar, dan tidak ada VLAN/port lain yang berubah.

### 6.8 Lesson Learned

Perubahan allowed VLAN pada satu sisi trunk harus selalu diverifikasi pada kedua arah dan kedua uplink. `show vlan brief` saja tidak cukup karena VLAN bisa ada di database tetapi tidak diizinkan melewati trunk. Gunakan `show interfaces trunk` untuk membandingkan `Vlans allowed on trunk` dan `Vlans allowed and active`, lalu uji dari PC dan AP setelah perubahan. Perubahan trunk juga dapat memutus akses SSH manajemen; gunakan console/CLI Packet Tracer bila perlu.

## 7. Checklist kelengkapan dokumentasi

| No | Item | Kriteria | Status |
|---:|---|---|---|
| 1 | Identitas skenario | ID, file `.pkt`, dan titik awal terisi | [ ] |
| 2 | Initial Condition | Menjelaskan kondisi normal VLAN 10, trunk, DHCP, dan HSRP | [ ] |
| 3 | Symptom | Menuliskan gejala aktual dan nilai IP/ping yang diamati | [ ] |
| 4 | Evidence Langkah 1-5 | Lima screenshot diagnosis ada dan nama sesuai | [ ] |
| 5 | Evidence fix | Screenshot command fix dan output setelahnya ada | [ ] |
| 6 | Evidence verifikasi | Screenshot trunk dan ping setelah fix ada | [ ] |
| 7 | Diagnostic Procedure | Urutan command dan temuan dijelaskan | [ ] |
| 8 | Root Cause | Menyebut allowed VLAN 20 pada kedua trunk ACC-F1 | [ ] |
| 9 | Corrective Action | Command fix ditulis lengkap dan alasannya jelas | [ ] |
| 10 | Verification | Kriteria lulus dan hasil aktual dicatat | [ ] |
| 11 | Gambar di laporan | Semua gambar muncul di section 6.3 dengan caption | [ ] |
| 12 | Keamanan | Tidak ada password/secret/running-config mentah | [ ] |
