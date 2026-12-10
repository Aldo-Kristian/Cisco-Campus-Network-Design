# FLT-05 - Port Security Menonaktifkan Batam-PC-FTIM (Security)

> **Status di lab:** **Tutorial available.** Ikuti langkah berurutan, ketik command persis seperti tertulis, dan ambil screenshot pada setiap langkah yang ditandai.

## 1. Ringkasan skenario

| Item | Nilai |
|---|---|
| ID | FLT-05 |
| Layer OSI | Layer 2 / Security |
| Tingkat kesulitan | Sedang |
| Estimasi waktu | 20-25 menit |
| File `.pkt` | `FLT-05-fault.pkt` |
| Titik awal | Batam-PC-FTIM kehilangan konektivitas; port Batam-Access-FTIM F0/11 err-disabled; AP VLAN95 tetap normal |
| Root cause yang disengaja | Secure MAC statis `dead.beef.0001` (bukan MAC Batam-PC-FTIM) pada Batam-Access-FTIM F0/11, dengan `maximum 1` dan `violation shutdown` |
| Perbaikan | Hapus secure MAC statis, bersihkan sticky, `shutdown` + `no shutdown`, verifikasi Batam-PC-FTIM |

Fault ini adalah fault **port-security**. Bagian B di Langkah 8 hanya observasi FHRP VLAN 10; tidak ada fault HSRP tambahan.

Tutorial ini memandu Anda dari gejala sampai verifikasi. Command perbaikan sudah diberikan pada Langkah 6.

## 2. Kondisi awal (Initial Condition)

Pada kondisi normal:

- Batam-PC-FTIM berada di VLAN 10 pada `Batam-Access-FTIM FastEthernet0/11`, memperoleh alamat dari DHCP `10.30.10.21-10.30.10.254`, gateway `10.30.10.1`, DNS `10.30.70.10`.
- `Batam-Access-FTIM F0/11` adalah port endpoint dengan port-security: `maximum 1`, `mac-address sticky`, `violation shutdown`, PortFast, BPDU Guard, dan DHCP snooping limit rate 15.
- Batam-PC-FTIM dapat ping gateway `10.30.10.1` dan Batam-Server-Web-Portal `10.30.70.12`.
- Port AP `Batam-Access-FTIM F0/1-F0/10` berada di VLAN 95 dan tidak memakai port-security; AP tetap dapat mencapai WLC.
- HSRP VLAN 10 normal: Batam-Core-1 Active prioritas 110, Batam-Core-2 Standby prioritas 100, virtual IP `10.30.10.1`.

## 3. Alur kerja troubleshooting langkah-demi-langkah

### 3.1 Langkah 1: Catat gejala dari Batam-PC-FTIM

- **Device:** Batam-PC-FTIM
- **Command/aksi:**

```text
! ===== Batam-PC-FTIM =====
Desktop > Command Prompt
ipconfig /all
ping 10.30.10.1
ping 10.30.70.12
```

- **Expected output:**
  - Batam-PC-FTIM masih memiliki lease VLAN 10 `10.30.10.21-10.30.10.254`, gateway `10.30.10.1`, DNS `10.30.70.10`.
  - Ping ke gateway `10.30.10.1` **gagal** (request timed out / destination host unreachable).
  - Ping ke Batam-Server-Web-Portal `10.30.70.12` juga gagal.
  - AP pada VLAN 95 tetap normal; ini membedakan fault port-security di F0/11 dari gangguan trunk atau DHCP.
- **Jika output berbeda:** Jika Batam-PC-FTIM mendapat `169.254.x.x`, periksa DHCP/FLT-03 terlebih dahulu. Jika ping gateway berhasil, bukan FLT-05.
- **Evidence wajib:**
  > **EV-FLT-05-01-symptom-Batam-PC-FTIM-ipconfig-ping-gateway.png** - simpan di `evidence/FLT-05/01-symptom/`. Harus terlihat: `ipconfig`, ping gateway gagal, dan ping Batam-Server-Web-Portal gagal.

### 3.2 Langkah 2: Periksa status port Batam-Access-FTIM F0/11

- **Device:** Batam-Access-FTIM
- **Command/aksi:**

```text
! ===== Batam-Access-FTIM =====
enable
show interfaces status
show interfaces FastEthernet0/11
```

