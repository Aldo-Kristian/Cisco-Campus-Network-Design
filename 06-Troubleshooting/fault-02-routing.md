# FLT-02 - Kegagalan Jalur Internet (Layer 3)

> **Status di lab:** Tutorial terdokumentasi. Ikuti langkah berurutan, ketik command persis seperti tertulis, dan ambil screenshot pada setiap langkah yang ditandai.

## 1. Ringkasan skenario

| Item | Nilai |
|---|---|
| ID | FLT-02 |
| Layer OSI | Layer 3 |
| Tingkat kesulitan | Sedang |
| Estimasi waktu | 20-25 menit |
| File `.pkt` | `FLT-02-fault.pkt` |
| Titik awal | PC-F1 dapat mengakses layanan internal, tetapi tidak dapat mencapai Internet |
| Root cause yang disengaja | Dua default route CORE-SW1 dihapus |
| Perbaikan | Kembalikan default route utama dan floating static di CORE-SW1 |

Tutorial ini memandu Anda dari gejala sampai verifikasi. Command perbaikan sudah diberikan pada Langkah 6.

## 2. Kondisi awal (Initial Condition)

Pada kondisi normal:

- PC-F1 berada di VLAN 10 dengan gateway `10.30.10.1` dan DNS `10.30.70.10`.
- CORE-SW1 memiliki default route utama `0.0.0.0/0` via `10.30.100.2` (EDGE-R1 G0/0) dengan administrative distance 1.
- CORE-SW1 memiliki default route floating `0.0.0.0/0` via `10.30.100.10` (CORE-SW2 Vlan100) dengan administrative distance 10.
- EDGE-R1 memiliki default route ke ISP `203.0.113.1` dan route kembali ke VLAN 10 `10.30.10.0/24` serta VLAN 70 `10.30.70.0/24`.
- EDGE-R1 menjalankan PAT untuk `10.30.0.0/16` melalui `GigabitEthernet0/2`.
- Ping ke WEB-SRV `10.30.70.12` dan INET-SRV `198.51.100.10` berhasil.

