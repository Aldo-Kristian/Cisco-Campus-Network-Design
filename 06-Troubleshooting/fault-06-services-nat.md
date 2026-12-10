# FLT-06 - Klien Internal Tidak Dapat Mencapai Internet (Layanan/NAT)

> **Status di lab:** **Tutorial available.** Ikuti langkah berurutan, ketik command persis seperti tertulis, dan ambil screenshot pada setiap langkah yang ditandai.

## 1. Ringkasan skenario

| Item | Nilai |
|---|---|
| ID | FLT-06 |
| Layer OSI | Layanan/NAT |
| Tingkat kesulitan | Sedang |
| Estimasi waktu | 20-25 menit |
| File `.pkt` | `FLT-06-fault.pkt` |
| Titik awal | PC-F1 dapat ping internal, tidak dapat ping `198.51.100.10`; translasi NAT tidak muncul |
| Root cause yang disengaja | `ip nat inside source list 1 interface GigabitEthernet0/2 overload` dihapus dari EDGE-R1 |
| Perbaikan | Kembalikan PAT overload pada EDGE-R1 |

> **Status di lab:** FLT-06 adalah skenario opsional. Pada paket ini fokusnya adalah layanan NAT. Sheet `Fault Scenarios` sudah disamakan ke Services/NAT; requirement opsional menyebut services/ACL, dan divergensi ini dicatat.

## 2. Kondisi awal (Initial Condition)

Pada kondisi normal:

- PC-F1 dapat mengakses WEB-SRV `10.30.70.12` dan INET-SRV `198.51.100.10`.
- EDGE-R1 G0/0 `10.30.100.2` terhubung ke CORE-SW1 F0/24 `10.30.100.1`.
- EDGE-R1 G0/1 `10.30.100.6` terhubung ke CORE-SW2 F0/24 `10.30.100.5`.
- EDGE-R1 G0/2 `203.0.113.2` terhubung ke ISP-R1 G0/0 `203.0.113.1`.
- EDGE-R1 memiliki default route `0.0.0.0/0` via `203.0.113.1`.
- EDGE-R1 memiliki route kembali ke `10.30.10.0/24` dan `10.30.70.0/24`.
- EDGE-R1 memiliki `access-list 1 permit 10.30.0.0 0.0.255.255` dan PAT overload ke G0/2.
- `show ip nat translations` menampilkan translasi saat PC-F1 ping Internet.

## 3. Alur kerja troubleshooting langkah-demi-langkah

### 3.1 Langkah 1: Catat gejala dari PC-F1

- **Device:** PC-F1
- **Command/aksi:**

```text
! ===== PC-F1 =====
Desktop > Command Prompt
ipconfig /all
ping 10.30.70.12
ping 198.51.100.10
```

- **Expected output:**
  - IPv4 PC-F1 `10.30.10.21-10.30.10.254`, gateway `10.30.10.1`, DNS `10.30.70.10`.
  - Ping WEB-SRV `10.30.70.12` **berhasil**.
  - Ping INET-SRV `198.51.100.10` **gagal** (`Request timed out` atau `Destination host unreachable`).
  - Jika ping internal juga gagal, ini bukan fokus NAT.
- **Jika output berbeda:** Jika WEB-SRV gagal, periksa L2/L3 internal terlebih dahulu. Jika Internet berhasil, tidak ada fault NAT yang perlu diperbaiki.
- **Evidence wajib:**
  > **EV-FLT-06-01-symptom-PC-F1-ping-internet.png** - simpan di `evidence/FLT-06/01-symptom/`. Harus terlihat: `ipconfig`, ping WEB-SRV berhasil, dan ping `198.51.100.10` gagal.

### 3.2 Langkah 2: Periksa interface EDGE-R1 dan ISP-R1

- **Device:** EDGE-R1 dan ISP-R1
- **Command/aksi:**

```text
! ===== EDGE-R1 =====
show ip interface brief
! ===== ISP-R1 =====
show ip interface brief
```