- **Expected output:**
  - `FastEthernet0/11` berstatus **`err-disabled`** (atau `disabled`) dan tetap terdaftar di VLAN 10.
  - `FastEthernet0/1` (AP) berstatus `connected`, VLAN 95; AP tidak ikut down.
  - Tidak ada indikasi link down pada uplink Gi0/1/Gi0/2.
- **Jika output berbeda:** Jika F0/11 `notconnect`, periksa kabel/link Batam-PC-FTIM. Jika F0/11 `connected` tetapi ping gagal, lanjutkan ke pemeriksaan port-security di Langkah 3.
- **Evidence wajib:**
  > **EV-FLT-05-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png** - simpan di `evidence/FLT-05/02-diagnosis/`. Harus terlihat: F0/11 `err-disabled` VLAN 10 dan F0/1 AP VLAN 95 `connected`.

### 3.3 Langkah 3: Baca status port-security F0/11

- **Device:** Batam-Access-FTIM
- **Command/aksi:**

```text
! ===== Batam-Access-FTIM =====
show port-security interface FastEthernet0/11
```

- **Expected output:**
  - `Port Status` = **`Secure-shutdown`** (bukan `Secure-up`).
  - `Violation Mode` = `Shutdown`.
  - `Maximum MAC Addresses` = `1`.
  - `Total MAC Addresses` = `1`.
  - `Security Violation Count` = `1` (atau lebih).
- **Jika output berbeda:** Jika `Port Status` masih `Secure-up`, picu lalu lintas dari Batam-PC-FTIM dengan `ping 10.30.10.1`, lalu ulangi command. Jika `show port-security interface` tidak didukung, gunakan `show port-security` [VERIFY-PT].
- **Evidence wajib:**
  > **EV-FLT-05-03-diagnosis-Batam-Access-FTIM-show-port-security-interface-fa0-11.png** - simpan di `evidence/FLT-05/02-diagnosis/`. Harus terlihat: `Secure-shutdown`, violation count, dan maximum 1.

### 3.4 Langkah 4: Temukan secure MAC yang salah

- **Device:** Batam-Access-FTIM
- **Command/aksi:**

```text
! ===== Batam-Access-FTIM =====
show port-security address
```

- **[VERIFY-PT]** Jika `show port-security address` tidak tersedia, gunakan:
  - `show port-security interface FastEthernet0/11`
  - `show port-security`
  - `show mac address-table interface FastEthernet0/11`
- **Expected output:**
  - Tabel secure MAC untuk `FastEthernet0/11` menampilkan `dead.beef.0001` sebagai **static secure**.
  - MAC Batam-PC-FTIM yang sebenarnya **tidak** ada di tabel, atau berbeda dari `dead.beef.0001`.
  - Ini menunjukkan port hanya mengizinkan MAC yang salah; paket dari Batam-PC-FTIM memicu violation.
- **Jika output berbeda:** Jika tabel tidak menampilkan MAC statis, periksa konfigurasi F0/11 dengan `show running-config interface FastEthernet0/11` secara terarah (jangan screenshot seluruh running-config).
- **Evidence wajib:**
  > **EV-FLT-05-04-diagnosis-Batam-Access-FTIM-show-port-security-address.png** - simpan di `evidence/FLT-05/02-diagnosis/`. Harus terlihat: MAC `dead.beef.0001` pada F0/11 atau violation count yang sesuai. Jika memakai alternatif, beri nama file sesuai command yang dipakai.

### 3.5 Langkah 5: Pastikan hanya F0/11 yang terdampak

- **Device:** Batam-Access-FTIM
- **Command/aksi:**

```text
! ===== Batam-Access-FTIM =====
show port-security
show interfaces status
```

- **Expected output:**
  - Hanya `FastEthernet0/11` yang `Secure-shutdown`; port endpoint lain tidak `Secure-shutdown` (bisa `Secure-up` atau `Secure-down` sesuai status link).
  - Port AP `F0/1-F0/10` tidak memiliki port-security dan tetap `connected` VLAN 95.
  - Tidak ada port lain yang err-disabled.
- **Jika output berbeda:** Jika port lain juga `Secure-shutdown`, catat sebagai temuan tambahan; jangan mengubah port yang tidak diminta.
- **Evidence wajib:**
  > **EV-FLT-05-05-diagnosis-Batam-Access-FTIM-show-port-security.png** - simpan di `evidence/FLT-05/02-diagnosis/`. Harus terlihat: F0/11 satu-satunya port `Secure-shutdown` dan port AP tetap normal.

### 3.6 Langkah 6: Bersihkan secure MAC yang salah dan pulihkan port