Saat primary default aktif, route floating tidak tampil di `show ip route`; route floating hanya aktif jika route primary hilang. Ini normal.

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
ping 198.51.100.10
```

- **Expected output:**
  - IPv4 PC-F1 berada di `10.30.10.21-10.30.10.254`, gateway `10.30.10.1`, DNS `10.30.70.10`.
  - Ping ke `10.30.10.1` dan `10.30.70.12` **berhasil**.
  - Ping ke `198.51.100.10` **gagal** dengan `Request timed out` atau `Destination host unreachable`.
  - Jika ping internal juga gagal, ini bukan FLT-02.
- **Jika output berbeda:** Jika ping ke WEB-SRV gagal, periksa L1/L2/DHCP terlebih dahulu. FLT-02 hanya berlaku jika layanan internal normal.
- **Evidence wajib:**
  > **EV-FLT-02-01-symptom-PC-F1-ping-internet.png** - simpan di `evidence/FLT-02/01-symptom/`. Harus terlihat: `ipconfig`, ping internal yang berhasil, dan ping `198.51.100.10` yang gagal.

### 3.2 Langkah 2: Periksa status interface CORE-SW1

- **Device:** CORE-SW1
- **Command/aksi:**

```text
! ===== CORE-SW1 =====
show ip interface brief
```

- **Expected output:**
  - `Vlan10` `up/up` dengan alamat `10.30.10.2`.
  - `FastEthernet0/24` `up/up` dengan alamat `10.30.100.1`.
  - `Vlan100` `up/up` dengan alamat `10.30.100.9`.
  - Tidak ada interface utama yang `down` atau `administratively down`.
- **Jika output berbeda:** Jika F0/24 down, masalahnya L1/L2, bukan route. Perbaiki link core-edge sebelum melanjutkan.
- **Evidence wajib:**
  > **EV-FLT-02-02-diagnosis-CORE-SW1-show-ip-interface-brief.png** - simpan di `evidence/FLT-02/02-diagnosis/`. Harus terlihat: Vlan10, F0/24, Vlan100, dan statusnya.

### 3.3 Langkah 3: Pastikan Layer 2 core tidak bermasalah

- **Device:** CORE-SW1
- **Command/aksi:**

```text
! ===== CORE-SW1 =====
show etherchannel summary
show interfaces trunk
```

- **Expected output:**
  - `Po1` berstatus `SU` (Layer 2, in use) dengan member `Gi0/1` dan `Gi0/2` berstatus `P`.
  - Trunk membawa VLAN internal yang diperlukan; native VLAN `999`.
  - Tidak ada port member yang `down` atau `standby`.
- **Jika output berbeda:** Jika `Po1` tidak `SU`, perbaiki EtherChannel/trunk terlebih dahulu. Route default tidak akan membantu jika jalur L2 putus.
- **Evidence wajib:**
  > **EV-FLT-02-03-diagnosis-CORE-SW1-show-etherchannel-summary.png** - simpan di `evidence/FLT-02/02-diagnosis/`. Harus terlihat: Po1 dan kedua member.

### 3.4 Langkah 4: Temukan default route yang hilang di CORE-SW1

- **Device:** CORE-SW1
- **Command/aksi:**

```text
! ===== CORE-SW1 =====
show ip route
```

- **Expected output:**
  - Pada kondisi normal, ada baris `S* 0.0.0.0/0 [1/0] via 10.30.100.2`.
  - **Nilai yang menunjukkan masalah:** tidak ada baris `S* 0.0.0.0/0`, dan output menampilkan `Gateway of last resort is not set`.
  - Route connected ke `10.30.10.0/24`, `10.30.70.0/24`, dan `10.30.100.0/30` tetap ada.
- **Jika output berbeda:** Jika default route masih ada, lanjutkan ke Langkah 5 untuk memeriksa edge. Jika default route ada tetapi next-hop tidak reachable, periksa F0/24.
- **Evidence wajib:**
  > **EV-FLT-02-04-diagnosis-CORE-SW1-show-ip-route.png** - simpan di `evidence/FLT-02/02-diagnosis/`. Harus terlihat: seluruh tabel route dan tidak adanya `S* 0.0.0.0/0` atau `Gateway of last resort is not set`.

### 3.5 Langkah 5: Pastikan EDGE-R1 masih memiliki route dan NAT yang benar

- **Device:** EDGE-R1
- **Command/aksi:**

```text
! ===== EDGE-R1 =====
show ip route
show ip nat translations
show access-lists
```

- **Expected output:**
  - EDGE-R1 memiliki `S* 0.0.0.0/0 [1/0] via 203.0.113.1`.
  - Route kembali ke `10.30.10.0/24` via `10.30.100.1` dan `10.30.70.0/24` via `10.30.100.1` ada.
  - `show ip nat translations` kosong atau tidak menunjukkan translasi baru karena paket dari PC tidak pernah mencapai edge.
  - `show access-lists` menampilkan `access-list 1 permit 10.30.0.0 0.0.255.255`.
- **Jika output berbeda:** Jika EDGE tidak punya default ke ISP atau route kembali, perbaiki edge terlebih dahulu. Jika route edge normal, temuan di Langkah 4 adalah penyebab utama.
- **Evidence wajib:**
  > **EV-FLT-02-05-diagnosis-EDGE-R1-show-ip-route.png** - simpan di `evidence/FLT-02/02-diagnosis/`. Harus terlihat: default ISP dan route kembali ke VLAN 10/70.

### 3.6 Langkah 6: Kembalikan default route di CORE-SW1

- **Device:** CORE-SW1
- **Fix command:**

```text
! ===== CORE-SW1 =====
enable
configure terminal
ip route 0.0.0.0 0.0.0.0 10.30.100.2
ip route 0.0.0.0 0.0.0.0 10.30.100.10 10
end
show ip route
```

- **Expected output:**
  - Kedua command diterima tanpa `% Invalid input`.
  - `show ip route` menampilkan `S* 0.0.0.0/0 [1/0] via 10.30.100.2`.
  - Route floating via `10.30.100.10` dengan AD 10 tidak tampil selama route primary aktif; ini normal.
- **Kriteria lulus:**
  - Default utama muncul di `show ip route`.
  - Tidak ada route lain yang berubah atau tertimpa.
- **Jika output berbeda:** Jika route ditolak, periksa next-hop dan subnet link. Jika default muncul tetapi next-hop unreachable, periksa F0/24 dan EDGE-R1 G0/0.
- **Evidence wajib:**
  > **EV-FLT-02-06-fix-CORE-SW1-show-ip-route.png** - simpan di `evidence/FLT-02/03-fix/`. Harus terlihat: kedua command yang Anda ketik dan output `show ip route` setelahnya.

### 3.7 Langkah 7: Verifikasi route core dan translasi NAT edge

- **Device:** PC-F1, CORE-SW1, dan EDGE-R1
- **Command verifikasi:**

```text
! ===== PC-F1 =====
ping 198.51.100.10
! ===== CORE-SW1 =====
show ip route
! ===== EDGE-R1 =====
show ip nat translations
```

- **Expected output:**
  - Ping `198.51.100.10` dari PC-F1 berhasil.
  - `show ip route` CORE-SW1 menampilkan `S* 0.0.0.0/0 [1/0] via 10.30.100.2`.
  - `show ip nat translations` EDGE-R1 menampilkan translasi ICMP dari alamat `10.30.10.x` ke `203.0.113.2`.
- **Kriteria lulus:** Default route muncul, ping Internet berhasil, dan translasi NAT terlihat.
- **Jika output berbeda:** Jika ping berhasil tetapi NAT kosong, ulangi ping tepat sebelum `show ip nat translations`. Jika ping gagal, periksa kembali default route dan F0/24.
- **Evidence wajib:**
  > **EV-FLT-02-07-after-CORE-SW1-show-ip-route.png** - simpan di `evidence/FLT-02/04-after/`. Harus terlihat: `S* 0.0.0.0/0 [1/0] via 10.30.100.2`.
  >
  > **EV-FLT-02-08-after-EDGE-R1-show-ip-nat-translations.png** - simpan di `evidence/FLT-02/04-after/`. Harus terlihat: translasi `10.30.x.x` ke `203.0.113.2`.

### 3.8 Langkah 8: Uji ulang layanan internal dan Internet

- **Device:** PC-F1
- **Command/aksi:**

```text
! ===== PC-F1 =====
ipconfig /all
ping 10.30.10.1
ping 10.30.70.12
ping 198.51.100.10
```

- **Expected output:**
  - Alamat, gateway, dan DNS tetap benar.
  - Ping gateway, WEB-SRV, dan INET-SRV semuanya berhasil.
  - Tidak ada perubahan konfigurasi internal.
- **Kriteria lulus:** Ketiga ping berhasil dan layanan internal tetap normal.
- **Jika output berbeda:** Jika Internet berhasil tetapi WEB-SRV gagal, periksa ACL/server secara terpisah. Jika Internet kembali gagal, ulangi Langkah 7.
- **Evidence wajib:**
  > **EV-FLT-02-09-after-PC-F1-ping-internet.png** - simpan di `evidence/FLT-02/04-after/`. Harus terlihat: ping internal dan ping `198.51.100.10` yang berhasil.

## 4. Alur gejala -> cek -> temuan -> fix -> verifikasi

```text
GEJALA
  PC-F1 dapat ping internal, tidak dapat ping 198.51.100.10
    |
    v