- **Expected output:**
  - EDGE-R1 G0/0 `up/up` `10.30.100.2`; G0/1 `up/up` `10.30.100.6`; G0/2 `up/up` `203.0.113.2`.
  - ISP-R1 G0/0 `up/up` `203.0.113.1`; G0/1 `up/up` `198.51.100.1`; G0/2 `up/up` `203.0.113.9`.
  - Tidak ada interface utama yang down.
- **Jika output berbeda:** Jika G0/2 down, perbaiki link edge-ISP terlebih dahulu. NAT tidak akan bekerja tanpa interface outside yang up.
- **Evidence wajib:**
  > **EV-FLT-06-02-diagnosis-EDGE-R1-show-ip-interface-brief.png** - simpan di `evidence/FLT-06/02-diagnosis/`. Harus terlihat: G0/0, G0/1, G0/2, dan alamat IP.

### 3.3 Langkah 3: Pastikan Layer 2 core tidak bermasalah

- **Device:** CORE-SW1
- **Command/aksi:**

```text
! ===== CORE-SW1 =====
show etherchannel summary
show interfaces trunk
```

- **Expected output:**
  - `Po1` `SU` dengan member `Gi0/1` dan `Gi0/2` `P`.
  - Trunk membawa VLAN internal yang diperlukan; native VLAN `999`.
  - Tidak ada port member yang down.
- **Jika output berbeda:** Jika Po1/trunk bermasalah, perbaiki L2 terlebih dahulu. NAT bukan penyebab utama jika jalur internal putus.
- **Evidence wajib:**
  > **EV-FLT-06-03-diagnosis-CORE-SW1-show-etherchannel-summary.png** - simpan di `evidence/FLT-06/02-diagnosis/`. Harus terlihat: Po1 dan kedua member.

### 3.4 Langkah 4: Pastikan CORE-SW1 masih memiliki default route

- **Device:** CORE-SW1
- **Command/aksi:**

```text
! ===== CORE-SW1 =====
show ip route
```

- **Expected output:**
  - `S* 0.0.0.0/0 [1/0] via 10.30.100.2` ada.
  - Route connected ke `10.30.10.0/24`, `10.30.70.0/24`, dan `10.30.100.0/30` ada.
  - Jika default route hilang, masalahnya routing (FLT-02), bukan NAT.
- **Jika output berbeda:** Jika default route tidak ada, perbaiki routing terlebih dahulu. Jangan mengubah NAT sebelum jalur keluar core benar.
- **Evidence wajib:**
  > **EV-FLT-06-04-diagnosis-CORE-SW1-show-ip-route.png** - simpan di `evidence/FLT-06/02-diagnosis/`. Harus terlihat: default route dan route connected.

### 3.5 Langkah 5: Pastikan route dan ACL NAT di EDGE-R1 benar

- **Device:** EDGE-R1
- **Command/aksi:**

```text
! ===== EDGE-R1 =====
show ip route
show access-lists
```

- **Expected output:**
  - `S* 0.0.0.0/0 [1/0] via 203.0.113.1` ada.
  - Route kembali ke `10.30.10.0/24` via `10.30.100.1` dan `10.30.70.0/24` via `10.30.100.1` ada.
  - `access-list 1 permit 10.30.0.0 0.0.255.255` ada.
  - Interface G0/2 masih `ip nat outside`; interface internal `ip nat inside`.
- **Jika output berbeda:** Jika route/ACL hilang, perbaiki edge terlebih dahulu. Jika route dan ACL benar, lanjutkan ke Langkah 6.
- **Evidence wajib:**
  > **EV-FLT-06-05-diagnosis-EDGE-R1-show-ip-route.png** - simpan di `evidence/FLT-06/02-diagnosis/`. Harus terlihat: default ISP, return route, dan ACL NAT.

### 3.6 Langkah 6: Temukan PAT yang tidak terbentuk

- **Device:** PC-F1 dan EDGE-R1
- **Command/aksi:**

