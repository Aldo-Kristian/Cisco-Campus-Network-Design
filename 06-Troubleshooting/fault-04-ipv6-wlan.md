# FLT-04 - Klien VLAN10 Tidak Mendapat Alamat IPv6 (IPv6/SLAAC)

> **Status di lab:** **Tutorial available.** Ikuti langkah berurutan, ketik command persis seperti tertulis, dan ambil screenshot pada setiap langkah yang ditandai.

## 1. Ringkasan skenario

| Item | Nilai |
|---|---|
| ID | FLT-04 |
| Layer OSI | Layer 3 / IPv6 |
| Tingkat kesulitan | Sedang |
| Estimasi waktu | 20-25 menit |
| File `.pkt` | `FLT-04-fault.pkt` |
| Titik awal | Batam-PC-FTIM mendapat IPv4, tetapi tidak mendapat alamat IPv6/SLAAC |
| Root cause yang disengaja | `ipv6 address 2001:DB8:3000:10::1/64` dihapus dari `Vlan10` Batam-Core-1 |
| Perbaikan | Kembalikan alamat IPv6 pada SVI VLAN 10 Batam-Core-1 |

> **Status di lab:** WLAN **tidak di-scope: AP/WLC belum terbukti join** pada baseline. Fokus hanya IPv6 VLAN10.

## 2. Kondisi awal (Initial Condition)

Pada kondisi normal:

- Batam-PC-FTIM mendapatkan IPv4 dari DHCP dan alamat IPv6 melalui SLAAC.
- Prefix IPv6 VLAN 10 adalah `2001:DB8:3000:10::/64`.
- Batam-Core-1 `Vlan10` memiliki `2001:DB8:3000:10::1/64` dan mengirim Router Advertisement.
- Batam-Core-2 `Vlan10` memiliki `2001:DB8:3000:10::2/64` dengan `ipv6 nd ra suppress`.
- SDM template kedua core adalah `dual-ipv4-and-ipv6 default`.
- ACL `ACL-IPV6-KLIEN-MASUK` mengizinkan ICMPv6, DHCPv6, dan menolak IPv6 lain.
- IPv6 hanya diterapkan pada VLAN 10-60; VLAN 95, 99, 110, dan VLAN baru tetap IPv4-only.

## 3. Alur kerja troubleshooting langkah-demi-langkah

### 3.1 Langkah 1: Catat gejala IPv6 dari Batam-PC-FTIM

- **Device:** Batam-PC-FTIM
- **Command/aksi:**

```text
! ===== Batam-PC-FTIM =====
Desktop > Command Prompt
ipconfig /all
ping 10.30.10.1
ping 2001:DB8:3000:10::1
```

- **Expected output:**
  - IPv4 normal: alamat `10.30.10.21-10.30.10.254`, gateway `10.30.10.1`.
  - **Nilai yang menunjukkan masalah:** IPv6 hanya menampilkan link-local `FE80::...`; tidak ada alamat global `2001:DB8:3000:10::/64` dan tidak ada IPv6 default gateway.
  - Ping IPv4 gateway berhasil; ping IPv6 gateway gagal (`Destination host unreachable` atau `Request timed out`).
- **Jika output berbeda:** Jika IPv4 juga gagal, ini bukan fokus IPv6. Periksa L1/L2/DHCP terlebih dahulu.
- **Evidence wajib:**
  > **EV-FLT-04-01-symptom-Batam-PC-FTIM-ipconfig-all.png** - simpan di `evidence/FLT-04/01-symptom/`. Harus terlihat: IPv4 normal, IPv6 hanya link-local, dan hasil ping IPv4/IPv6.

### 3.2 Langkah 2: Periksa port access Batam-PC-FTIM

- **Device:** Batam-Access-FTIM
- **Command/aksi:**

```text
! ===== Batam-Access-FTIM =====
enable
show interfaces status
show interfaces FastEthernet0/11
```