- **Device:** Batam-Access-FTIM
- **Fix command:**

```text
! ===== Batam-Access-FTIM =====
enable
configure terminal
interface FastEthernet0/11
 no switchport port-security mac-address dead.beef.0001
 shutdown
 no shutdown
 exit
end
clear port-security sticky interface FastEthernet0/11
```

- **[VERIFY-PT]** Jika `clear port-security sticky interface FastEthernet0/11` ditolak, coba alternatif berikut **satu per satu** (jangan semuanya):
  - `clear port-security sticky`
  - `clear port-security dynamic interface FastEthernet0/11`
  - Jika tetap ditolak: pada interface F0/11, `no switchport port-security`, lalu pasang ulang `switchport port-security`, `switchport port-security maximum 1`, `switchport port-security mac-address sticky`, `switchport port-security violation shutdown`.
- **Expected output:**
  - Command diterima tanpa `% Invalid input`.
  - `show port-security interface FastEthernet0/11` menampilkan `Port Status` **`Secure-up`** (bukan `Secure-shutdown`).
  - `show interfaces status` menampilkan F0/11 `connected` VLAN 10.
  - Jika port tetap `err-disabled`, gunakan `shutdown` + `no shutdown` sekali lagi. PT 9.0.1 menolak `errdisable recovery`, jadi tidak ada auto-recovery (limitasi errdisable recovery ditolak).
- **Kriteria lulus:** F0/11 tidak lagi `Secure-shutdown`; port kembali `connected`; tidak ada static MAC `dead.beef.0001`.
- **Jika output berbeda:** Jika static MAC tidak bisa dihapus, ulangi dengan urutan `no switchport port-security mac-address dead.beef.0001` lalu `clear port-security sticky`; catat command yang gagal sebagai `[VERIFY-PT]`.
- **Evidence wajib:**
  > **EV-FLT-05-06-fix-Batam-Access-FTIM-show-port-security-interface-fa0-11.png** - simpan di `evidence/FLT-05/03-fix/`. Harus terlihat: command fix dan output `Secure-up`/`connected` setelahnya.

### 3.7 Langkah 7: Verifikasi Batam-PC-FTIM dapat mencapai gateway

- **Device:** Batam-PC-FTIM
- **Command/aksi:**

```text
! ===== Batam-PC-FTIM =====
ipconfig /all
ping 10.30.10.1
ping 10.30.70.12
```

- **Expected output:**
  - Lease VLAN 10 tetap valid; gateway `10.30.10.1`.
  - Ping gateway dan Batam-Server-Web-Portal **berhasil**.
  - Tidak ada perubahan alamat IP atau DHCP.
- **Kriteria lulus:** Batam-PC-FTIM dapat ping gateway dan Batam-Server-Web-Portal.
- **Jika output berbeda:** Jika ping masih gagal, ulangi Langkah 6 dan periksa `show port-security interface FastEthernet0/11`; jika F0/11 `Secure-up` tetapi ping gagal, periksa VLAN/trunk (bukan port-security).
- **Evidence wajib:**
  > **EV-FLT-05-07-after-Batam-PC-FTIM-ping-gateway.png** - simpan di `evidence/FLT-05/04-after/`. Harus terlihat: ping gateway dan Batam-Server-Web-Portal berhasil.

### 3.8 Langkah 8: Bagian B - observasi FHRP VLAN 10 (tanpa fault tambahan)

- **Device:** Batam-Core-1 dan Batam-Core-2
- **Command/aksi:**

```text
! ===== Batam-Core-1 =====
show standby brief
! ===== Batam-Core-2 =====
show standby brief
```

- **Expected output:**
  - Group `10`, virtual IP `10.30.10.1`.
  - Batam-Core-1 `Active`, prioritas `110`, preempt.
  - Batam-Core-2 `Standby`, prioritas `100`, preempt.
  - Tidak ada perubahan HSRP; bagian ini hanya observasi, bukan fault tambahan.
- **Jika output berbeda:** Catat sebagai temuan observasi. Jangan mengubah prioritas HSRP selama tutorial. Bagian B hanya observasi FHRP.
- **Evidence wajib:**
  > **EV-FLT-05-08-after-Batam-Core-1-show-standby-brief.png** - simpan di `evidence/FLT-05/04-after/`. Harus terlihat: group 10, virtual IP, prioritas, dan state Active/Standby.

## 4. Alur gejala -> cek -> temuan -> fix -> verifikasi

