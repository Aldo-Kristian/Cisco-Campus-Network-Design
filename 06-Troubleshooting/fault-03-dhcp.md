# FLT-03 - Klien VLAN10 Tidak Mendapat Alamat IPv4 (DHCP)

> **Status di lab:** **Tutorial available.** Ikuti langkah berurutan, ketik command persis seperti tertulis, dan ambil screenshot pada setiap langkah yang ditandai.

## 1. Ringkasan skenario

| Item | Nilai |
|---|---|
| ID | FLT-03 |
| Layer OSI | Layanan/DHCP |
| Tingkat kesulitan | Mudah |
| Estimasi waktu | 15-20 menit |
| File `.pkt` | `FLT-03-fault.pkt` |
| Titik awal | Batam-PC-FTIM tidak mendapat alamat IPv4; alamat `169.254.x.x` |
| Root cause yang disengaja | `ip helper-address 10.30.70.10` dihapus dari `Vlan10` Batam-Core-1 dan Batam-Core-2 |
| Perbaikan | Kembalikan helper address pada kedua core |

Tutorial ini memandu Anda dari gejala sampai verifikasi. Command perbaikan sudah diberikan pada Langkah 7.

## 2. Kondisi awal (Initial Condition)

Pada kondisi normal:

- Batam-PC-FTIM berada di VLAN 10 dan memperoleh alamat `10.30.10.21-10.30.10.254` dari DHCP server `10.30.70.10`.
- Gateway Batam-PC-FTIM `10.30.10.1`; DNS `10.30.70.10`.
- `Batam-Core-1 Vlan10` memiliki `ip helper-address 10.30.70.10`.
- `Batam-Core-2 Vlan10` memiliki `ip helper-address 10.30.70.10`.
- Scope DHCP VLAN 10 di `Batam-Server-DHCP-DNS` aktif dengan gateway `.1` dan DNS `.10`.
- `Batam-Access-FTIM F0/11` berada di VLAN 10; kedua trunk membawa VLAN 10.
- Batam-PC-FTIM dapat ping gateway dan Batam-Server-Web-Portal `10.30.70.12`.

## 3. Alur kerja troubleshooting langkah-demi-langkah

### 3.1 Langkah 1: Catat gejala DHCP dari Batam-PC-FTIM

- **Device:** Batam-PC-FTIM
- **Command/aksi:**

```text
! ===== Batam-PC-FTIM =====
Desktop > Command Prompt
ipconfig /all
ipconfig /release
ipconfig /renew
ipconfig /all
```

- **Expected output:**
  - Alamat IPv4 menjadi `169.254.x.x` (APIPA) atau kosong.
  - `Default Gateway` dan `DNS Server` kosong.
  - `ipconfig /renew` gagal atau tidak mendapatkan lease.
  - Jika PC sebelumnya memiliki lease, setelah release/renew alamat VLAN 10 hilang.
- **Jika output berbeda:** Jika PC mendapat alamat `10.30.10.x`, DHCP sedang bekerja. Hentikan tutorial dan periksa file `.pkt`.
- **Evidence wajib:**
  > **EV-FLT-03-01-symptom-Batam-PC-FTIM-ipconfig-all.png** - simpan di `evidence/FLT-03/01-symptom/`. Harus terlihat: nama Batam-PC-FTIM, `ipconfig /all`, dan status lease `169.254.x.x` atau kosong.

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
  - `FastEthernet0/11` `connected`, VLAN `10`, `up/up`.
  - Tidak ada `err-disabled` atau `administratively down`.
  - Kedua uplink Gi0/1 dan Gi0/2 `connected`.
- **Jika output berbeda:** Jika F0/11 berada di VLAN lain, perbaiki port access terlebih dahulu. Jika port down, periksa kabel/port.
- **Evidence wajib:**
  > **EV-FLT-03-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png** - simpan di `evidence/FLT-03/02-diagnosis/`. Harus terlihat: F0/11, VLAN 10, dan status uplink.

