# Tugas untuk opencode: update dokumentasi 3TIMA ke v2

Kerjakan semua tahap di bawah dari awal sampai akhir tanpa menunggu persetujuan, **kecuali** kamu kena salah satu aturan berhenti di bagian "Kapan berhenti dan bertanya".

Tugasmu hanya memperbarui **dokumentasi**. `DESIGN-BRIEF-v2.md` adalah sumber kebenaran. Baca sampai habis sebelum melakukan apa pun.

Hasil akhirnya adalah dokumentasi final yang bersih. Dokumen dibaca seolah memang ditulis begitu sejak awal, bukan sebagai catatan perubahan. Lihat aturan keras 12.

## Sebelum mulai (pengaman)

1. Kalau project memakai git, jalankan `git status`. Kalau ada perubahan yang belum di-commit, **berhenti** dan minta aku commit atau backup dulu. Jangan commit sendiri.
2. Kalau project tidak memakai git, salin semua file dokumentasi ke folder `_backup-pra-v2/` sebelum mengedit.
3. Simpan semua file kerja (`UPDATE-PLAN.md`, `UPDATE-LOG.md`, `OPEN-QUESTIONS.md`, `LIMITASI-AWAL.md`, skrip pengecekan) di folder `_opencode/`, terpisah dari dokumentasi. Isi dokumentasi tidak boleh merujuk ke file-file ini. Buat `_opencode/UPDATE-LOG.md` berisi daftar file dan tahap. Centang tiap file begitu selesai. Kalau sesi terputus, lanjutkan dari log ini dan jangan mengulang dari awal.

## Aturan keras

1. Jangan sentuh file `.pkt` atau file konfigurasi hasil ekspor. Hanya file dokumentasi (`.md` dan sejenisnya).
2. Jangan mengarang angka, perintah, atau hasil uji. Kalau brief tidak menjawab, ikuti aturan di bagian "Kapan berhenti dan bertanya".
3. Semua hal baru berstatus **Planned (belum diuji di Packet Tracer)**. Jangan menulis "berhasil", "lulus", atau "validated" untuk hal yang belum ada bukti. Catatan hasil uji lama Kampus Tanjungpinangatam boleh dipertahankan.
4. Konfigurasi CLI ditulis sebagai **konfigurasi final per device**, bukan blok delta. Perubahan dari brief langsung digabung ke blok device yang bersangkutan, lengkap dengan urutan paste dan verifikasi. Perubahan yang diminta brief: VLAN baru, nama VLAN, mask VLAN 90, mask guest Kampus Tanjungpinang, port VLAN 60 yang pindah ke Batam-Access-Perwifi-perpustakaanan di Kampus Tanjungpinangatam, serta tambahan SVI, HSRP, DHCP, trunk, route, dan ACL. Blok yang isinya berubah mendapat status **Planned** karena versi gabungannya belum diuji. Blok yang isinya tidak berubah tetap memakai status dan bukti uji lamanya. Jangan mengubah konfigurasi yang tidak diminta brief.
5. Pertahankan semua ID lama (konfigurasi dasar perangkat…register SPOF dan slot ekspansi, V-xx, AR-xx, Tahap 1 (pemasangan kabel)–J). ID baru melanjutkan urutan. ID CHG (CHG-01…CHG-16, lalu CHG-17 dan seterusnya) hanya ada di Revision History dokumen requirements. Hapus rujukan CHG dari dokumen lain.
6. Edit di tempat, satu bagian atau satu device per langkah. Jangan menulis ulang satu file penuh sekaligus. File CLI sekitar 2.600 baris dan memakai line ending CRLF: pertahankan CRLF dan urutan device-nya.
7. Kampus Tanjungpinangatam dan B harus tetap sejajar. Setiap perubahan di satu file harus ada padanannya di file Kampus Tanjungpinang, kecuali brief menyebut perbedaan sengaja.
8. Jangan mengubah port yang sudah dipakai. Cek tabel alokasi port yang ada dan pakai port kosong.
9. Bagian lahan (lantai, ruang IDF, jenis fiber, AP outdoor) hanya **didokumentasikan**. Jangan menulis perintah CLI untuk itu.
10. Jangan menghapus atau mengganti nama file. Kalau perlu file baru, buat file baru.
11. VLAN Wi-Fi klien (11, 21, 31, 41, 61, 150, 151) tidak boleh ditulis sebagai VLAN di access switch biasa. Mode wireless adalah local (central switching): VLAN itu hanya ada di jalur Batam-WLC ke core. Port AP di access switch memakai access VLAN 99 pada baseline PT (produksi VLAN 95). Lihat bagian 5.6 di brief. Perbaiki di dokumen lama kalau ada yang menulis sebaliknya.
12. Dokumentasi final harus bersih dari tracking perubahan. Di isi dokumen, hapus yang sudah ada dan jangan menambah:
    - label status perubahan seperti Baru, Berubah, Tetap, Ditambahkan, Diperbarui;
    - catatan nilai lama seperti "(sebelumnya /24)", "dulu", "versi lama", atau teks yang dicoret;
    - kata "v2", "revisi", atau "delta" untuk menjelaskan isi;
    - catatan perubahan per bagian, changelog per file, atau tabel "yang diubah";
    - TODO, catatan kerja, dan komentar yang sudah selesai.

    Satu-satunya riwayat perubahan adalah tabel Revision History di dokumen requirements. Buat ringkas: satu baris per CHG, berisi versi, ID CHG, dan satu kalimat. Dokumen lain cukup mencantumkan nomor versi di bagian atas, tanpa riwayat.

    Yang **wajib dipertahankan** karena bukan tracking: semua limitasi (limitasi PT, batasan simulasi, tabel "Nyata vs PT"), status Planned dan Validated beserta bukti ujinya, SPOF dan risiko, asumsi, dan tanda `[VERIFY]` yang masih terbuka. Kalau ragu apakah sesuatu itu tracking atau limitasi, pertahankan.

    Kalau ada file yang isinya hanya tracking (misalnya changelog terpisah), jangan dihapus. Sebutkan di laporan akhir supaya aku yang memutuskan.