```text
! ===== PC-F1 =====
ping 198.51.100.10
! ===== EDGE-R1 =====
show ip nat translations
show ip nat statistics
```

Terverifikasi live PT 9.0.1: `show ip nat statistics` diterima; gunakan `show ip nat translations` untuk bukti translasi.

- **Expected output:**
  - Ping Internet tetap gagal.
  - `show ip nat translations` **tidak menampilkan translasi PAT** untuk `10.30.10.x` ke `203.0.113.2`.
  - `show ip nat statistics` menunjukkan tidak ada translasi aktif atau hit NAT yang sesuai.
  - Route, interface, dan ACL tetap normal; ini menunjukkan masalah pada pernyataan NAT overload, bukan ACL.
- **Jika output berbeda:** Jika translasi muncul tetapi ping gagal, masalahnya di luar NAT (route ISP/return path). Jika translasi tidak muncul, lanjutkan ke Langkah 7.
- **Evidence wajib:**
  > **EV-FLT-06-06-diagnosis-EDGE-R1-show-ip-nat-translations.png** - simpan di `evidence/FLT-06/02-diagnosis/`. Harus terlihat: output translasi kosong/tidak ada PAT setelah ping.

### 3.7 Langkah 7: Kembalikan PAT overload di EDGE-R1

- **Device:** EDGE-R1 dan PC-F1
- **Fix command:**

```text
! ===== EDGE-R1 =====
enable
configure terminal
ip nat inside source list 1 interface GigabitEthernet0/2 overload
end
! ===== PC-F1 =====
ping 198.51.100.10
! ===== EDGE-R1 =====
show ip nat translations
```

- **Expected output:**
  - Command diterima tanpa `% Invalid input`.
  - Tidak ada error `overlapping` atau `already exists`.
  - Ping dari PC-F1 berhasil dan `show ip nat translations` menampilkan translasi `10.30.10.x` ke `203.0.113.2`.
  - ACL 1 dan interface outside tidak berubah.
- **Kriteria lulus:**
  - Pernyataan PAT overload kembali ada.
  - Tidak ada perubahan pada static NAT DMZ bentuk eksplisit `tcp 10.30.71.10 443 203.0.113.2 443`.
- **Jika output berbeda:** Jika command ditolak, periksa `access-list 1` dan nama interface `GigabitEthernet0/2`. Jika sudah ada pernyataan serupa, jangan menambahkan duplikat; periksa dengan `show ip nat translations` setelah ping.
- **Evidence wajib:**
  > **EV-FLT-06-07-fix-EDGE-R1-show-ip-nat-translations.png** - simpan di `evidence/FLT-06/03-fix/`. Harus terlihat: command fix yang Anda ketik dan output `show ip nat translations` setelah ping.

### 3.8 Langkah 8: Verifikasi Internet dan translasi NAT

- **Device:** PC-F1 dan EDGE-R1
- **Command verifikasi:**

```text
! ===== PC-F1 =====
ping 198.51.100.10
ping 10.30.70.12
! ===== EDGE-R1 =====
show ip nat translations
```

- **Expected output:**
  - Ping `198.51.100.10` dan WEB-SRV `10.30.70.12` berhasil.
  - `show ip nat translations` menampilkan translasi ICMP dari `10.30.10.x` ke `203.0.113.2`.
  - Pernyataan static NAT DMZ `tcp 10.30.71.10 443 203.0.113.2 443` tidak diubah (bukan bagian tutorial ini; bentuk eksplisit terverifikasi live PT 9.0.1).
- **Kriteria lulus:** Ping Internet/internal berhasil dan translasi PAT terlihat.
- **Jika output berbeda:** Jika ping berhasil tetapi translasi kosong, ulangi ping tepat sebelum `show ip nat translations`. Jika translasi muncul tetapi ping gagal, periksa route kembali ISP.
- **Evidence wajib:**
  > **EV-FLT-06-08-after-PC-F1-ping-internet.png** - simpan di `evidence/FLT-06/04-after/`. Harus terlihat: ping Internet dan internal berhasil.
  >
  > **EV-FLT-06-09-after-EDGE-R1-show-ip-nat-translations.png** - simpan di `evidence/FLT-06/04-after/`. Harus terlihat: translasi `10.30.x.x` ke `203.0.113.2`.