- **Expected output:**
  - F0/11 `connected`, VLAN `10`, `up/up`.
  - Tidak ada `err-disabled`.
  - Kedua uplink `connected`.
- **Jika output berbeda:** Jika F0/11 berada di VLAN lain, perbaiki port access terlebih dahulu. SLAAC tidak akan bekerja jika PC berada di VLAN yang salah.
- **Evidence wajib:**
  > **EV-FLT-04-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png** - simpan di `evidence/FLT-04/02-diagnosis/`. Harus terlihat: F0/11, VLAN 10, dan status uplink.

### 3.3 Langkah 3: Pastikan VLAN 10 aktif dan dibawa trunk

- **Device:** Batam-Access-FTIM
- **Command/aksi:**

```text
! ===== Batam-Access-FTIM =====
show vlan brief
show interfaces trunk
```

- **Expected output:**
  - VLAN `10` aktif dan F0/11 berada di VLAN 10.
  - Kedua trunk mengizinkan VLAN `10,95,99,110`.
  - Native VLAN `999`.
- **Jika output berbeda:** Jika VLAN 10 tidak ada di trunk, perbaiki trunk terlebih dahulu. RA IPv6 tidak dapat mencapai PC jika VLAN 10 tidak dibawa.
- **Evidence wajib:**
  > **EV-FLT-04-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png** - simpan di `evidence/FLT-04/02-diagnosis/`. Harus terlihat: VLAN 10 dan F0/11.

### 3.4 Langkah 4: Temukan alamat IPv6 yang hilang di Batam-Core-1

- **Device:** Batam-Core-1
- **Command/aksi:**

```text
! ===== Batam-Core-1 =====
show ipv6 interface brief
show sdm prefer
```

- **Expected output:**
  - `Vlan10` `up/up`, tetapi **tidak** menampilkan alamat global `2001:DB8:3000:10::1/64`.
  - `Vlan20` dan VLAN IPv6 lain tetap memiliki alamat global.
  - `show sdm prefer` menampilkan `dual-ipv4-and-ipv6 default`.
  - Nilai yang menunjukkan masalah: alamat global VLAN 10 hilang, bukan masalah SDM.
- **Jika output berbeda:** Jika alamat global VLAN 10 ada, lanjutkan ke Langkah 5 untuk memeriksa RA/ACL. Jika SDM bukan dual, catat `[VERIFY-PT]` dan periksa desain.
- **Evidence wajib:**
  > **EV-FLT-04-04-diagnosis-Batam-Core-1-show-ipv6-interface-brief.png** - simpan di `evidence/FLT-04/02-diagnosis/`. Harus terlihat: Vlan10 tanpa alamat global dan status interface lain.

### 3.5 Langkah 5: Pastikan RA berhenti dan ACL bukan penyebabnya

- **Device:** Batam-Core-1
- **Command/aksi:**

```text
! ===== Batam-Core-1 =====
show ipv6 interface Vlan10
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
[VERIFY-PT] Jika command ACL tidak menerima nama, gunakan `show ipv6 access-list`.
```

- **Expected output:**
  - `Vlan10` menampilkan link-local, tetapi tidak ada global unicast `2001:DB8:3000:10::1/64`.
  - Tidak ada baris `ND router advertisements are sent`; RA tidak dikirim karena alamat global hilang.
  - ACL `ACL-IPV6-KLIEN-MASUK` tetap ada dan mengizinkan `icmp`, `udp eq 546/547`, lalu `deny ipv6 any any`.
  - Ini membuktikan ACL bukan penyebab utama.
- **Jika output berbeda:** Jika alamat global ada dan RA dikirim tetapi PC tetap tidak mendapat alamat, periksa setting IPv6 PC (Automatic) dan `show ipv6 neighbors`.
- **Evidence wajib:**
  > **EV-FLT-04-05-diagnosis-Batam-Core-1-show-ipv6-interface-vlan10.png** - simpan di `evidence/FLT-04/02-diagnosis/`. Harus terlihat: alamat/link-local, status RA, dan inbound ACL.