```text
GEJALA
  Batam-PC-FTIM tidak dapat ping gateway/WEB; AP VLAN95 normal
    |
    v
CEK 1 - Batam-PC-FTIM ipconfig/ping
  Lease VLAN10 ada, ping gateway gagal
    |
    v
CEK 2 - Batam-Access-FTIM show interfaces status
  F0/11 err-disabled VLAN10; F0/1 AP VLAN95 connected
    |
    v
CEK 3 - Batam-Access-FTIM show port-security interface Fa0/11
  TEMUAN: Secure-shutdown, violation count 1, maximum 1
    |
    v
CEK 4 - Batam-Access-FTIM show port-security address
  TEMUAN: static secure MAC dead.beef.0001 (bukan MAC Batam-PC-FTIM)
    |
    v
CEK 5 - Batam-Access-FTIM show port-security
  Hanya F0/11 yang violation; AP tidak memakai port-security
    |
    v
FIX - Batam-Access-FTIM F0/11
  no switchport port-security mac-address dead.beef.0001
  clear port-security sticky interface FastEthernet0/11
  shutdown + no shutdown
    |
    v
VERIFIKASI
  F0/11 Secure-up/connected
  Batam-PC-FTIM ping gateway/WEB berhasil
  HSRP tetap Active/Standby (Bagian B)
```

## 5. Checklist evidence

| No | Nama file | Langkah | Stage | Device | Command/Aksi | Harus terlihat | Sudah? |
|---:|---|---:|---|---|---|---|---|
| 1 | `EV-FLT-05-01-symptom-Batam-PC-FTIM-ipconfig-ping-gateway.png` | 1 | 01-symptom | Batam-PC-FTIM | `ipconfig`, ping gateway/WEB | lease ada, ping gagal | [ ] |
| 2 | `EV-FLT-05-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png` | 2 | 02-diagnosis | Batam-Access-FTIM | `show interfaces status` | F0/11 err-disabled, AP F0/1 VLAN95 up | [ ] |
| 3 | `EV-FLT-05-03-diagnosis-Batam-Access-FTIM-show-port-security-interface-fa0-11.png` | 3 | 02-diagnosis | Batam-Access-FTIM | `show port-security interface Fa0/11` | Secure-shutdown, violation count | [ ] |
| 4 | `EV-FLT-05-04-diagnosis-Batam-Access-FTIM-show-port-security-address.png` | 4 | 02-diagnosis | Batam-Access-FTIM | `show port-security address` [VERIFY-PT] | static MAC `dead.beef.0001` | [ ] |
| 5 | `EV-FLT-05-05-diagnosis-Batam-Access-FTIM-show-port-security.png` | 5 | 02-diagnosis | Batam-Access-FTIM | `show port-security` | hanya F0/11 violation | [ ] |
| 6 | `EV-FLT-05-06-fix-Batam-Access-FTIM-show-port-security-interface-fa0-11.png` | 6 | 03-fix | Batam-Access-FTIM | fix + `show port-security interface Fa0/11` | Secure-up/connected | [ ] |
| 7 | `EV-FLT-05-07-after-Batam-PC-FTIM-ping-gateway.png` | 7 | 04-after | Batam-PC-FTIM | ping gateway/WEB | ping berhasil | [ ] |
| 8 | `EV-FLT-05-08-after-Batam-Core-1-show-standby-brief.png` | 8 | 04-after | Batam-Core-1 | `show standby brief` | HSRP normal (Bagian B) | [ ] |

## 6. Laporan

### 6.1 Initial Condition

Sebelum fault, Batam-PC-FTIM berada di VLAN 10 pada `Batam-Access-FTIM FastEthernet0/11` dengan lease DHCP `10.30.10.21-10.30.10.254`, gateway `10.30.10.1`, dan DNS `10.30.70.10`. Port F0/11 memakai port-security `maximum 1`, `mac-address sticky`, dan `violation shutdown`; PortFast, BPDU Guard, dan DHCP snooping limit rate 15 aktif. Batam-PC-FTIM dapat ping gateway dan Batam-Server-Web-Portal. Port AP F0/1-F0/10 berada di VLAN 95 tanpa port-security dan tetap dapat mencapai WLC. HSRP VLAN 10 normal: Batam-Core-1 Active 110, Batam-Core-2 Standby 100, virtual IP `10.30.10.1`.

### 6.2 Symptom