### 3.3 Langkah 3: Pastikan VLAN 10 aktif dan dibawa trunk

- **Device:** Batam-Access-FTIM
- **Command/aksi:**

```text
! ===== Batam-Access-FTIM =====
show vlan brief
show interfaces trunk
```

- **Expected output:**
  - VLAN `10` aktif dan `FastEthernet0/11` terdaftar di VLAN 10.
  - Kedua trunk mengizinkan VLAN `10,95,99,110`.
  - Native VLAN `999`.
- **Jika output berbeda:** Jika VLAN 10 tidak ada di trunk, perbaiki trunk terlebih dahulu; DHCP relay tidak akan membantu.
- **Evidence wajib:**
  > **EV-FLT-03-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png** - simpan di `evidence/FLT-03/02-diagnosis/`. Harus terlihat: VLAN 10 aktif dan F0/11 di VLAN 10.

### 3.4 Langkah 4: Temukan helper address yang hilang di Batam-Core-1

- **Device:** Batam-Core-1
- **Command/aksi:**

```text
! ===== Batam-Core-1 =====
show ip interface Vlan10
```

- **Expected output:**
  - `Vlan10` `up/up` dengan alamat `10.30.10.2/24`.
  - **Nilai yang menunjukkan masalah:** tidak ada baris `Helper address is 10.30.70.10`.
  - `Inbound access list` tetap `ACL-FAKULTAS-MASUK`; HSRP tidak berubah.
- **Jika output berbeda:** Jika helper masih ada di Batam-Core-1, periksa Batam-Core-2 pada Langkah 5. Jika Vlan10 down, perbaiki core terlebih dahulu.
- **Evidence wajib:**
  > **EV-FLT-03-04-diagnosis-Batam-Core-1-show-ip-interface-vlan10.png** - simpan di `evidence/FLT-03/02-diagnosis/`. Harus terlihat: status Vlan10 dan tidak adanya baris helper.

### 3.5 Langkah 5: Temukan helper address yang hilang di Batam-Core-2

- **Device:** Batam-Core-2
- **Command/aksi:**

```text
! ===== Batam-Core-2 =====
show ip interface Vlan10
```

- **Expected output:**
  - `Vlan10` `up/up` dengan alamat `10.30.10.3/24`.
  - **Nilai yang menunjukkan masalah:** tidak ada baris `Helper address is 10.30.70.10`.
  - HSRP group 10 tetap `Standby` prioritas 100.
- **Jika output berbeda:** Jika helper hanya hilang di satu core, perbaiki core tersebut pada Langkah 7. Jika keduanya hilang, perbaiki keduanya.
- **Evidence wajib:**
  > **EV-FLT-03-05-diagnosis-Batam-Core-2-show-ip-interface-vlan10.png** - simpan di `evidence/FLT-03/02-diagnosis/`. Harus terlihat: status Vlan10 dan tidak adanya baris helper.

### 3.6 Langkah 6: Pastikan scope DHCP server masih benar

- **Device:** Batam-Server-DHCP-DNS
- **Command/aksi:**

```text
! ===== Batam-Server-DHCP-DNS =====
Desktop > IP Configuration
Services > DHCP
Pilih pool VLAN 10
```

- **Expected output:**
  - Service DHCP `On`.
  - Pool VLAN 10 ada dengan network `10.30.10.0`, subnet mask `255.255.255.0`.
  - Default gateway `10.30.10.1`.
  - DNS server `10.30.70.10`.
  - Start IP `10.30.10.21`, maximum users sekitar `234` (sampai `10.30.10.254`).
  - Server tidak menampilkan request dari VLAN 10 karena relay tidak mengirimkannya.