## 4. Alur gejala -> cek -> temuan -> fix -> verifikasi

```text
GEJALA
  Internal normal, Internet gagal, translasi NAT tidak muncul
    |
    v
CEK 1 - PC-F1 ipconfig/ping
  WEB-SRV berhasil, 198.51.100.10 gagal
    |
    v
CEK 2 - EDGE-R1/ISP-R1 interface
  Semua interface up, alamat benar
    |
    v
CEK 3 - CORE-SW1 EtherChannel/trunk
  Po1 SU, trunk normal
    |
    v
CEK 4 - CORE-SW1 show ip route
  Default via 10.30.100.2 ada
    |
    v
CEK 5 - EDGE-R1 route/ACL
  Default ISP, return route, ACL 1 normal
    |
    v
CEK 6 - EDGE-R1 show ip nat translations
  TEMUAN: tidak ada PAT setelah ping
    |
    v
FIX - EDGE-R1
  ip nat inside source list 1 interface GigabitEthernet0/2 overload
    |
    v
VERIFIKASI
  ping 198.51.100.10 berhasil
  show ip nat translations -> 10.30.x.x ke 203.0.113.2
```

## 5. Checklist evidence

| No | Nama file | Langkah | Stage | Device | Command/Aksi | Harus terlihat | Sudah? |
|---:|---|---:|---|---|---|---|---|
| 1 | `EV-FLT-06-01-symptom-PC-F1-ping-internet.png` | 1 | 01-symptom | PC-F1 | ping internal/Internet | internal sukses, Internet gagal | [ ] |
| 2 | `EV-FLT-06-02-diagnosis-EDGE-R1-show-ip-interface-brief.png` | 2 | 02-diagnosis | EDGE-R1 | `show ip interface brief` | G0/0, G0/1, G0/2 up | [ ] |
| 3 | `EV-FLT-06-03-diagnosis-CORE-SW1-show-etherchannel-summary.png` | 3 | 02-diagnosis | CORE-SW1 | `show etherchannel summary` | Po1 SU, member P | [ ] |
| 4 | `EV-FLT-06-04-diagnosis-CORE-SW1-show-ip-route.png` | 4 | 02-diagnosis | CORE-SW1 | `show ip route` | default via 10.30.100.2 | [ ] |
| 5 | `EV-FLT-06-05-diagnosis-EDGE-R1-show-ip-route.png` | 5 | 02-diagnosis | EDGE-R1 | `show ip route`, `show access-lists` | default ISP, return route, ACL | [ ] |
| 6 | `EV-FLT-06-06-diagnosis-EDGE-R1-show-ip-nat-translations.png` | 6 | 02-diagnosis | EDGE-R1 | `show ip nat translations` | tidak ada PAT | [ ] |
| 7 | `EV-FLT-06-07-fix-EDGE-R1-show-ip-nat-translations.png` | 7 | 03-fix | EDGE-R1 | fix + `show ip nat translations` | command dan translasi | [ ] |
| 8 | `EV-FLT-06-08-after-PC-F1-ping-internet.png` | 8 | 04-after | PC-F1 | ping internal/Internet | semua ping berhasil | [ ] |
| 9 | `EV-FLT-06-09-after-EDGE-R1-show-ip-nat-translations.png` | 8 | 04-after | EDGE-R1 | `show ip nat translations` | translasi 203.0.113.2 | [ ] |

## 6. Laporan

### 6.1 Initial Condition