## Kapan berhenti dan bertanya

**Berhenti total** (tulis pertanyaan ke `_opencode/OPEN-QUESTIONS.md`, tampilkan juga di chat, lalu tunggu jawabanku) kalau:

- Sebuah edit akan mengubah blok konfigurasi yang sudah diuji padahal perubahan itu tidak diminta brief, atau akan menghapus bukti uji atau limitasi.
- Brief bertentangan dengan isi dokumen lama dan brief tidak menjelaskan mana yang menang.
- Port core tidak cukup untuk switch baru (Batam-Access-Perwifi-perpustakaanan, Batam-Access-Asrama, Tanjungpinang-Access-Asrama, Tanjungpinang-Access-Stasiun-Laut).
- Kamu tidak yakin dokumen mana yang menjadi acuan resmi untuk sebuah angka atau tabel.
- Sebuah file perlu diubah lebih dari sekitar 30% barisnya. File CLI dikecualikan karena konfigurasinya memang digabung jadi final, tapi tetap dikerjakan satu device per langkah.
- Kamu perlu menghapus, memindahkan, atau mengganti nama file.
- Sebuah edit atau perintah gagal dua kali berturut-turut.
- Hasil skrip pengecekan di Tahap 5 menunjukkan subnet tumpang tindih atau pemakaian IP baru melewati 70% dan kamu tidak bisa memperbaikinya tanpa mengubah angka di brief.

**Jangan berhenti** untuk keraguan kecil (pilihan kata, urutan bagian, detail format). Pilih opsi paling aman, tulis catatannya di `_opencode/OPEN-QUESTIONS.md`, dan beri tanda `[VERIFY]` di dokumen yang terkait. Lanjut bekerja.