- **Jika output berbeda:** Jika scope hilang atau service Off, perbaiki scope terlebih dahulu. Namun, jika relay hilang di kedua core, memperbaiki scope saja tidak akan membuat DHCP bekerja.
- **Evidence wajib:**
  > **EV-FLT-03-06-diagnosis-Batam-Server-DHCP-DNS-dhcp-scope.png** - simpan di `evidence/FLT-03/02-diagnosis/`. Harus terlihat: GUI DHCP, pool VLAN 10, gateway, DNS, dan start IP.

### 3.7 Langkah 7: Kembalikan helper address di kedua core

- **Device:** Batam-Core-1 dan Batam-Core-2
- **Fix command:**

```text
! ===== Batam-Core-1 =====
enable
configure terminal
interface Vlan10
 ip helper-address 10.30.70.10
 exit
end
show ip interface Vlan10
```

```text
! ===== Batam-Core-2 =====
enable
configure terminal
interface Vlan10
 ip helper-address 10.30.70.10
 exit
end
show ip interface Vlan10
```

- **Expected output:**
  - Kedua command diterima tanpa `% Invalid input`.
  - `show ip interface Vlan10` di kedua core menampilkan `Helper address is 10.30.70.10`.
  - Alamat SVI dan HSRP tidak berubah.
- **Kriteria lulus:**
  - Helper address ada di Batam-Core-1 dan Batam-Core-2.
  - Tidak ada perubahan VLAN, IP, atau scope.
- **Jika output berbeda:** Jika command ditolak, periksa nama interface `Vlan10`. Jika helper hanya muncul di satu core, ulangi pada core lainnya.
- **Evidence wajib:**
  > **EV-FLT-03-07-fix-Batam-Core-1-show-ip-interface-vlan10.png** - simpan di `evidence/FLT-03/03-fix/`. Harus terlihat: command fix dan helper address di Batam-Core-1.
  >
  > **EV-FLT-03-08-fix-Batam-Core-2-show-ip-interface-vlan10.png** - simpan di `evidence/FLT-03/03-fix/`. Harus terlihat: command fix dan helper address di Batam-Core-2.

### 3.8 Langkah 8: Minta lease baru dan uji konektivitas

- **Device:** Batam-PC-FTIM
- **Command/aksi:**

```text
! ===== Batam-PC-FTIM =====
ipconfig /release
ipconfig /renew
ipconfig /all
ping 10.30.10.1
ping 10.30.70.12
```

- **Expected output:**
  - Batam-PC-FTIM mendapat alamat `10.30.10.21-10.30.10.254`.
  - Gateway `10.30.10.1`, DNS `10.30.70.10`.
  - Ping gateway dan Batam-Server-Web-Portal berhasil.
- **Kriteria lulus:** Lease benar, gateway/DNS benar, dan kedua ping berhasil.
- **Jika output berbeda:** Jika lease tetap `169.254.x.x`, periksa kembali helper dan scope. Jika lease benar tetapi ping Batam-Server-Web-Portal gagal, lanjutkan pemeriksaan L3/ACL.
- **Evidence wajib:**
  > **EV-FLT-03-09-after-Batam-PC-FTIM-ipconfig-all.png** - simpan di `evidence/FLT-03/04-after/`. Harus terlihat: `ipconfig /all` dengan lease VLAN 10, gateway, DNS, dan hasil ping.

## 4. Alur gejala -> cek -> temuan -> fix -> verifikasi

```text
GEJALA
  Batam-PC-FTIM tidak mendapat IPv4, alamat 169.254.x.x
    |
    v
CEK 1 - Batam-PC-FTIM release/renew
  Tidak ada lease, gateway/DNS kosong
    |
    v
CEK 2 - Batam-Access-FTIM port
  F0/11 up VLAN10, uplink connected
    |
    v
CEK 3 - Batam-Access-FTIM VLAN/trunk
  VLAN10 aktif, trunk mengizinkan VLAN10
    |
    v
CEK 4 - Batam-Core-1 show ip interface Vlan10
  TEMUAN: tidak ada helper 10.30.70.10
    |
    v
CEK 5 - Batam-Core-2 show ip interface Vlan10
  TEMUAN: tidak ada helper 10.30.70.10
    |
    v
CEK 6 - Batam-Server-DHCP-DNS GUI
  Scope VLAN10 normal, server tidak menerima request
    |
    v
FIX - Batam-Core-1 dan Batam-Core-2
  ip helper-address 10.30.70.10 pada Vlan10
    |
    v
VERIFIKASI
  helper muncul di kedua core
  Batam-PC-FTIM release/renew -> lease 10.30.10.x
  ping gateway/WEB -> berhasil
```