### 3.6 Langkah 6: Kembalikan alamat IPv6 pada Vlan10 Batam-Core-1

- **Device:** Batam-Core-1
- **Fix command:**

```text
! ===== Batam-Core-1 =====
enable
configure terminal
interface Vlan10
 ipv6 address 2001:DB8:3000:10::1/64
 exit
end
show ipv6 interface Vlan10
```

- **Expected output:**
  - Command diterima tanpa `% Invalid input`.
  - `show ipv6 interface Vlan10` menampilkan alamat global `2001:DB8:3000:10::1/64`.
  - Status RA kembali `ND router advertisements are sent`.
- **Kriteria lulus:**
  - Alamat global VLAN 10 kembali.
  - IPv4 dan VLAN lain tidak berubah.
- **Jika output berbeda:** Jika command ditolak, periksa `show sdm prefer` dan `ipv6 unicast-routing`. Jika alamat muncul tetapi RA tetap suppressed, periksa konfigurasi RA pada SVI.
- **Evidence wajib:**
  > **EV-FLT-04-06-fix-Batam-Core-1-show-ipv6-interface-vlan10.png** - simpan di `evidence/FLT-04/03-fix/`. Harus terlihat: command fix dan alamat global setelahnya.

### 3.7 Langkah 7: Verifikasi SVI dan RA Batam-Core-1

- **Device:** Batam-Core-1
- **Command verifikasi:**

```text
! ===== Batam-Core-1 =====
show ipv6 interface brief
show ipv6 interface Vlan10
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
```

- **Expected output:**
  - `Vlan10` menampilkan `2001:DB8:3000:10::1/64`.
  - RA dikirim dengan interval normal.
  - Inbound ACL `ACL-IPV6-KLIEN-MASUK` tetap terpasang.
  - IPv4 `10.30.10.2/24` dan HSRP tidak berubah.
- **Kriteria lulus:** Alamat global, RA, dan ACL sesuai desain.
- **Jika output berbeda:** Jika alamat muncul tetapi RA tidak, periksa `ipv6 nd ra suppress` pada Batam-Core-1 (tidak boleh ada untuk VLAN 10). Jika ACL hilang, pasang kembali sesuai desain.
- **Evidence wajib:**
  > **EV-FLT-04-07-after-Batam-Core-1-show-ipv6-interface-vlan10.png** - simpan di `evidence/FLT-04/04-after/`. Harus terlihat: alamat global, status RA, dan inbound ACL.

### 3.8 Langkah 8: Uji SLAAC dan konektivitas IPv6 dari Batam-PC-FTIM

- **Device:** Batam-PC-FTIM
- **Command/aksi:**

```text
! ===== Batam-PC-FTIM =====
ipconfig /all
ping 2001:DB8:3000:10::1
ping 10.30.10.1
```

- **Expected output:**
  - Batam-PC-FTIM mendapatkan alamat global `2001:DB8:3000:10::/64`.
  - IPv6 default gateway berasal dari RA.
  - Ping IPv6 gateway `2001:DB8:3000:10::1` berhasil.
  - IPv4 gateway tetap berhasil.
- **Kriteria lulus:** Alamat dan gateway IPv6 muncul, ping IPv6 berhasil, IPv4 tidak berubah.
- **Jika output berbeda:** Tunggu 30-60 detik agar RA berikutnya diterima, lalu jalankan `ipconfig /renew` atau nonaktifkan/aktifkan ulang IPv6 PC. Jika alamat muncul tetapi ping gagal, periksa ACL/route IPv6.
- **Evidence wajib:**
  > **EV-FLT-04-08-after-Batam-PC-FTIM-ping-ipv6-gateway.png** - simpan di `evidence/FLT-04/04-after/`. Harus terlihat: alamat/gateway IPv6, ping IPv6, dan ping IPv4.

## 4. Alur gejala -> cek -> temuan -> fix -> verifikasi

