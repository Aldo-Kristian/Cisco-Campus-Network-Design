# WLC Flat VLAN 99 — Satu SSID Unik per AP

Dokumen ini adalah acuan build WLC dari nol untuk baseline Packet Tracer 9.0.1. Tujuannya:

- tidak memakai dynamic VLAN/multi-VLAN;
- semua WLAN memakai interface `management` (VLAN 0/untagged, switch native VLAN 99);
- setiap AP punya satu SSID unik, tidak ada SSID yang sama antar-AP;
- client wireless memakai DHCP `WIFI-FLAT-VLAN99` di Core-2;
- AP management PT baseline **juga VLAN 99** static; produksi tetap VLAN 95.
- Alasan VLAN 99: WLC PT hanya bisa management untagged (`VLAN Identifier 0`) dan switch memakai native 99; dynamic VLAN client gagal, AP lintas VLAN ke WLC juga gagal, sehingga AP/WLC/client harus satu L2 di VLAN 99.

> **Status implementasi dokumen:** `04-Implementation/paste-package/` dan `cli-batam.md`/`cli-tanjungpinang.md` sudah memakai port AP **access VLAN 99** dan DHCP client `WIFI-FLAT-VLAN99`. Playbook bagian 12 sudah ditulis ulang untuk baseline ini; WLC tetap dikonfigurasi manual lewat GUI.

## 1. WLC management

`Controller > Interfaces > management`

| Field | Batam | Tanjungpinang |
|---|---|---|
| Interface Name | `management` | `management` |
| VLAN Identifier | `0` | `0` |
| IP Address | `10.30.99.20` | `10.31.99.20` |
| Netmask | `255.255.255.0` | `255.255.255.0` |
| Gateway | `10.30.99.1` | `10.31.99.1` |
| Port Number | `1` | `1` |
| Enable Dynamic AP Management | ✅ | ✅ |

Switch port WLC: trunk, native VLAN 99. Port AP: access **VLAN 99** (PT baseline).

**Jangan set `VLAN Identifier = 99` di management WLC PT.** Yang didukung hanya `0`/untagged; memaksa 99 memunculkan error `Duplicate IP Address! Primary and secondary DHCP servers have the same IP Address`.

**Jangan buat dynamic interface** `mhs-f1`, `mhs-f2`, `mhs-f3`, `mhs-f4`, `pustaka`, `corp-int`, `guest-int`, `asrama-int`, `asrama-putra`, `asrama-putri`. Semua WLAN langsung ke `management`.

## 2. Daftar WLAN — satu SSID per AP

Security semua WLAN:

```text
WPA2 Personal / PSK / AES
Passphrase: 3timaAP!
```

### Batam

| AP | SSID | AP Group |
|---|---|---|
| `Batam-AP-FTIM-1` | `3TIMA-BTM-FTIM` | `AG-BTM-FTIM` |
| `Batam-AP-FTDS-1` | `3TIMA-BTM-FTDS` | `AG-BTM-FTDS` |
| `Batam-AP-FMPL-1` | `3TIMA-BTM-FMPL` | `AG-BTM-FMPL` |
| `Batam-AP-FBPI-1` | `3TIMA-BTM-FBPI` | `AG-BTM-FBPI` |
| `Batam-AP-Rektorat-IT-1` | `3TIMA-BTM-REKTORAT` | `AG-BTM-REKTORAT` |
| `Batam-AP-Perpustakaan-1` | `3TIMA-BTM-PUSTAKA` | `AG-BTM-PUSTAKA` |
| `Batam-AP-Asrama-1` | `3TIMA-BTM-ASRAMA` | `AG-BTM-ASRAMA` |

### Tanjungpinang

| AP | SSID | AP Group |
|---|---|---|
| `Tanjungpinang-AP-FKP-1` | `3TIMA-TJP-FKP` | `AG-TJP-FKP` |
| `Tanjungpinang-AP-FPP-1` | `3TIMA-TJP-FPP` | `AG-TJP-FPP` |
| `Tanjungpinang-AP-FAPP-1` | `3TIMA-TJP-FAPP` | `AG-TJP-FAPP` |
| `Tanjungpinang-AP-FKBM-1` | `3TIMA-TJP-FKBM` | `AG-TJP-FKBM` |
| `Tanjungpinang-AP-Rektorat-IT-1` | `3TIMA-TJP-REKTORAT` | `AG-TJP-REKTORAT` |
| `Tanjungpinang-AP-Asrama-Putra-1` | `3TIMA-TJP-ASRAMA-PUTRA` | `AG-TJP-ASRAMA-PUTRA` |
| `Tanjungpinang-AP-Asrama-Putri-1` | `3TIMA-TJP-ASRAMA-PUTRI` | `AG-TJP-ASRAMA-PUTRI` |
| `Tanjungpinang-AP-Stasiun-Laut-1` | `3TIMA-TJP-LAUT` | `AG-TJP-LAUT` |