## 5. Checklist evidence

| No | Nama file | Langkah | Stage | Device | Command/Aksi | Harus terlihat | Sudah? |
|---:|---|---:|---|---|---|---|---|
| 1 | `EV-FLT-03-01-symptom-Batam-PC-FTIM-ipconfig-all.png` | 1 | 01-symptom | Batam-PC-FTIM | `ipconfig /all`, release/renew | `169.254.x.x`, tanpa gateway | [ ] |
| 2 | `EV-FLT-03-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png` | 2 | 02-diagnosis | Batam-Access-FTIM | `show interfaces status` | F0/11 VLAN10 up | [ ] |
| 3 | `EV-FLT-03-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png` | 3 | 02-diagnosis | Batam-Access-FTIM | `show vlan brief` | VLAN10, F0/11 | [ ] |
| 4 | `EV-FLT-03-04-diagnosis-Batam-Core-1-show-ip-interface-vlan10.png` | 4 | 02-diagnosis | Batam-Core-1 | `show ip interface Vlan10` | tidak ada helper | [ ] |
| 5 | `EV-FLT-03-05-diagnosis-Batam-Core-2-show-ip-interface-vlan10.png` | 5 | 02-diagnosis | Batam-Core-2 | `show ip interface Vlan10` | tidak ada helper | [ ] |
| 6 | `EV-FLT-03-06-diagnosis-Batam-Server-DHCP-DNS-dhcp-scope.png` | 6 | 02-diagnosis | Batam-Server-DHCP-DNS | GUI DHCP pool VLAN10 | scope normal | [ ] |
| 7 | `EV-FLT-03-07-fix-Batam-Core-1-show-ip-interface-vlan10.png` | 7 | 03-fix | Batam-Core-1 | fix + `show ip interface Vlan10` | helper SW1 | [ ] |
| 8 | `EV-FLT-03-08-fix-Batam-Core-2-show-ip-interface-vlan10.png` | 7 | 03-fix | Batam-Core-2 | fix + `show ip interface Vlan10` | helper SW2 | [ ] |
| 9 | `EV-FLT-03-09-after-Batam-PC-FTIM-ipconfig-all.png` | 8 | 04-after | Batam-PC-FTIM | release/renew + ipconfig + ping | lease VLAN10, ping sukses | [ ] |

## 6. Laporan

### 6.1 Initial Condition

Sebelum fault, Batam-PC-FTIM berada di VLAN 10 dan memperoleh alamat `10.30.10.21-10.30.10.254` dari DHCP server `10.30.70.10`. Gateway Batam-PC-FTIM adalah `10.30.10.1` dan DNS `10.30.70.10`. Relay DHCP dikonfigurasi pada `Vlan10` Batam-Core-1 dan Batam-Core-2 dengan `ip helper-address 10.30.70.10`. Scope VLAN 10 di Batam-Server-DHCP-DNS aktif, sedangkan Batam-Access-FTIM F0/11 berada di VLAN 10 dan kedua trunk membawa VLAN 10.

### 6.2 Symptom

Batam-PC-FTIM tidak mendapatkan alamat IPv4 dari DHCP. Setelah `ipconfig /release` dan `ipconfig /renew`, PC menampilkan alamat `169.254.x.x` atau tidak memiliki alamat, gateway/DNS kosong. PC lain di VLAN 10 juga mengalami gejala yang sama. Port access dan trunk normal, dan scope DHCP server masih ada, sehingga masalah berpusat pada relay DHCP.