```text
GEJALA
  IPv4 normal, IPv6/SLAAC hilang
    |
    v
CEK 1 - Batam-PC-FTIM ipconfig/ping
  Hanya link-local, ping IPv6 gateway gagal
    |
    v
CEK 2 - Batam-Access-FTIM port
  F0/11 up VLAN10
    |
    v
CEK 3 - Batam-Access-FTIM VLAN/trunk
  VLAN10 aktif dan dibawa trunk
    |
    v
CEK 4 - Batam-Core-1 show ipv6 interface brief
  TEMUAN: Vlan10 tidak punya alamat global
    |
    v
CEK 5 - Batam-Core-1 show ipv6 interface Vlan10
  RA tidak dikirim; ACL ACL-IPV6-KLIEN-MASUK normal
    |
    v
FIX - Batam-Core-1
  ipv6 address 2001:DB8:3000:10::1/64 pada Vlan10
    |
    v
VERIFIKASI
  show ipv6 interface Vlan10 -> alamat + RA
  Batam-PC-FTIM ipconfig -> alamat global + default gateway
  ping 2001:DB8:3000:10::1 -> berhasil
```

## 5. Checklist evidence

| No | Nama file | Langkah | Stage | Device | Command/Aksi | Harus terlihat | Sudah? |
|---:|---|---:|---|---|---|---|---|
| 1 | `EV-FLT-04-01-symptom-Batam-PC-FTIM-ipconfig-all.png` | 1 | 01-symptom | Batam-PC-FTIM | `ipconfig /all`, ping IPv4/IPv6 | IPv6 hanya link-local | [ ] |
| 2 | `EV-FLT-04-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png` | 2 | 02-diagnosis | Batam-Access-FTIM | `show interfaces status` | F0/11 VLAN10 up | [ ] |
| 3 | `EV-FLT-04-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png` | 3 | 02-diagnosis | Batam-Access-FTIM | `show vlan brief` | VLAN10, F0/11 | [ ] |
| 4 | `EV-FLT-04-04-diagnosis-Batam-Core-1-show-ipv6-interface-brief.png` | 4 | 02-diagnosis | Batam-Core-1 | `show ipv6 interface brief` | Vlan10 tanpa global | [ ] |
| 5 | `EV-FLT-04-05-diagnosis-Batam-Core-1-show-ipv6-interface-vlan10.png` | 5 | 02-diagnosis | Batam-Core-1 | `show ipv6 interface Vlan10` | RA tidak dikirim, ACL normal | [ ] |
| 6 | `EV-FLT-04-06-fix-Batam-Core-1-show-ipv6-interface-vlan10.png` | 6 | 03-fix | Batam-Core-1 | fix + `show ipv6 interface Vlan10` | alamat global kembali | [ ] |
| 7 | `EV-FLT-04-07-after-Batam-Core-1-show-ipv6-interface-vlan10.png` | 7 | 04-after | Batam-Core-1 | `show ipv6 interface Vlan10` | alamat + RA + ACL | [ ] |
| 8 | `EV-FLT-04-08-after-Batam-PC-FTIM-ping-ipv6-gateway.png` | 8 | 04-after | Batam-PC-FTIM | `ipconfig`, ping IPv6/IPv4 | alamat/gateway + ping sukses | [ ] |

## 6. Laporan

### 6.1 Initial Condition

Sebelum fault, Batam-PC-FTIM mendapatkan IPv4 dari DHCP dan IPv6 melalui SLAAC. Batam-Core-1 `Vlan10` memiliki `2001:DB8:3000:10::1/64` dan mengirim Router Advertisement; Batam-Core-2 `Vlan10` memiliki `2001:DB8:3000:10::2/64` dengan RA suppressed. SDM kedua core `dual-ipv4-and-ipv6 default`, dan ACL `ACL-IPV6-KLIEN-MASUK` terpasang inbound pada VLAN 10. Batam-PC-FTIM dapat ping gateway IPv6 `2001:DB8:3000:10::1` dan gateway IPv4 `10.30.10.1`.