CEK 1 - PC-F1 ipconfig/ping
  Gateway/WEB berhasil, Internet gagal
    |
    v
CEK 2 - CORE-SW1 ip interface brief
  Vlan10/F0/24/Vlan100 up
    |
    v
CEK 3 - CORE-SW1 EtherChannel/trunk
  Po1 SU, trunk normal
    |
    v
CEK 4 - CORE-SW1 show ip route
  TEMUAN: tidak ada S* 0.0.0.0/0
    |
    v
CEK 5 - EDGE-R1 route/NAT/ACL
  Edge normal, NAT kosong karena paket tidak sampai
    |
    v
FIX - CORE-SW1
  ip route 0.0.0.0 0.0.0.0 10.30.100.2
  ip route 0.0.0.0 0.0.0.0 10.30.100.10 10
    |
    v
VERIFIKASI
  show ip route -> S* via 10.30.100.2
  ping 198.51.100.10 -> berhasil
  show ip nat translations -> translasi 203.0.113.2
```

## 5. Checklist evidence

| No | Nama file | Langkah | Stage | Device | Command/Aksi | Harus terlihat | Sudah? |
|---:|---|---:|---|---|---|---|---|
| 1 | `EV-FLT-02-01-symptom-PC-F1-ping-internet.png` | 1 | 01-symptom | PC-F1 | `ipconfig`, ping internal/Internet | internal sukses, Internet gagal | [ ] |
| 2 | `EV-FLT-02-02-diagnosis-CORE-SW1-show-ip-interface-brief.png` | 2 | 02-diagnosis | CORE-SW1 | `show ip interface brief` | Vlan10, F0/24, Vlan100 up | [ ] |
| 3 | `EV-FLT-02-03-diagnosis-CORE-SW1-show-etherchannel-summary.png` | 3 | 02-diagnosis | CORE-SW1 | `show etherchannel summary` | Po1 SU dan member P | [ ] |
| 4 | `EV-FLT-02-04-diagnosis-CORE-SW1-show-ip-route.png` | 4 | 02-diagnosis | CORE-SW1 | `show ip route` | tidak ada default `S*` | [ ] |
| 5 | `EV-FLT-02-05-diagnosis-EDGE-R1-show-ip-route.png` | 5 | 02-diagnosis | EDGE-R1 | `show ip route` | default ISP dan return route | [ ] |
| 6 | `EV-FLT-02-06-fix-CORE-SW1-show-ip-route.png` | 6 | 03-fix | CORE-SW1 | fix command + `show ip route` | default utama muncul | [ ] |
| 7 | `EV-FLT-02-07-after-CORE-SW1-show-ip-route.png` | 7 | 04-after | CORE-SW1 | `show ip route` | `S*` via 10.30.100.2 | [ ] |
| 8 | `EV-FLT-02-08-after-EDGE-R1-show-ip-nat-translations.png` | 7 | 04-after | EDGE-R1 | `show ip nat translations` | translasi 203.0.113.2 | [ ] |
| 9 | `EV-FLT-02-09-after-PC-F1-ping-internet.png` | 8 | 04-after | PC-F1 | ping internal/Internet | semua ping berhasil | [ ] |

## 6. Laporan

### 6.1 Initial Condition

Sebelum fault, CORE-SW1 memiliki default route utama `0.0.0.0/0` via `10.30.100.2` (EDGE-R1 G0/0) dan default floating via `10.30.100.10` (CORE-SW2 Vlan100) dengan administrative distance 10. EDGE-R1 memiliki default ke ISP `203.0.113.1`, route kembali ke VLAN 10 `10.30.10.0/24` dan VLAN 70 `10.30.70.0/24`, serta PAT untuk `10.30.0.0/16`. PC-F1 dapat mengakses gateway `10.30.10.1`, WEB-SRV `10.30.70.12`, dan INET-SRV `198.51.100.10`.

### 6.2 Symptom

PC-F1 masih dapat mengakses layanan internal, termasuk gateway dan WEB-SRV, tetapi ping ke `198.51.100.10` gagal. `tracert` akan berhenti di CORE-SW1 karena tidak ada default route. EDGE-R1 tetap memiliki route dan ACL NAT, tetapi tidak pernah menerima paket dari VLAN 10 sehingga `show ip nat translations` kosong. Gejala ini sesuai dengan hilangnya default route di CORE-SW1, bukan kerusakan NAT.

[Observasi aktual: tulis hasil ping internal/Internet dan isi tabel route yang Anda lihat.]

### 6.3 Evidence Collected

![Symptom ping Internet](evidence/FLT-02/01-symptom/EV-FLT-02-01-symptom-PC-F1-ping-internet.png)

*Gambar 1. Ping internal dan Internet dari PC-F1 saat gejala muncul.*

![Interface CORE-SW1](evidence/FLT-02/02-diagnosis/EV-FLT-02-02-diagnosis-CORE-SW1-show-ip-interface-brief.png)

*Gambar 2. Status interface CORE-SW1.*

![EtherChannel](evidence/FLT-02/02-diagnosis/EV-FLT-02-03-diagnosis-CORE-SW1-show-etherchannel-summary.png)

*Gambar 3. Status EtherChannel CORE-SW1.*

![Route CORE-SW1](evidence/FLT-02/02-diagnosis/EV-FLT-02-04-diagnosis-CORE-SW1-show-ip-route.png)

*Gambar 4. Tabel routing CORE-SW1 tanpa default route.*

![Route EDGE-R1](evidence/FLT-02/02-diagnosis/EV-FLT-02-05-diagnosis-EDGE-R1-show-ip-route.png)

*Gambar 5. Tabel routing EDGE-R1.*

![Perbaikan route](evidence/FLT-02/03-fix/EV-FLT-02-06-fix-CORE-SW1-show-ip-route.png)

*Gambar 6. Command perbaikan dan default route setelah perbaikan.*

![Verifikasi route](evidence/FLT-02/04-after/EV-FLT-02-07-after-CORE-SW1-show-ip-route.png)

*Gambar 7. Default route utama setelah perbaikan.*

![Verifikasi NAT](evidence/FLT-02/04-after/EV-FLT-02-08-after-EDGE-R1-show-ip-nat-translations.png)

*Gambar 8. Translasi NAT EDGE-R1 setelah perbaikan.*

![Verifikasi ping](evidence/FLT-02/04-after/EV-FLT-02-09-after-PC-F1-ping-internet.png)

*Gambar 9. Ping internal dan Internet setelah perbaikan.*

### 6.4 Diagnostic Procedure

1. Dari PC-F1, jalankan `ipconfig /all` dan ping gateway, WEB-SRV, serta `198.51.100.10`. Hasil: internal berhasil, Internet gagal.
2. Dari CORE-SW1, jalankan `show ip interface brief`. Hasil: Vlan10, F0/24, dan Vlan100 `up/up`.
3. Dari CORE-SW1, jalankan `show etherchannel summary` dan `show interfaces trunk`. Hasil: Po1 `SU`, member `P`, trunk normal.
4. Dari CORE-SW1, jalankan `show ip route`. Hasil: tidak ada `S* 0.0.0.0/0`; `Gateway of last resort is not set`.
5. Dari EDGE-R1, jalankan `show ip route`, `show ip nat translations`, dan `show access-lists`. Hasil: default ISP dan return route ada, ACL NAT benar, translasi kosong karena paket tidak sampai.
6. Kembalikan dua default route di CORE-SW1.
7. Verifikasi route core, translasi NAT edge, dan ping Internet dari PC-F1.

[Observasi aktual: tempelkan nilai output yang Anda lihat pada setiap langkah.]

### 6.5 Diagnostic Hypothesis

Hipotesis yang diuji: PC-F1 tidak dapat mencapai Internet karena CORE-SW1 kehilangan default route, sehingga paket dari VLAN 10 tidak pernah diteruskan ke EDGE-R1. Bukti pendukung: ping internal berhasil, F0/24 dan Po1 normal, `show ip route` CORE-SW1 tidak memiliki `S* 0.0.0.0/0`, sedangkan EDGE-R1 masih memiliki default ISP, return route, dan ACL NAT. NAT kosong bukan penyebab utama karena paket tidak pernah mencapai outside.

### 6.6 Root Cause

Dua default route CORE-SW1 dihapus: default utama `ip route 0.0.0.0 0.0.0.0 10.30.100.2` dan default floating `ip route 0.0.0.0 0.0.0.0 10.30.100.10 10`. Tanpa default route, CORE-SW1 tidak memiliki jalur keluar untuk tujuan Internet.

### 6.7 Corrective Action and Verification

Perbaikan dilakukan pada CORE-SW1:

```text
! ===== CORE-SW1 =====
enable
configure terminal
ip route 0.0.0.0 0.0.0.0 10.30.100.2
ip route 0.0.0.0 0.0.0.0 10.30.100.10 10
end
```

Verifikasi:

1. `show ip route` di CORE-SW1 harus menampilkan `S* 0.0.0.0/0 [1/0] via 10.30.100.2`.
2. Ping `198.51.100.10` dari PC-F1 harus berhasil.
3. `show ip nat translations` di EDGE-R1 harus menampilkan translasi `10.30.10.x` ke `203.0.113.2`.
4. Ping internal `10.30.10.1` dan `10.30.70.12` harus tetap berhasil.

Kriteria lulus: default utama muncul, ping Internet berhasil, translasi NAT terlihat, dan layanan internal tidak terganggu. Route floating via `10.30.100.10` tidak perlu muncul selama route primary aktif; itu adalah backup.

### 6.8 Lesson Learned

Default route adalah prasyarat sebelum NAT dapat bekerja. `show ip nat translations` yang kosong tidak otomatis berarti NAT rusak; periksa dulu apakah paket keluar dari core. Verifikasi route dengan `show ip route`, pastikan next-hop berada di link yang up, dan bedakan route utama dari floating static. Untuk perubahan route, dokumentasikan juga dampak ke layanan internal agar tidak menimpa route lain.

## 7. Checklist kelengkapan dokumentasi

| No | Item | Kriteria | Status |
|---:|---|---|---|
| 1 | Identitas skenario | ID, file `.pkt`, dan titik awal terisi | [ ] |
| 2 | Initial Condition | Menjelaskan default route, edge, NAT, dan layanan normal | [ ] |
| 3 | Symptom | Menuliskan hasil ping internal/Internet yang aktual | [ ] |
| 4 | Evidence diagnosis | Lima screenshot Langkah 1-5 ada dan nama sesuai | [ ] |
| 5 | Evidence fix | Screenshot command fix dan route setelahnya ada | [ ] |
| 6 | Evidence verifikasi | Screenshot route, NAT, dan ping setelah fix ada | [ ] |
| 7 | Diagnostic Procedure | Urutan command dan temuan dijelaskan | [ ] |
| 8 | Root Cause | Menyebut dua default route CORE-SW1 yang dihapus | [ ] |
| 9 | Corrective Action | Command fix ditulis lengkap dan alasannya jelas | [ ] |
| 10 | Verification | Kriteria lulus dan hasil aktual dicatat | [ ] |
| 11 | Gambar di laporan | Semua gambar muncul di section 6.3 dengan caption | [ ] |
| 12 | Keamanan | Tidak ada password/secret/running-config mentah | [ ] |