Sebelum fault, PC-F1 dapat mengakses WEB-SRV `10.30.70.12` dan INET-SRV `198.51.100.10`. EDGE-R1 memiliki default route ke ISP `203.0.113.1`, route kembali ke VLAN 10 `10.30.10.0/24` dan VLAN 70 `10.30.70.0/24`, serta PAT overload untuk `10.30.0.0/16` melalui `GigabitEthernet0/2`. Interface G0/2 `203.0.113.2` terhubung ke ISP-R1 `203.0.113.1`. Static NAT DMZ memakai `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443`; sintaks ini terverifikasi live PT 9.0.1, tetapi HTTPS end-to-end adalah fitur terpisah dan tidak diuji di FLT-06.

### 6.2 Symptom

PC-F1 dapat ping layanan internal dan WEB-SRV, tetapi ping ke `198.51.100.10` gagal. `show ip nat translations` di EDGE-R1 tidak menampilkan translasi PAT untuk `10.30.10.x` ke `203.0.113.2` setelah ping. Interface, route, dan ACL NAT tetap normal, sehingga masalah berpusat pada pernyataan NAT overload.

[Observasi aktual: tulis hasil ping internal/Internet dan isi output NAT yang Anda lihat.]

### 6.3 Evidence Collected

![Symptom Internet](evidence/FLT-06/01-symptom/EV-FLT-06-01-symptom-PC-F1-ping-internet.png)

*Gambar 1. Ping internal dan Internet dari PC-F1.*

![Interface edge](evidence/FLT-06/02-diagnosis/EV-FLT-06-02-diagnosis-EDGE-R1-show-ip-interface-brief.png)

*Gambar 2. Status interface EDGE-R1.*

![EtherChannel core](evidence/FLT-06/02-diagnosis/EV-FLT-06-03-diagnosis-CORE-SW1-show-etherchannel-summary.png)

*Gambar 3. Status EtherChannel CORE-SW1.*

![Route core](evidence/FLT-06/02-diagnosis/EV-FLT-06-04-diagnosis-CORE-SW1-show-ip-route.png)

*Gambar 4. Tabel routing CORE-SW1.*

![Route edge](evidence/FLT-06/02-diagnosis/EV-FLT-06-05-diagnosis-EDGE-R1-show-ip-route.png)

*Gambar 5. Tabel routing EDGE-R1.*

![NAT edge](evidence/FLT-06/02-diagnosis/EV-FLT-06-06-diagnosis-EDGE-R1-show-ip-nat-translations.png)

*Gambar 6. Translasi NAT EDGE-R1 sebelum perbaikan.*

![Perbaikan NAT](evidence/FLT-06/03-fix/EV-FLT-06-07-fix-EDGE-R1-show-ip-nat-translations.png)

*Gambar 7. Command perbaikan dan translasi setelahnya.*

![Verifikasi Internet](evidence/FLT-06/04-after/EV-FLT-06-08-after-PC-F1-ping-internet.png)

*Gambar 8. Ping internal dan Internet setelah perbaikan.*

![Verifikasi NAT](evidence/FLT-06/04-after/EV-FLT-06-09-after-EDGE-R1-show-ip-nat-translations.png)

*Gambar 9. Translasi PAT setelah perbaikan.*

### 6.4 Diagnostic Procedure

1. Dari PC-F1, jalankan `ipconfig /all`, ping WEB-SRV, dan ping `198.51.100.10`. Hasil: internal berhasil, Internet gagal.
2. Dari EDGE-R1 dan ISP-R1, jalankan `show ip interface brief`. Hasil: G0/0, G0/1, G0/2 dan interface ISP `up/up` dengan alamat benar.
3. Dari CORE-SW1, jalankan `show etherchannel summary` dan `show interfaces trunk`. Hasil: Po1 `SU`, member `P`, trunk normal.
4. Dari CORE-SW1, jalankan `show ip route`. Hasil: default `S* 0.0.0.0/0 [1/0] via 10.30.100.2` ada.
5. Dari EDGE-R1, jalankan `show ip route` dan `show access-lists`. Hasil: default ISP, return route, dan ACL 1 normal.
6. Dari PC-F1, ping `198.51.100.10`, lalu dari EDGE-R1 jalankan `show ip nat translations`. Hasil: tidak ada translasi PAT; route/ACL normal.
7. Kembalikan `ip nat inside source list 1 interface GigabitEthernet0/2 overload`.
8. Uji ping Internet/internal dan verifikasi translasi NAT.