### 6.2 Symptom

Batam-PC-FTIM tetap mendapatkan IPv4 dan dapat ping gateway IPv4, tetapi tidak mendapatkan alamat IPv6 global. `ipconfig /all` hanya menampilkan link-local `FE80::...` dan tidak ada IPv6 default gateway. Ping ke `2001:DB8:3000:10::1` gagal. Gejala ini khusus IPv6 VLAN 10; IPv4 dan VLAN lain tidak terganggu.

[Observasi aktual: tulis alamat IPv6 yang muncul, status gateway, dan hasil ping.]

### 6.3 Evidence Collected

![Symptom IPv6](evidence/FLT-04/01-symptom/EV-FLT-04-01-symptom-Batam-PC-FTIM-ipconfig-all.png)

*Gambar 1. IPv4 dan IPv6 Batam-PC-FTIM saat gejala muncul.*

![Port access](evidence/FLT-04/02-diagnosis/EV-FLT-04-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png)

*Gambar 2. Status port access Batam-PC-FTIM.*

![VLAN access](evidence/FLT-04/02-diagnosis/EV-FLT-04-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png)

*Gambar 3. VLAN dan port access Batam-Access-FTIM.*

![IPv6 brief](evidence/FLT-04/02-diagnosis/EV-FLT-04-04-diagnosis-Batam-Core-1-show-ipv6-interface-brief.png)

*Gambar 4. Alamat IPv6 pada Batam-Core-1.*

![RA dan ACL](evidence/FLT-04/02-diagnosis/EV-FLT-04-05-diagnosis-Batam-Core-1-show-ipv6-interface-vlan10.png)

*Gambar 5. Detail RA dan ACL Vlan10.*

![Perbaikan IPv6](evidence/FLT-04/03-fix/EV-FLT-04-06-fix-Batam-Core-1-show-ipv6-interface-vlan10.png)

*Gambar 6. Command perbaikan dan alamat IPv6 setelahnya.*

![Verifikasi IPv6](evidence/FLT-04/04-after/EV-FLT-04-07-after-Batam-Core-1-show-ipv6-interface-vlan10.png)

*Gambar 7. Verifikasi alamat, RA, dan ACL setelah perbaikan.*

![Verifikasi ping](evidence/FLT-04/04-after/EV-FLT-04-08-after-Batam-PC-FTIM-ping-ipv6-gateway.png)

*Gambar 8. Ping gateway IPv6 setelah perbaikan.*

### 6.4 Diagnostic Procedure

1. Dari Batam-PC-FTIM, jalankan `ipconfig /all`, ping gateway IPv4, dan ping gateway IPv6. Hasil: IPv4 normal, IPv6 hanya link-local, ping IPv6 gagal.
2. Dari Batam-Access-FTIM, jalankan `show interfaces status` dan `show interfaces FastEthernet0/11`. Hasil: F0/11 `connected` VLAN 10.
3. Dari Batam-Access-FTIM, jalankan `show vlan brief` dan `show interfaces trunk`. Hasil: VLAN 10 aktif dan dibawa trunk.
4. Dari Batam-Core-1, jalankan `show ipv6 interface brief` dan `show sdm prefer`. Hasil: Vlan10 tidak memiliki alamat global; SDM dual.
5. Dari Batam-Core-1, jalankan `show ipv6 interface Vlan10` dan `show ipv6 access-list ACL-IPV6-KLIEN-MASUK`. Hasil: tidak ada global address, RA tidak dikirim, ACL normal.
6. Kembalikan alamat `2001:DB8:3000:10::1/64` pada Vlan10 Batam-Core-1.
7. Verifikasi alamat, RA, dan ACL di Batam-Core-1.
8. Dari Batam-PC-FTIM, periksa SLAAC dan ping gateway IPv6/IPv4.

[Observasi aktual: tempelkan nilai output yang Anda lihat pada setiap langkah.]

### 6.5 Diagnostic Hypothesis

