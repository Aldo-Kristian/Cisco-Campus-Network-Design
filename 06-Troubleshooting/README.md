# Troubleshooting 3TIMA - Panduan Kerja

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

Dokumen ini adalah indeks dan aturan main untuk lima skenario wajib (`FLT-01` sampai `FLT-05`) dan satu skenario opsional (`FLT-06`). Setiap worksheet adalah **tutorial langkah-demi-langkah**: device, command, expected output, command fix, dan kriteria verifikasi sudah ditulis. Setiap skenario dikerjakan pada **file Packet Tracer terpisah** yang diberikan oleh instruktur. Topologi sehat tidak disertakan di folder ini.

> **Status di lab:** semua skenario berstatus **Planned**; worksheet berstatus **Tutorial available**. Ubah ke **Validated** hanya setelah screenshot/evidence lengkap. Jangan memakai istilah "Complete" tanpa bukti.

## 1. Prasyarat

- Cisco Packet Tracer **9.0.1**.
- File skenario diterima terpisah dari instruktur:
  - `FLT-01-fault.pkt`
  - `FLT-02-fault.pkt`
  - `FLT-03-fault.pkt`
  - `FLT-04-fault.pkt`
  - `FLT-05-fault.pkt`
  - `FLT-06-fault.pkt` (opsional)
- File `3TIMA-REWORK.pkt` tidak dilacak Git (di-ignore); jangan mencari atau mengubahnya.
- Baca `04-Implementation/cli-batam.md` dan `03-Addressing/vlan-ip-plan.md` sebagai referensi konfigurasi normal.
- Jangan membuka `06-Troubleshooting/_instructor/`; folder itu hanya untuk instruktur.

## 2. Daftar skenario

| ID | Layer | Titik awal (gejala/PC awal) | Estimasi | Worksheet | Evidence |
|---|---|---|---|---|---|
| FLT-01 | Layer 2 | Batam-PC-FTIM/Batam-AP-FTIM-1 kehilangan konektivitas ke VLAN lokal | 20-25 menit | [`fault-01-layer2.md`](fault-01-layer2.md) | `evidence/FLT-01/` |
| FLT-02 | Layer 3 | Batam-PC-FTIM dapat mengakses layanan internal, tidak dapat mencapai Internet | 20-25 menit | [`fault-02-routing.md`](fault-02-routing.md) | `evidence/FLT-02/` |
| FLT-03 | DHCP | Batam-PC-FTIM tidak mendapat alamat IPv4; alamat `169.254.x.x` | 15-20 menit | [`fault-03-dhcp.md`](fault-03-dhcp.md) | `evidence/FLT-03/` |
| FLT-04 | IPv6 | Batam-PC-FTIM mendapat IPv4, tetapi tidak mendapat alamat IPv6/SLAAC | 20-25 menit | [`fault-04-ipv6-wlan.md`](fault-04-ipv6-wlan.md) | `evidence/FLT-04/` |
| FLT-05 | Security | Batam-PC-FTIM tidak dapat ping gateway; port Batam-Access-FTIM F0/11 err-disabled; AP VLAN95 normal | 20-25 menit | [`fault-05-security-fhrp.md`](fault-05-security-fhrp.md) | `evidence/FLT-05/` |
| FLT-06 (opsional) | Services/NAT | Batam-PC-FTIM dapat ping internal, tidak dapat ping `198.51.100.10`; translasi NAT tidak muncul | 20-25 menit | [`fault-06-services-nat.md`](fault-06-services-nat.md) | `evidence/FLT-06/` |

Catatan cakupan:

- **FLT-04** hanya menilai IPv6/SLAAC. WLAN **tidak di-scope: AP/WLC belum terbukti join** pada baseline; jangan menambah fault WLAN.
- **FLT-05** memakai fault port-security pada Batam-Access-FTIM F0/11. FHRP VLAN 10 hanya observasi di Bagian B; tidak ada fault HSRP tambahan.
- **FLT-06** pada paket ini adalah latihan layanan NAT. Sheet `Fault Scenarios` sudah disamakan ke Services/NAT; requirement opsional menyebut services/ACL, dan divergensi ini dicatat di kolom Catatan workbook.

## 3. Cara mengerjakan tutorial

Kerjakan setiap worksheet dari Langkah 1 sampai Langkah 8, berurutan:

