# Evidence Troubleshooting - Aturan dan Cara Ambil

Folder ini menampung screenshot bukti untuk `FLT-01` sampai `FLT-06`. Baseline "before" bukan milik siswa; baseline ada di `_instructor/baseline/`.

## 1. Struktur

```text
evidence/
|-- README.md
|-- INDEX.md
|-- FLT-01/
|   |-- 01-symptom/
|   |-- 02-diagnosis/
|   |-- 03-fix/
|   `-- 04-after/
|-- FLT-02/ ...
`-- FLT-06/ ...
```

Setiap subfolder memiliki `.gitkeep` agar folder ikut tersimpan; checklist ada di `INDEX.md` dan worksheet masing-masing.

## 2. Penamaan

`EV-FLT-<nn>-<urut>-<stage>-<DEVICE>-<command-atau-aksi>.png`

Contoh:

```text
EV-FLT-01-03-diagnosis-Batam-Access-FTIM-show-interfaces-trunk.png
EV-FLT-04-05-diagnosis-Batam-Core-1-show-ipv6-interface-vlan10.png
EV-FLT-06-08-after-Batam-PC-FTIM-ping-internet.png
```

- Huruf kecil untuk stage dan command/aksi.
- Nama device tetap huruf besar.
- Nomor urut dua digit.
- Jangan memakai spasi; gunakan tanda hubung.
- Nama harus sama persis dengan `INDEX.md` dan checklist worksheet.

## 3. Cara mengambil screenshot di PT 9.0.1

1. Buka device yang dituju dan jalankan command sampai output selesai.
2. Pastikan prompt device, command, dan output terlihat.
3. Tekan `Win+Shift+S` (Windows) atau buka **Snipping Tool**.
4. Pilih area yang memuat prompt + command + output; jangan memotong bagian yang relevan.
5. Simpan sebagai **PNG** di folder stage yang sesuai.
6. Lebar minimal 900 px; jangan mengecilkan screenshot sampai teks tidak terbaca.
7. Untuk PC, tampilkan **Command Prompt** dan nama PC; jangan hanya menampilkan hasil ping tanpa konteks.

## 4. Yang harus terlihat

- Nama device/prompt (mis. `Batam-Core-1` atau `Batam-PC-FTIM>`).
- Command lengkap yang diketik.
- Output lengkap yang relevan.
- Untuk `show` yang panjang, ambil beberapa screenshot berurutan dan beri nomor.
- Untuk fix, tampilkan command perbaikan yang diketik dan `show` verifikasi setelahnya.

## 5. Yang tidak boleh terlihat

- `enable secret`, `username ... secret`, password WLC, WPA key, atau secret lainnya.
- `show running-config` mentah.
- Catatan pribadi, path mesin, atau data di luar lab.
- Screenshot yang hanya menampilkan sebagian output tanpa konteks.

Jika harus memeriksa running-config, gunakan `show` yang terarah. `show running-config | section ...` hanya boleh dipakai jika pipe didukung PT 9.0.1; jika tidak, gunakan `show ip interface`, `show vlan brief`, atau `show ip route` yang relevan. Jangan pernah screenshot seluruh running-config.

## 6. Setelah mengambil screenshot

1. Simpan file dengan nama yang benar.
2. Buka `evidence/INDEX.md`, ubah status `[ ]` menjadi `[x]`.
3. Isi checklist di worksheet.
4. Masukkan gambar ke `## 6. Laporan` dengan path yang sama.