Batam-PC-FTIM masih memiliki lease VLAN 10 dan gateway `10.30.10.1`, tetapi ping ke gateway dan Batam-Server-Web-Portal gagal. Port `Batam-Access-FTIM F0/11` berstatus `err-disabled`, sedangkan port AP VLAN 95 tetap `connected`. Gejala ini muncul karena port-security hanya mengizinkan secure MAC statis `dead.beef.0001`, bukan MAC Batam-PC-FTIM, sehingga paket pertama dari Batam-PC-FTIM memicu `violation shutdown`.

[Observasi aktual: tulis alamat PC, hasil ping gateway/WEB, status F0/11, dan status AP VLAN 95.]

### 6.3 Evidence Collected

![Symptom Batam-PC-FTIM](evidence/FLT-05/01-symptom/EV-FLT-05-01-symptom-Batam-PC-FTIM-ipconfig-ping-gateway.png)

*Gambar 1. Lease VLAN 10 ada, tetapi ping gateway/WEB gagal.*

![Status port Batam-Access-FTIM](evidence/FLT-05/02-diagnosis/EV-FLT-05-02-diagnosis-Batam-Access-FTIM-show-interfaces-status.png)

*Gambar 2. F0/11 err-disabled; port AP F0/1 VLAN 95 tetap connected.*

![Port-security F0/11](evidence/FLT-05/02-diagnosis/EV-FLT-05-03-diagnosis-Batam-Access-FTIM-show-port-security-interface-fa0-11.png)

*Gambar 3. F0/11 Secure-shutdown dengan violation count 1.*

![Secure MAC address](evidence/FLT-05/02-diagnosis/EV-FLT-05-04-diagnosis-Batam-Access-FTIM-show-port-security-address.png)

*Gambar 4. Static secure MAC dead.beef.0001 pada F0/11.*

![Port-security global](evidence/FLT-05/02-diagnosis/EV-FLT-05-05-diagnosis-Batam-Access-FTIM-show-port-security.png)

*Gambar 5. Hanya F0/11 yang violation; port AP tidak memakai port-security.*

![Fix port-security](evidence/FLT-05/03-fix/EV-FLT-05-06-fix-Batam-Access-FTIM-show-port-security-interface-fa0-11.png)

*Gambar 6. Command fix dan F0/11 kembali Secure-up/connected.*

![Verifikasi Batam-PC-FTIM](evidence/FLT-05/04-after/EV-FLT-05-07-after-Batam-PC-FTIM-ping-gateway.png)

*Gambar 7. Ping gateway dan Batam-Server-Web-Portal berhasil setelah fix.*

![Observasi FHRP](evidence/FLT-05/04-after/EV-FLT-05-08-after-Batam-Core-1-show-standby-brief.png)

*Gambar 8. Observasi HSRP VLAN 10 (Bagian B).*

### 6.4 Diagnostic Procedure

1. Dari Batam-PC-FTIM, jalankan `ipconfig /all`, ping gateway, dan ping Batam-Server-Web-Portal. Hasil: lease VLAN 10 ada, gateway `10.30.10.1`, kedua ping gagal.
2. Dari Batam-Access-FTIM, jalankan `show interfaces status` dan `show interfaces FastEthernet0/11`. Hasil: F0/11 `err-disabled` VLAN 10; F0/1 AP VLAN 95 `connected`.
3. Dari Batam-Access-FTIM, jalankan `show port-security interface FastEthernet0/11`. Hasil: `Secure-shutdown`, violation count 1, maximum 1, violation mode Shutdown.
4. Dari Batam-Access-FTIM, jalankan `show port-security address` [VERIFY-PT]. Hasil: static secure MAC `dead.beef.0001` pada F0/11; MAC Batam-PC-FTIM tidak diizinkan.
5. Dari Batam-Access-FTIM, jalankan `show port-security` dan `show interfaces status`. Hasil: hanya F0/11 yang violation; port AP tidak memakai port-security.
6. Hapus static MAC `dead.beef.0001`, bersihkan sticky, lalu `shutdown` + `no shutdown` pada F0/11.
7. Verifikasi F0/11 `Secure-up`/`connected` dan ping gateway/WEB dari Batam-PC-FTIM.
8. Observasi `show standby brief` di Batam-Core-1 dan Batam-Core-2 sebagai Bagian B; jangan mengubah HSRP.

[Observasi aktual: tempelkan nilai output yang Anda lihat pada setiap langkah.]

### 6.5 Diagnostic Hypothesis