[Observasi aktual: tempelkan nilai output yang Anda lihat pada setiap langkah.]

### 6.5 Diagnostic Hypothesis

Hipotesis yang diuji: PC-F1 tidak dapat mencapai Internet karena EDGE-R1 kehilangan pernyataan PAT overload, sehingga paket dari `10.30.0.0/16` tidak diterjemahkan ke `203.0.113.2`. Bukti pendukung: interface up, default route core dan edge normal, return route dan ACL NAT normal, tetapi `show ip nat translations` tidak menampilkan translasi setelah ping. Ini menolak hipotesis route/ACL sebagai penyebab utama.

### 6.6 Root Cause

Pernyataan `ip nat inside source list 1 interface GigabitEthernet0/2 overload` dihapus dari EDGE-R1. Tanpa PAT overload, paket dari VLAN internal tidak diterjemahkan ke alamat outside `203.0.113.2`, sehingga ISP tidak dapat mengembalikan respons ke alamat privat.

### 6.7 Corrective Action and Verification

Perbaikan dilakukan pada EDGE-R1:

```text
! ===== EDGE-R1 =====
enable
configure terminal
ip nat inside source list 1 interface GigabitEthernet0/2 overload
end
```

Verifikasi:

1. Ping `198.51.100.10` dari PC-F1 harus berhasil.
2. Ping WEB-SRV `10.30.70.12` harus tetap berhasil.
3. `show ip nat translations` harus menampilkan translasi `10.30.10.x` ke `203.0.113.2`.
4. Static NAT DMZ `tcp 10.30.71.10 443 203.0.113.2 443` tidak boleh berubah.
5. ACL 1 dan interface G0/2 tetap seperti semula.

Kriteria lulus: ping Internet/internal berhasil dan translasi PAT terlihat. Jika translasi kosong, ulangi ping tepat sebelum `show ip nat translations`.

### 6.8 Lesson Learned

NAT overload hanya bekerja jika pernyataan `ip nat inside source list ... overload` ada, ACL NAT cocok, dan interface inside/outside benar. `show ip nat translations` yang kosong harus dibaca bersama route dan ACL; jangan langsung mengubah ACL jika paket belum pernah mencapai outside. Setelah fix, verifikasi dengan ping yang menghasilkan translasi baru, lalu pastikan static NAT lain tidak berubah.

## 7. Checklist kelengkapan dokumentasi

| No | Item | Kriteria | Status |
|---:|---|---|---|
| 1 | Identitas skenario | ID, file `.pkt`, dan titik awal terisi | [ ] |
| 2 | Initial Condition | Menjelaskan PAT, route, ACL, dan interface normal | [ ] |
| 3 | Symptom | Menuliskan ping internal/Internet dan NAT kosong | [ ] |
| 4 | Evidence diagnosis | Enam screenshot Langkah 1-6 ada dan nama sesuai | [ ] |
| 5 | Evidence fix | Screenshot command fix dan translasi | [ ] |
| 6 | Evidence verifikasi | Screenshot ping dan translasi setelah fix | [ ] |
| 7 | Diagnostic Procedure | Urutan command dan temuan dijelaskan | [ ] |
| 8 | Root Cause | Menyebut PAT overload EDGE-R1 hilang | [ ] |
| 9 | Corrective Action | Command fix dan alasan PAT dijelaskan | [ ] |
| 10 | Verification | Ping, translasi, dan static NAT dicatat | [ ] |
| 11 | Gambar di laporan | Semua gambar muncul di section 6.3 dengan caption | [ ] |
| 12 | Keamanan | Tidak ada password/secret/running-config mentah | [ ] |