Format pertanyaan: satu paragraf pendek berisi apa yang meragukan, dua opsi, dan opsi yang kamu rekomendasikan beserta alasannya.

## Tahapan (jalankan berurutan)

**Tahap 0: Inventaris.**
Daftar semua file dokumentasi di direktori project (cari juga `vlan-ip-plan.md`, `logical-topology.md`, RTM, test matrix, SPOF register, laporan fault, expansion slot register, dan sejenisnya). Untuk tiap file tulis fungsi, versi, dan bagian yang terdampak brief. Catat kontradiksi yang ditemukan (misalnya "branch campus" di out-of-scope, jumlah fakultas, jumlah switch). Catat juga semua limitasi yang ada (judul atau ID-nya, per file) di `_opencode/LIMITASI-AWAL.md` sebagai pembanding di Tahap 5, dan bagian yang berisi tracking yang nanti dibersihkan. Simpan di `_opencode/UPDATE-PLAN.md`. Kalau ada kontradiksi yang kena aturan berhenti, berhenti di sini. Kalau tidak, lanjut ke Tahap 1.

**Tahap 1: Dokumen fondasi baru.**
Buat dokumen berbahasa sederhana: (a) latar belakang dan alasan jaringan dibutuhkan, termasuk skenario CBT dan tabel "siapa butuh apa", (b) kapasitas dan ukuran jaringan, termasuk perhitungan asrama dan tabel "Nyata vs PT", (c) perbedaan Kampus Tanjungpinangatam dan Tanjungpinang beserta alasannya, termasuk tabel lahan dan bentuk gedung, (d) desain wireless (AP per gedung, tiga jenis VLAN, mode local dan FlexConnect, pemetaan SSID, tabel jumlah AP), (e) glosarium. Isi mengikuti brief. Letakkan di folder yang sama dengan dokumen yang sudah ada.

**Tahap 2: Dokumen kontrol.**
Perbarui requirements (naik ke v1.4, Revision History ringkas dengan CHG-17 dst. sesuai aturan keras 12, kapasitas sampai desain wireless realistis, scope, acceptance criteria), plan VLAN dan IP, logical dan physical topology, port allocation, RTM, test matrix, SPOF register, expansion slot register, daftar alamat. Untuk topologi, perbarui diagram teks atau tabelnya dan sebutkan gedung tiap fakultas serta kedua asrama.

**Tahap 3: Playbook dan CLI per device (kedua kampus).**
Gabungkan ke konfigurasi final tiap device (aturan keras 4): VLAN Wi-Fi per gedung (hanya di Batam-WLC dan jalur ke core, bukan di access switch), VLAN 95 MANAJEMEN-AP (SVI, HSRP, pool `AP-UTAMA-VLAN95` dengan option 150, ACL), port AP di tiap access switch (access VLAN 99 pada baseline PT; produksi VLAN 95), dynamic interface Batam-WLC dan pemetaan SSID ke VLAN, SVI dan HSRP, DHCP pool dan helper (kecuali VLAN 110 yang memakai IP statis, lihat bagian 9 di brief), trunk allowed list, switch baru (A: Batam-Access-Perwifi-perpustakaanan dan Batam-Access-Asrama; B: Tanjungpinang-Access-Asrama dan Tanjungpinang-Access-Stasiun-Laut), VLAN khusus (A: 71, 110, 120, 150; B: 115, 150, 151), route balik Batam-Edge dan ACL PAT, dan ACL policy matrix baru. Tambahkan Fase build baru di akhir (Tahap 11 (perluasan Batam) dan seterusnya) dan limitasi PT baru. Sebut dua risiko dan minta keduanya diuji paling awal: static NAT DMZ, dan AP join lintas VLAN (VLAN 95 ke Batam-WLC di VLAN 99). Kalau AP join gagal di PT, dokumentasikan fallback: AP di VLAN 99 dengan pool diperluas.