[Observasi aktual: tulis alamat yang muncul, hasil release/renew, dan waktu pengambilan screenshot.]

### 6.3 Evidence Collected

![Symptom DHCP](evidence/FLT-03/01-symptom/EV-FLT-03-01-symptom-Batam-PC-FTIM-ipconfig-all.png)

*Gambar 1. IP configuration Batam-PC-FTIM saat tidak mendapat lease.*

![Port access](evidence/FLT-03/02-diagnosis/EV-FLT-03-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png)

*Gambar 2. Status port access Batam-PC-FTIM.*

![VLAN access](evidence/FLT-03/02-diagnosis/EV-FLT-03-03-diagnosis-Batam-Access-FTIM-show-vlan-brief.png)

*Gambar 3. VLAN dan port access Batam-Access-FTIM.*

![Helper Batam-Core-1](evidence/FLT-03/02-diagnosis/EV-FLT-03-04-diagnosis-Batam-Core-1-show-ip-interface-vlan10.png)

*Gambar 4. SVI Vlan10 Batam-Core-1 tanpa helper address.*

![Helper Batam-Core-2](evidence/FLT-03/02-diagnosis/EV-FLT-03-05-diagnosis-Batam-Core-2-show-ip-interface-vlan10.png)

*Gambar 5. SVI Vlan10 Batam-Core-2 tanpa helper address.*

![DHCP scope](evidence/FLT-03/02-diagnosis/EV-FLT-03-06-diagnosis-Batam-Server-DHCP-DNS-dhcp-scope.png)

*Gambar 6. Scope DHCP VLAN 10 di server.*

![Perbaikan Batam-Core-1](evidence/FLT-03/03-fix/EV-FLT-03-07-fix-Batam-Core-1-show-ip-interface-vlan10.png)

*Gambar 7. Command fix dan helper address di Batam-Core-1.*

![Perbaikan Batam-Core-2](evidence/FLT-03/03-fix/EV-FLT-03-08-fix-Batam-Core-2-show-ip-interface-vlan10.png)

*Gambar 8. Command fix dan helper address di Batam-Core-2.*

![Lease setelah fix](evidence/FLT-03/04-after/EV-FLT-03-09-after-Batam-PC-FTIM-ipconfig-all.png)

*Gambar 9. Lease VLAN 10 dan ping setelah perbaikan.*

### 6.4 Diagnostic Procedure

1. Dari Batam-PC-FTIM, jalankan `ipconfig /all`, `ipconfig /release`, `ipconfig /renew`, dan `ipconfig /all`. Hasil: alamat `169.254.x.x`, gateway/DNS kosong.
2. Dari Batam-Access-FTIM, jalankan `show interfaces status` dan `show interfaces FastEthernet0/11`. Hasil: F0/11 `connected` VLAN 10, uplink normal.
3. Dari Batam-Access-FTIM, jalankan `show vlan brief` dan `show interfaces trunk`. Hasil: VLAN 10 aktif dan trunk mengizinkan VLAN 10.
4. Dari Batam-Core-1, jalankan `show ip interface Vlan10`. Hasil: Vlan10 `up/up` `10.30.10.2`, tetapi tidak ada helper `10.30.70.10`.
5. Dari Batam-Core-2, jalankan `show ip interface Vlan10`. Hasil: Vlan10 `up/up` `10.30.10.3`, tetapi tidak ada helper `10.30.70.10`.
6. Dari Batam-Server-DHCP-DNS, buka Services > DHCP dan periksa pool VLAN 10. Hasil: scope normal, gateway `.1`, DNS `.10`, start IP `.21`.
7. Kembalikan helper address di kedua core dan verifikasi dengan `show ip interface Vlan10`.
8. Dari Batam-PC-FTIM, release/renew dan ping gateway/Batam-Server-Web-Portal.