1. Buka langkah dan baca **Device**, **Command**, dan **Expected output**.
2. Ketik command persis seperti tertulis. Untuk PC, gunakan Command Prompt.
3. Bandingkan output dengan expected. Jika berbeda, baca catatan **Jika output berbeda**.
4. Ambil screenshot evidence dengan nama file yang tertera.
5. Pada langkah fix, ketik command perbaikan yang diberikan, lalu lanjutkan ke langkah verifikasi.
6. Isi observasi aktual di Section 6 dan ceklis Section 5.

Jangan melompat ke langkah fix sebelum menyelesaikan langkah diagnosis. Semua command fix dan verifikasi sudah tersedia di worksheet.

## 4. Aturan kerja

- Satu fault per file `.pkt`. Jangan mencampur dua fault.
- Gunakan command fix yang tertulis di worksheet; jangan menambah perubahan lain.
- Setelah langkah fix, simpan file `.pkt` dengan Ctrl+S; jangan menimpa file asli.
- Catat setiap command yang diketik, termasuk command yang gagal.
- Jangan menghapus atau menimpa file `.pkt` asli.
- Jangan menggunakan `no shutdown` massal atau mengubah VLAN/trunk di luar langkah yang diinstruksikan.
- Jika command tidak dikenali PT 9.0.1, catat `[VERIFY-PT]` dan gunakan alternatif yang tercantum.
- Jangan bekerja pada `_instructor/`; folder itu berisi materi instruktur.

## 5. Aturan evidence

- Format: **PNG**, lebar minimal 900 px; gunakan `Win+Shift+S` atau Snipping Tool.
- Nama file: `EV-FLT-<nn>-<urut>-<stage>-<DEVICE>-<command-atau-aksi>.png`
  - Contoh: `EV-FLT-01-03-diagnosis-Batam-Access-FTIM-show-interfaces-trunk.png`
  - Huruf kecil untuk stage/command; nama device tetap huruf besar.
- Stage: `01-symptom`, `02-diagnosis`, `03-fix`, `04-after`.
- Setiap screenshot harus menunjukkan **prompt device + command + output**. Untuk PC, tampilkan Command Prompt dengan `ipconfig`/`ping` dan nama PC terlihat.
- Jangan screenshot `show running-config` mentah. Gunakan `show` yang terarah. Jika terpaksa memakai `show running-config | section ...`, cek dukungan pipe di PT 9.0.1 terlebih dahulu (`[VERIFY-PT]`); jangan pernah menampilkan `enable secret`, `username ... secret`, WPA key, atau password WLC.
- Jangan memotong output yang relevan. Jika output panjang, ambil beberapa screenshot berurutan dan beri nomor.
- Setiap evidence dicatat di [`evidence/INDEX.md`](evidence/INDEX.md) dan di checklist worksheet.
- Baseline "before" adalah milik instruktur di `_instructor/`; siswa hanya mengambil `symptom`, `diagnosis`, `fix`, `after`.

## 6. Cara melapor

1. Section 6 sudah berisi teks lengkap Initial Condition, Symptom, Diagnostic Procedure, Root Cause, Corrective Action, dan Verification. Ganti placeholder `[Observasi aktual: ...]` dengan nilai yang Anda lihat.
2. Masukkan gambar dengan sintaks gambar Markdown: teks alternatif dalam kurung siku, lalu path `evidence/FLT-0X/...`; tambahkan caption `*Gambar n. ...*`.
3. Ceklis tabel `## 5. Checklist evidence` dan `## 7. Checklist kelengkapan dokumentasi`.
4. Pastikan semua nama file evidence sama dengan `evidence/INDEX.md`.
5. Kumpulkan worksheet + folder `evidence/FLT-0X/`; jangan mengumpulkan file `.pkt` tanpa izin instruktur.

## 7. Aturan keselamatan

- Jangan menampilkan password, secret, WPA key, atau isi `show running-config` mentah di screenshot.
- Jangan mengubah perangkat lain hanya untuk "melihat apa yang terjadi".
- Jika perbaikan memutus akses SSH (misalnya pada skenario Layer 2), gunakan tab **CLI** atau **Console** di Packet Tracer.
- Jika ragu, berhenti dan tulis `[VERIFY]` di laporan; jangan menebak.