Hipotesis yang diuji: Batam-PC-FTIM tidak mendapatkan alamat IPv6 karena Batam-Core-1 Vlan10 kehilangan alamat global IPv6, sehingga Router Advertisement tidak dikirim. Bukti pendukung: IPv4 normal, VLAN/trunk normal, SDM dual, ACL `ACL-IPV6-KLIEN-MASUK` normal, tetapi `show ipv6 interface Vlan10` tidak menampilkan `2001:DB8:3000:10::1/64` dan RA tidak dikirim. ACL bukan penyebab karena masih mengizinkan ICMPv6 dan DHCPv6.

### 6.6 Root Cause

`ipv6 address 2001:DB8:3000:10::1/64` dihapus dari `interface Vlan10` Batam-Core-1. Tanpa alamat global, Batam-Core-1 tidak mengirim Router Advertisement untuk prefix VLAN 10, sehingga Batam-PC-FTIM tidak dapat membentuk alamat SLAAC atau default gateway IPv6.

### 6.7 Corrective Action and Verification

Perbaikan dilakukan pada Batam-Core-1:

```text
! ===== Batam-Core-1 =====
enable
configure terminal
interface Vlan10
 ipv6 address 2001:DB8:3000:10::1/64
 exit
end
```

Verifikasi:

1. `show ipv6 interface Vlan10` harus menampilkan `2001:DB8:3000:10::1/64`.
2. Output harus kembali menampilkan `ND router advertisements are sent`.
3. `show ipv6 access-list ACL-IPV6-KLIEN-MASUK` harus tetap menampilkan ACL yang sama.
4. `ipconfig /all` di Batam-PC-FTIM harus menampilkan alamat global `2001:DB8:3000:10::/64` dan IPv6 default gateway.
5. Ping `2001:DB8:3000:10::1` dan `10.30.10.1` harus berhasil.

Kriteria lulus: alamat global dan RA kembali, PC mendapat alamat/gateway IPv6, ping IPv6 berhasil, dan IPv4 tetap normal.

### 6.8 Lesson Learned

Alamat IPv6 pada SVI adalah sumber prefix untuk SLAAC; jika alamat global hilang, RA berhenti dan klien hanya memiliki link-local. `show ipv6 interface brief` cepat menunjukkan alamat yang hilang, sedangkan `show ipv6 interface Vlan10` menunjukkan status RA dan ACL. Jangan langsung mencurigai ACL atau PC sebelum memastikan SVI memiliki alamat global. Setelah fix, beri waktu satu interval RA sebelum menyimpulkan SLAAC gagal.

## 7. Checklist kelengkapan dokumentasi

| No | Item | Kriteria | Status |
|---:|---|---|---|
| 1 | Identitas skenario | ID, file `.pkt`, dan titik awal terisi | [ ] |
| 2 | Initial Condition | Menjelaskan prefix, RA, SDM, dan ACL normal | [ ] |
| 3 | Symptom | Menuliskan IPv6 link-local dan hasil ping IPv6 | [ ] |
| 4 | Evidence diagnosis | Lima screenshot Langkah 1-5 ada dan nama sesuai | [ ] |
| 5 | Evidence fix | Screenshot command fix dan alamat global baru | [ ] |
| 6 | Evidence verifikasi | Screenshot RA/ACL dan ping IPv6 setelah fix | [ ] |
| 7 | Diagnostic Procedure | Urutan command dan temuan dijelaskan | [ ] |
| 8 | Root Cause | Menyebut alamat IPv6 Vlan10 Batam-Core-1 hilang | [ ] |
| 9 | Corrective Action | Command fix dan alasan RA dijelaskan | [ ] |
| 10 | Verification | Alamat, gateway, ping, dan IPv4 dicatat | [ ] |
| 11 | Gambar di laporan | Semua gambar muncul di section 6.3 dengan caption | [ ] |
| 12 | Keamanan | Tidak ada password/secret/running-config mentah | [ ] |