Hipotesis yang diuji: Batam-PC-FTIM kehilangan konektivitas karena port-security pada `Batam-Access-FTIM F0/11` mengunci port. Bukti pendukung: F0/11 `err-disabled`, `show port-security interface` menampilkan `Secure-shutdown` dan violation count 1, serta `show port-security address` menampilkan static secure MAC `dead.beef.0001` yang bukan MAC Batam-PC-FTIM. AP VLAN 95 tetap normal karena port AP tidak memakai port-security dan tidak berada di F0/11. HSRP tetap Active/Standby, sehingga bukan fault FHRP.

### 6.6 Root Cause

Secure MAC statis `dead.beef.0001` dipasang pada `Batam-Access-FTIM FastEthernet0/11`. Port memakai `switchport port-security maximum 1` dan `violation shutdown`, sedangkan MAC Batam-PC-FTIM berbeda dari `dead.beef.0001`. Saat Batam-PC-FTIM mengirim paket, port-security menganggapnya pelanggaran, menaikkan violation count, dan menonaktifkan F0/11 (`Secure-shutdown`/`err-disabled`). Batam-PC-FTIM tetap memiliki lease VLAN 10, tetapi tidak dapat mencapai gateway.

### 6.7 Corrective Action and Verification

Perbaikan dilakukan pada Batam-Access-FTIM:

```text
! ===== Batam-Access-FTIM =====
enable
configure terminal
interface FastEthernet0/11
 no switchport port-security mac-address dead.beef.0001
 shutdown
 no shutdown
 exit
end
clear port-security sticky interface FastEthernet0/11
```

Jika `clear port-security sticky interface FastEthernet0/11` tidak didukung, gunakan alternatif di Langkah 6 dan catat `[VERIFY-PT]`.

Verifikasi:

1. `show port-security interface FastEthernet0/11` menampilkan `Port Status Secure-up` (bukan `Secure-shutdown`).
2. `show interfaces status` menampilkan F0/11 `connected` VLAN 10.
3. `show port-security address` tidak lagi menampilkan `dead.beef.0001` pada F0/11.
4. Ping `10.30.10.1` dan `10.30.70.12` dari Batam-PC-FTIM berhasil.
5. `show standby brief` di kedua core tetap SW1 Active 110 dan SW2 Standby 100 (Bagian B).

Kriteria lulus: F0/11 tidak err-disabled, Batam-PC-FTIM dapat ping gateway/WEB, dan HSRP tidak berubah.

### 6.8 Lesson Learned

Port-security melindungi port endpoint, tetapi secure MAC yang salah dapat mengunci pengguna yang sah. Bedakan gangguan port-security dari gangguan DHCP/trunk dengan melihat `show interfaces status` (`err-disabled`), `show port-security interface` (`Secure-shutdown` dan violation count), dan `show port-security address` (MAC yang diizinkan). Setelah memperbaiki MAC, pulihkan port dengan `shutdown` + `no shutdown` dan verifikasi ping gateway. HSRP hanya observasi; jangan mengubah HSRP untuk fault port-security.

## 7. Checklist kelengkapan dokumentasi

| No | Item | Kriteria | Status |
|---:|---|---|---|
| 1 | Identitas skenario | ID, file `.pkt`, dan titik awal terisi | [ ] |
| 2 | Initial Condition | Menjelaskan Batam-PC-FTIM, port-security F0/11, AP VLAN95, dan HSRP | [ ] |
| 3 | Symptom | Menuliskan lease PC dan ping gateway yang gagal | [ ] |
| 4 | Evidence diagnosis | Lima screenshot Langkah 1-5 ada dan nama sesuai | [ ] |
| 5 | Evidence fix | Screenshot command fix dan status F0/11 setelahnya | [ ] |
| 6 | Evidence verifikasi | Screenshot ping Batam-PC-FTIM dan observasi HSRP | [ ] |
| 7 | Diagnostic Procedure | Urutan command dan temuan dijelaskan | [ ] |
| 8 | Root Cause | Menyebut static secure MAC `dead.beef.0001` dan violation shutdown | [ ] |
| 9 | Corrective Action | Hapus static MAC, clear sticky, dan bounce F0/11 dijelaskan | [ ] |
| 10 | Verification | Port-security, ping, dan HSRP dicatat | [ ] |
| 11 | Gambar di laporan | Semua gambar muncul di section 6.3 dengan caption | [ ] |
| 12 | Keamanan | Tidak ada password/secret/running-config mentah | [ ] |