**Tahap 4: Penyederhanaan bahasa dan pembersihan tracking.**
Terapkan panduan bahasa di bawah dan aturan keras 12 ke semua dokumen, satu file per langkah. Jangan mengubah fakta, perintah CLI, angka, atau ID. Yang berubah hanya cara menulisnya dan hilangnya tracking.

**Tahap 5: Cek konsistensi.**
- Tulis dan jalankan skrip Python kecil (`ipaddress`) yang memeriksa empat hal. Pertama, tidak ada subnet yang tumpang tindih di tiap kampus. Kedua, semua VLAN di brief ada di tabel plan IP, daftar trunk, dan ACL. Ketiga, untuk tiap VLAN Wi-Fi mahasiswa dan asrama, pemakaian = (pengguna aktif × perangkat) dibagi alamat yang tersedia, dan hasilnya tidak melebihi 70%. Keempat, tidak ada VLAN Wi-Fi klien di allowed list trunk access biasa, jumlah port AP di tiap gedung sama dengan tabel AP, dan total AP tidak melebihi kapasitas Batam-WLC (sekitar 150).
- Cari sisa nama lama (`FACULTY_A` dst.) dan referensi yang basi (jumlah VLAN, versi, jumlah switch, jumlah asrama).
- Cek bahwa Kampus Tanjungpinangatam dan B sejajar.
- Cek bahwa setiap hal baru, dan setiap blok konfigurasi yang isinya berubah, berstatus Planned.
- Cari sisa tracking (`sebelumnya`, `Baru`, `Berubah`, `v2`, `revisi`, `delta`, `TODO`, `~~`). Selain di Revision History requirements, semuanya harus sudah hilang.
- Bandingkan limitasi di dokumen dengan `_opencode/LIMITASI-AWAL.md`. Tidak boleh ada limitasi yang hilang.

**Laporan akhir (tampilkan di chat):** daftar file yang berubah, isi `_opencode/OPEN-QUESTIONS.md`, daftar hal yang harus dibuktikan di Packet Tracer oleh tim, dan daftar file yang isinya hanya tracking (kalau ada). Ingatkan juga bahwa folder `_opencode/` dan `_backup-pra-v2/` boleh aku hapus setelah semuanya dicek.

## Panduan bahasa

Pembaca utama adalah dosen dan teman sekelas yang belum tentu paham setiap istilah.

- Mulai tiap dokumen dengan "Ringkasan" 3–5 kalimat: ini dokumen apa, untuk siapa, dan apa yang perlu dilakukan pembaca.
- Kalimat pendek. Bahasa Indonesia sehari-hari yang sopan. Boleh pakai "kita" atau "tim kami".
- Istilah Inggris boleh dipakai (VLAN, trunk, HSRP), tapi jelaskan satu kali saat pertama muncul dengan satu kalimat atau analogi sederhana, dan masukkan ke glosarium.
- Setiap keputusan desain ditulis dengan tiga bagian singkat: **Apa** yang dipilih, **Kenapa**, dan **Risikonya**.
- Pakai contoh angka nyata, misalnya "250 mahasiswa × 2 perangkat = 500 alamat IP".
- Detail teknis jangan dihapus. Taruh di bagian "Detail teknis" di bawah penjelasan sederhana.
- Tabel maksimal 6 kolom dengan isi sel yang pendek.
- Hindari: pembuka "Dokumen ini bertujuan untuk…", kata seperti komprehensif, holistik, robust, seamless, leverage, "memastikan bahwa"; banyak tanda hubung panjang (—); huruf tebal di tengah kalimat; emoji; bullet berisi kalimat panjang.
- Jangan menulis meta-komentar tentang proses revisi di dalam isi dokumen. Riwayat perubahan hanya di Revision History dokumen requirements (aturan keras 12).
- Hindari pola tulisan yang terlalu rapi dan seragam. Variasikan panjang kalimat dan struktur antar bagian.