## 3. Cara membuat di WLC

> **Wizard PT mewajibkan Employee Network.** Isi Employee Network dengan SSID AP pertama (`3TIMA-BTM-FTIM` / `3TIMA-TJP-FKP`), security WPA2 Personal, passphrase `3timaAP!`. Jangan membuat `TEMP-WLAN` kalau tidak perlu. Setelah wizard, buka WLAN itu dan ubah Interface ke `management`; WLAN ini yang dirapikan, bukan dihapus. WLAN sisanya dibuat manual.

**WLAN pertama** (`3TIMA-BTM-FTIM` / `3TIMA-TJP-FKP`) sudah dibuat wizard. Buka WLAN itu, jangan Create New:

1. General: Status = Enabled, Interface/Interface Group = `management`.
2. Security > Layer 2: WPA+WPA2, WPA2 Policy + AES, PSK Enable/ASCII, passphrase `3timaAP!`.
3. Apply.

**WLAN sisanya** (semua baris tabel selain yang pertama):

1. `WLANs > Create New > Go`.
2. Profile Name = SSID = nama di tabel.
3. General:
   - Status: Enabled
   - Interface/Interface Group: `management`
4. Security > Layer 2:
   - WPA+WPA2
   - WPA2 Policy + AES
   - PSK Enable, ASCII
   - Passphrase `3timaAP!`
5. Apply.

Lalu AP Group (opsional):

1. `WLANs > Advanced > AP Groups`.
2. Buat group sesuai nama `AG-...`.
3. Tambahkan hanya AP yang sesuai.
4. Tambahkan hanya WLAN/SSID yang sesuai.

Jika PT tidak mendukung AP Group, semua AP akan memancarkan semua SSID. SSID tetap unik, jadi client bisa memilih SSID AP yang dituju; catat limitasi AP group.

## 4. DHCP client

Di `Batam-Core-2`:

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.149
ip dhcp excluded-address 10.30.99.200 10.30.99.254
ip dhcp pool WIFI-FLAT-VLAN99
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 dns-server 10.30.70.10
```

Di `Tanjungpinang-Core-2`:

```text
ip dhcp excluded-address 10.31.99.1 10.31.99.149
ip dhcp excluded-address 10.31.99.200 10.31.99.254
ip dhcp pool WIFI-FLAT-VLAN99
 network 10.31.99.0 255.255.255.0
 default-router 10.31.99.1
 dns-server 10.31.70.10
```

AP static management PT baseline VLAN 99:

| Batam AP | IP |
|---|---|
| FTIM-1 | `10.30.99.101` |
| FTDS-1 | `10.30.99.102` |
| FMPL-1 | `10.30.99.103` |
| FBPI-1 | `10.30.99.104` |
| Rektorat-IT-1 | `10.30.99.105` |
| Perpustakaan-1 | `10.30.99.106` |
| Asrama-1 | `10.30.99.107` |

| Tj AP | IP |
|---|---|
| FKP-1 | `10.31.99.101` |
| FPP-1 | `10.31.99.102` |
| FAPP-1 | `10.31.99.103` |
| FKBM-1 | `10.31.99.104` |
| Rektorat-IT-1 | `10.31.99.105` |
| Asrama-Putra-1 | `10.31.99.106` |
| Asrama-Putri-1 | `10.31.99.107` |
| Stasiun-Laut-1 | `10.31.99.108` |

Gateway AP: `10.30.99.1` / `10.31.99.1`; controller: `10.30.99.20` / `10.31.99.20`.

## 5. Tes per AP

Untuk setiap AP:

1. Matikan/disable AP group lain jika memungkinkan, atau dekatkan laptop ke AP tersebut.
2. Connect laptop ke SSID unik AP itu, passphrase `3timaAP!`.
3. Cek:
   ```text
   ipconfig /all
   ping 10.30.99.1
   ping 10.30.70.10
   ```
4. Client harus dapat `10.30.99.x` / `10.31.99.x`.

## 6. Batasan

- PT 9.0.1 tidak meneruskan client ke dynamic VLAN; karena itu flat VLAN 99.
- AP Group bisa tidak didukung penuh; jika tidak, semua AP memancarkan semua SSID unik.
- Produksi tetap memakai SSID role-based dan VLAN per gedung; dokumen ini hanya baseline PT.
- Sebelum power cycle: `write memory` di semua IOS, simpan project PT, dan cek startup-config.