[Observasi aktual: tempelkan nilai output yang Anda lihat pada setiap langkah.]

### 6.5 Diagnostic Hypothesis

Hipotesis yang diuji: Batam-PC-FTIM tidak mendapat alamat karena DHCP request dari VLAN 10 tidak diteruskan ke server `10.30.70.10` oleh relay di Batam-Core-1 dan Batam-Core-2. Bukti pendukung: port access dan trunk normal, scope DHCP server normal, tetapi `show ip interface Vlan10` di kedua core tidak menampilkan `Helper address is 10.30.70.10`. Tidak adanya helper lebih menjelaskan kegagalan daripada masalah scope.

### 6.6 Root Cause

`ip helper-address 10.30.70.10` dihapus dari `interface Vlan10` pada Batam-Core-1 dan Batam-Core-2. Tanpa helper, broadcast DHCP dari VLAN 10 tidak diteruskan ke DHCP server di VLAN 70, sehingga PC tidak mendapatkan lease.

### 6.7 Corrective Action and Verification

Perbaikan dilakukan pada kedua core:

```text
! ===== Batam-Core-1 =====
enable
configure terminal
interface Vlan10
 ip helper-address 10.30.70.10
 exit
end
show ip interface Vlan10
```

```text
! ===== Batam-Core-2 =====
enable
configure terminal
interface Vlan10
 ip helper-address 10.30.70.10
 exit
end
show ip interface Vlan10
```

Verifikasi:

1. `show ip interface Vlan10` di Batam-Core-1 dan Batam-Core-2 harus menampilkan `Helper address is 10.30.70.10`.
2. `ipconfig /release` dan `ipconfig /renew` di Batam-PC-FTIM harus menghasilkan lease `10.30.10.21-10.30.10.254`.
3. `ipconfig /all` harus menampilkan gateway `10.30.10.1` dan DNS `10.30.70.10`.
4. Ping `10.30.10.1` dan `10.30.70.12` harus berhasil.
5. Scope DHCP server tidak boleh diubah jika request tidak pernah sampai.

Kriteria lulus: lease benar di PC, helper ada di kedua core, dan ping gateway/Batam-Server-Web-Portal berhasil.

### 6.8 Lesson Learned

Relay DHCP harus diperiksa pada semua core yang melayani VLAN, bukan hanya satu. `show ip interface Vlan10` adalah command utama untuk melihat helper address. Port access dan trunk yang normal tidak menjamin DHCP bekerja jika relay hilang. Sebelum mengubah scope server, pastikan request benar-benar sampai ke server; jika tidak, perbaiki relay terlebih dahulu.

## 7. Checklist kelengkapan dokumentasi

| No | Item | Kriteria | Status |
|---:|---|---|---|
| 1 | Identitas skenario | ID, file `.pkt`, dan titik awal terisi | [ ] |
| 2 | Initial Condition | Menjelaskan DHCP relay, scope, dan kondisi normal PC | [ ] |
| 3 | Symptom | Menuliskan alamat `169.254.x.x` dan hasil release/renew | [ ] |
| 4 | Evidence diagnosis | Enam screenshot Langkah 1-6 ada dan nama sesuai | [ ] |
| 5 | Evidence fix | Dua screenshot helper Batam-Core-1/SW2 ada | [ ] |
| 6 | Evidence verifikasi | Screenshot lease dan ping setelah fix ada | [ ] |
| 7 | Diagnostic Procedure | Urutan command dan temuan dijelaskan | [ ] |
| 8 | Root Cause | Menyebut helper address hilang di kedua core | [ ] |
| 9 | Corrective Action | Command fix di kedua core ditulis lengkap | [ ] |
| 10 | Verification | Lease, gateway, DNS, dan ping dicatat | [ ] |
| 11 | Gambar di laporan | Semua gambar muncul di section 6.3 dengan caption | [ ] |
| 12 | Keamanan | Tidak ada password/secret/running-config mentah | [ ] |
