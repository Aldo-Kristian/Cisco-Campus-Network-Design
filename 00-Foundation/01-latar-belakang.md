# Latar Belakang dan Alasan Jaringan 3TIMA

## Ringkasan
3TIMA punya dua kampus: Batam dan Tanjungpinang. Keduanya melayani ribuan mahasiswa, dosen, staf, tamu, dan penghuni asrama. Jaringan dibutuhkan karena hampir semua kegiatan kampus sekarang bergantung pada koneksi: absensi, materi kuliah, ujian, portal nilai, dan komunikasi. Dokumen ini menjelaskan siapa saja yang memakai jaringan dan kebutuhan apa yang harus dijawab.

## Kampus Batam

Batam adalah kawasan industri dan perdagangan bebas yang dekat dengan Singapura. Banyak pabrik elektronik, galangan kapal, pelabuhan, dan pusat data di sekitar kota. Lulusan yang dicari industri sudah terbiasa dengan mesin otomasi, cloud, keamanan siber, dan logistik. Karena itu kampus Batam punya laboratorium yang berat dan beberapa alat yang berbahaya kalau tersambung ke jaringan umum, misalnya PLC pabrik dan alat uji keamanan.

Mitra industri dan tamu dari luar negeri sering datang. Portal kampus harus bisa dibuka dari luar, tetapi jaringan dalam tidak boleh ikut terbuka. Lahan di Batam sempit dan mahal, sehingga kampus dibangun padat dan bertingkat. Ada asrama kecil untuk mahasiswa internasional dan penerima beasiswa. Mahasiswa lain diasumsikan tinggal di kos sekitar kampus.

Perkiraan kapasitas: 4.000 mahasiswa terdaftar. Saat puncak siang sekitar 1.200 mahasiswa online bersamaan, ditambah sekitar 150 penghuni asrama pada malam hari.

Sumber karakter kota: situs resmi BP Batam, https://www.bpbatam.go.id/.

## Kampus Tanjungpinang

Tanjungpinang adalah ibu kota Provinsi Kepulauan Riau. Wilayahnya kepulauan, dan ekonominya bertumpu pada laut, perikanan, pariwisata, dan pemerintahan. Banyak mahasiswa datang dari pulau lain dan tinggal di asrama, sehingga beban jaringan malam hari besar. Fakultas Kelautan punya fasilitas di tepi laut yang jauh dari kampus utama.

Acara pariwisata dan pemerintahan sering mendatangkan banyak tamu sekaligus. Internet di wilayah kepulauan lebih terbatas dan lebih mahal, jadi pemakaian harus diatur. Lahan relatif lebih lapang, sehingga gedung lebih rendah dan tersebar lebih jauh.

Perkiraan kapasitas: 3.000 mahasiswa terdaftar. Saat puncak siang sekitar 1.000 mahasiswa online bersamaan, ditambah sekitar 400 penghuni asrama pada malam hari.

Sumber karakter daerah: situs resmi Pemerintah Provinsi Kepulauan Riau, https://kepriprov.go.id/.

## Kenapa jaringan ini dibutuhkan

Ada tiga tekanan utama.

Pertama, jumlah pengguna. Lebih dari 1.000 mahasiswa bisa online bersamaan di satu kampus. Kalau setiap mahasiswa membawa HP dan laptop, satu kampus bisa punya lebih dari 2.000 perangkat aktif. Jaringan harus menyediakan alamat IP, jalur, dan kapasitas Wi-Fi yang cukup.

Kedua, ujian berbasis komputer. Ujian CBT serentak membuat semua mahasiswa membuka server ujian pada jam yang sama. Kalau jaringan gagal, ujian batal. Karena itu jumlah alamat IP, jumlah AP, redundansi dua core, lease DHCP pendek, dan izin HTTPS ke server ujian harus direncanakan sejak awal.

Ketiga, data sensitif. Nilai, data mahasiswa, dan data keuangan tidak boleh dibuka dari Wi-Fi umum. UU PDP No. 27 Tahun 2022 menuntut data pribadi dilindungi. Jaringan harus memisahkan pengguna dan memberi aturan akses yang jelas.

## Skenario puncak: ujian CBT serentak

Skenario ini dipakai untuk menguji desain. Seribu lebih mahasiswa membuka Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`) di VLAN 70, yang menjadi portal dan host ujian CBT, pada jam yang sama. Jaringan harus tetap memberi alamat IP, jalur ke server, dan akses HTTPS. Kalau satu core mati, gateway harus tetap hidup melalui HSRP. Kalau satu link putus, jalur lain harus mengambil alih.

Yang dibuktikan di Packet Tracer bukan ribuan klien, tetapi logikanya: VLAN, DHCP, routing, ACL, HSRP, dan failover pada beberapa klien contoh. Kapasitas ribuan pengguna dibuktikan dengan perhitungan di `02-kapasitas.md`.

## Siapa butuh apa

| Pengguna | Kebutuhan | Fitur yang menjawab |
|---|---|---|
| Mahasiswa | Wi-Fi stabil di kelas, perpustakaan, dan asrama; akses SIAKAD, e-learning, dan CBT | VLAN Wi-Fi per gedung, DHCP lease pendek, HSRP |
| Dosen dan staf | Wi-Fi dan kabel yang aman; akses data nilai dan administrasi | VLAN staf kabel per fakultas, VLAN 90, VLAN 50 |
| Dekan fakultas | Lab fakultas berjalan tanpa terganggu fakultas lain | VLAN per fakultas, lab khusus di VLAN sendiri |
| Rektorat dan keuangan | Data mahasiswa dan keuangan tidak bisa dibuka dari Wi-Fi umum | VLAN 50 dengan ACL ketat |
| Tamu dan mitra | Internet saja, tanpa menyentuh jaringan dalam | VLAN 80 guest, ACL guest |
| Tim IT | Satu tempat kelola, tahu titik lemah, bisa menambah gedung tanpa mengganti IP | VLAN 99, SSH dari Batam-PC-Pengelola-Jaringan, SPOF register, slot cadangan |
| Penghuni asrama | Wi-Fi malam hari untuk kuliah dan hiburan | VLAN asrama terpisah, lease 2 jam |
| Lab industri dan siber | Alat berbahaya tidak boleh menyentuh jaringan kampus | VLAN 110 dan 120 terisolasi |

## Keputusan desain

**Apa:** dua kampus dipisah secara logis, masing-masing punya core, edge, dan ISP sendiri.
**Kenapa:** kebutuhan pengguna berbeda, dan gangguan di satu kampus tidak boleh menjatuhkan kampus lain.
**Risikonya:** biaya perangkat dan konfigurasi bertambah. Kedua kampus harus dijaga tetap sejajar agar tidak ada yang tertinggal.

**Apa:** Wi-Fi mahasiswa dipisah dari VLAN kabel fakultas.
**Kenapa:** data staf dan lab lebih sensitif. Kalau digabung dengan ratusan HP, satu masalah Wi-Fi bisa mengganggu lab.
**Risikonya:** jumlah VLAN bertambah dan WLC harus memetakan lebih banyak SSID ke VLAN.
