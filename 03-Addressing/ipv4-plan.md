# IPv4 Addressing Plan - 3TIMA Campus Network

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

| Document Information | Value |
|---|---|
| Project | SRWE Final Project - Class A |
| Document | IPv4 Addressing Plan |
| Version | 1.5 |
| Date | 5 December 2026 |
| Status | Approved addressing baseline for two campuses; pending interface validation |
| Reference | `project-requirements.md` 1.4, `network-architecture.md`, `logical-topology.md`, `physical-topology.md`, `vlan-ip-plan.md`, `00-Foundation/02-kapasitas.md` |

---

## 1. Purpose

This document defines the IPv4 addressing strategy for both 3TIMA campuses.

It covers campus address space, VLAN subnet allocation, HSRP gateway addresses, Core SVI addresses, infrastructure addressing, DHCPv4 allocation, routed transit links, the external test network, and verification requirements.

The complete per-device IP register is in `vlan-ip-plan.md`. IPv6 addressing is in `ipv6-plan.md`.

## 2. Addressing Strategy

### 2.1 Batamddress Space

| Parameter | Batam | Tanjungpinang |
|---|---|---|
| Campus Supernet | `10.30.0.0/16` | `10.31.0.0/16` |
| Address Type | Private IPv4 | Private IPv4 |
| Wired / service subnet | `/24` | `/24` |
| Student Wi-Fi subnet | `/22` per building | `/22` per building |
| Library Wi-Fi subnet | `/22` | `/23` |
| Dormitory subnet | `/23` | `/22` per dormitory |
| Guest subnet | `/24` | `/23` |
| Staff Wi-Fi subnet | `/23` | `/23` |
| Default Gateway Convention | `.1` | `.1` |
| Batam-Core-1 SVI Convention | `.2` | `.2` |
| Batam-Core-2 SVI Convention | `.3` | `.3` |
| Routed Transit Block | `10.30.100.0/24` (subdivided into `/30`) | `10.31.100.0/24` (subdivided into `/30`) |
| External Documentation Ranges | `203.0.113.0/24`, `198.51.100.0/24` (RFC 5737) | same |

Each routed VLAN receives a unique subnet. Wi-Fi client VLANs use /22 or /23 to hold hundreds of devices; wired and service VLANs use /24. Point-to-point routed links use /30 subnets. The external (ISP-side) addressing uses the RFC 5737 documentation ranges and is outside the campus supernets.

### 2.2 Address Allocation Principles

1. Each VLAN uses a unique, non-overlapping subnet on each campus.
2. The first usable address `.1` is reserved for the HSRP virtual gateway where HSRP is configured.
3. Core SVI addresses use `.2` and `.3`.
4. Infrastructure devices and servers use static addresses or documented reservations.
5. DHCP pools must exclude gateway and infrastructure addresses. Server-PT has no exclusion list, so the pool Start IP is set to `.21` (Start-IP method). IOS pools on Batam-Core-2 use real `ip dhcp excluded-address`.
6. Routed transit links use separate `/30` subnets. VLAN 100 (`10.30.100.8/30` and `10.31.100.8/30`) is carried only on Po1.
7. PAT is configured on each edge router so the private supernet does not leak to the simulated ISP.
8. All final assignments are recorded in `vlan-ip-plan.md`.
9. Wi-Fi client VLANs are not configured on ordinary access switches. Production AP ports use access VLAN 95; the PT baseline uses access VLAN 99.
10. VLAN 110 uses static addresses and has no DHCP pool.

## 3. VLAN IPv4 Subnet Allocation

| VLAN | Name | Batam Network | Tanjungpinang Network |
|---:|---|---|---|
| 10 | KABEL-FTIM / KABEL-FKP | 10.30.10.0/24 | 10.31.10.0/24 |
| 20 | KABEL-FTDS / KABEL-FPP | 10.30.20.0/24 | 10.31.20.0/24 |
| 30 | KABEL-FMPL / KABEL-FAPP | 10.30.30.0/24 | 10.31.30.0/24 |
| 40 | KABEL-FBPI / KABEL-FKBM | 10.30.40.0/24 | 10.31.40.0/24 |
| 50 | KABEL-ADMINISTRASI | 10.30.50.0/24 | 10.31.50.0/24 |
| 60 | KABEL-PERPUSTAKAAN | 10.30.60.0/24 | 10.31.60.0/24 |
| 70 | SERVER-INTERNAL | 10.30.70.0/24 | 10.31.70.0/24 |
| 80 | WIFI-TAMU | 10.30.80.0/24 | 10.31.80.0/23 |
| 90 | WIFI-STAF | 10.30.90.0/23 | 10.31.90.0/23 |
| 95 | MANAJEMEN-AP | 10.30.95.0/24 | 10.31.95.0/24 |
| 99 | MANAJEMEN-PERANGKAT | 10.30.99.0/24 | 10.31.99.0/24 |
| 11 | WIFI-MAHASISWA-FTIM / WIFI-MAHASISWA-FKP | 10.30.128.0/22 | 10.31.128.0/22 |
| 21 | WIFI-MAHASISWA-FTDS / WIFI-MAHASISWA-FPP | 10.30.132.0/22 | 10.31.132.0/22 |
| 31 | WIFI-MAHASISWA-FMPL / WIFI-MAHASISWA-FAPP | 10.30.136.0/22 | 10.31.136.0/22 |
| 41 | WIFI-MAHASISWA-FBPI / WIFI-MAHASISWA-FKBM | 10.30.140.0/22 | 10.31.140.0/22 |
| 61 | WIFI-PERPUSTAKAAN | 10.30.144.0/22 | 10.31.144.0/23 |
| 71 | SERVER-DMZ | 10.30.71.0/24 | - |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | - |
| 120 | LAB-SIBER | 10.30.120.0/24 | - |
| 150 | WIFI-ASRAMA / WIFI-ASRAMA-PUTRA | 10.30.148.0/23 | 10.31.148.0/22 |
| 151 | WIFI-ASRAMA-PUTRI | - | 10.31.152.0/22 |
| 115 | STASIUN-LAUT | - | 10.31.115.0/24 |

**VLAN 100 (TRANSIT-INTI) is not a `/24` user subnet.** It is a routed `/30` transit (`10.30.100.8/30` and `10.31.100.8/30`) carried only on Po1; see section 7.2. VLAN 998 (`TIDAK-DIPAKAI`) and VLAN 999 (`NATIVE-TRUNK`) have no IPv4 subnet or SVI in the baseline.

## 4. Default Gateway and HSRP Addressing

### 4.1 Address Convention

| Address | Batam | Tanjungpinang |
|---|---|---|
| `.1` | HSRP Virtual IP | HSRP Virtual IP |
| `.2` | Batam-Core-1 SVI | Tanjungpinang-Core-1 SVI |
| `.3` | Batam-Core-2 SVI | Tanjungpinang-Core-2 SVI |

Example - VLAN 10: HSRP `.1`; Batam-Core-1 `.2`; Batam-Core-2 `.3`. The same convention applies to every routed VLAN using HSRP on both campuses.

### 4.2 HSRP Roles

| VLAN | Batam Active | Tanjungpinang Active | STP Root |
|---:|---|---|---|
| 10, 30, 50, 70, 90, 95 | Batam-Core-1 | Tanjungpinang-Core-1 | Active core |
| 20, 40, 60, 80, 99 | Batam-Core-2 | Tanjungpinang-Core-2 | Active core |
| 11, 31 | Batam-Core-1 | Tanjungpinang-Core-1 | Active core |
| 21, 41, 61 | Batam-Core-2 | Tanjungpinang-Core-2 | Active core |
| 71, 110 | Batam-Core-1 | - | Active core |
| 120, 150 (Batam) | Batam-Core-2 | - | Active core |
| 115, 151 | - | Tanjungpinang-Core-1 | Active core |
| 150 (Tanjungpinang) | - | Tanjungpinang-Core-2 | Active core |
| 100 (TRANSIT-INTI) | None | None | None |

Rules:

- HSRP group number equals the VLAN ID. Preemption is enabled on all core switches.
- The STP root for each VLAN is the same switch as the HSRP Active router, so Layer 2 and Layer 3 forwarding paths coincide.
- The virtual IP remains `.1` in every VLAN; `.2` is the first core and `.3` is the second core regardless of the Active role.
- **VLAN 100 has no HSRP virtual IP.** The transit subnet is point-to-point only.
- The designated IPv6 Router Advertisement sender for each VLAN is the HSRP Active core for that VLAN (see `ipv6-plan.md`). IPv6 does not use HSRP and does not change any IPv4 address.
- `Tanjungpinang-Access-Stasiun-Laut` has HSRP on both cores but only one uplink; if the uplink fails, the sea station is isolated. This is a documented SPOF.

HSRP must be verified using active/standby status and a gateway continuity test.

## 5. Infrastructure Addressing

### 5.1 Server Farm — VLAN 70

Network: `10.30.70.0/24`.

| Address | Assignment | Type |
|---|---|---|
| 10.30.70.1 | HSRP Virtual Gateway | Virtual |
| 10.30.70.2 | Batam-Core-1 SVI | Static |
| 10.30.70.3 | Batam-Core-2 SVI | Static |
| 10.30.70.10 | **Batam-Server-DHCP-DNS** — DHCPv4 server + active DNS service | Static |
| 10.30.70.11 | Dedicated DNS server reservation | Reserved (not built) |
| 10.30.70.12 | **Batam-Server-Web-Portal** — HTTPS campus portal | Static |
| 10.30.70.13 | **Batam-Server-Operasional** — AAA/Syslog/NTP reservation | Reserved |
| 10.30.70.14–20 | Additional server reservations | Reserved |
| 10.30.70.21–254 | Remaining usable addresses | DHCP or documented static allocation |

- **DNS is active on `.10`** (co-located with DHCP on a Server-PT). Clients are configured with DNS `10.30.70.10`.
- **Batam-Server-Web-Portal `.12`** hosts the HTTPS portal (HTTP off).
- **Batam-Server-Operasional `.13`** is a reserved expansion slot (AAA/RADIUS, Syslog, NTP). Not built.
- **Dedicated DNS `.11`** remains reserved; address stays allocated for future split.
- `.14–.20` reserved infrastructure range ends at `.20` per convention.

Tanjungpinang mirrors VLAN 70 with `10.31.70.0/24`: Tanjungpinang-Server-DHCP-DNS `.10`, Tanjungpinang-Server-Web-Portal `.12`, and Tanjungpinang-Server-Operasional `.13` reserved. Batam also has a DMZ in VLAN 71: `10.30.71.10` for Batam-Server-Portal-Riset-DMZ, with `.1` as the HSRP gateway. The DMZ server is reachable from outside through static NAT on Batam-Edge using the explicit outside address `203.0.113.2:443`; the `interface` form is rejected by PT 9.0.1.

### 5.2 Management — VLAN 99

Batam network: `10.30.99.0/24`. Tanjungpinang network: `10.31.99.0/24`.

| Address | Batam Device | Tanjungpinang Device | Type |
|---|---|---|---|
| .1 | HSRP Virtual Gateway | HSRP Virtual Gateway | Virtual |
| .2 | Batam-Core-1 SVI | Tanjungpinang-Core-1 SVI | Static |
| .3 | Batam-Core-2 SVI | Tanjungpinang-Core-2 SVI | Static |
| .10 | Batam-Access-FTIM | Tanjungpinang-Access-FKP | Static |
| .11 | Batam-Access-FTDS | Tanjungpinang-Access-FPP | Static |
| .12 | Batam-Access-FMPL | Tanjungpinang-Access-FAPP | Static |
| .13 | Batam-Access-FBPI | Tanjungpinang-Access-FKBM | Static |
| .14 | Batam-Access-Rektorat-IT | Tanjungpinang-Access-Rektorat-IT | Static |
| .15 | Batam-Access-Perpustakaan | Tanjungpinang-Access-Asrama | Static |
| .16 | Batam-Access-Asrama | Tanjungpinang-Access-Stasiun-Laut | Static |
| .20 | WLC | Tanjungpinang-WLC | Static |
| .30 | Batam-PC-Pengelola-Jaringan | Batam-PC-Pengelola-Jaringan | Static |
| .101-.107 / .101-.108 | AP static (PT baseline) | AP static (PT baseline) | Static VLAN 99 |
| .150-.199 | Client Wi-Fi `WIFI-FLAT-VLAN99` | Client Wi-Fi `WIFI-FLAT-VLAN99` | DHCP PT baseline |

- **Batam-PC-Pengelola-Jaringan `.30`** is the authorized management source on each campus. The policy matrix denies VLAN 99 from all other VLANs; VTY `access-class` permits only the campus Batam-PC-Pengelola-Jaringan.
- Production AP management addresses come from `AP-UTAMA-VLAN95` in VLAN 95 (`.10-.250`), which advertises the WLC with DHCP **option 150**; the 3702i does not join with option 43 (limitasi AP discovery butuh DHCP option 150). **PT baseline:** APs are static VLAN 99 (`.101-.107` / `.101-.108`), WLC management is untagged native 99, all WLANs map to `management`, and clients use `WIFI-FLAT-VLAN99` (`.150-.199`); see `07-Documentation/session-decisions-20261212.md`.
- The WLC GUI is reached from Batam-PC-Pengelola-Jaringan. Batam-PC-Administrasi-Kampus and other VLANs are denied by the policy matrix (by design, not an error).
- Edge routers are managed through their transit interfaces from Batam-PC-Pengelola-Jaringan. ISP routers are console-only.

### 5.3 Other Client VLANs

For VLANs 10, 20, 30, 40, 50, 60, 80, 90, 11, 21, 31, 41, 61, 71, 120, 150 and 151:

- `.1`: HSRP Virtual IP
- `.2`: first core SVI
- `.3`: second core SVI
- `.4–.20`: reserved for infrastructure or static assignments (`.20` on WLC client VLANs is used by the WLC dynamic interfaces, section 5.4)
- `.21` sampai alamat terakhir subnet. Untuk /22, alamat terakhir adalah oktet ketiga +3 (misalnya `10.30.128.21–10.30.131.254`); untuk /23, oktet ketiga +1 (misalnya `10.31.144.21–10.31.145.254`).

VLAN 95 uses `.10–.250` for APs and `.1–.9` / `.251–.254` for network and reserved addresses. VLAN 110 uses static `.10–.200` and no DHCP.

### 5.4 WLC Dynamic Interfaces

The WLC carries SSID traffic on tagged dynamic interfaces over the `Batam-Access-Rektorat-IT` / `Tanjungpinang-Access-Rektorat-IT` F0/2 trunk. Their addresses sit inside the reserved `.4–.20` range, below the DHCP Start IP `.21`, so they are never leased to clients.

| Interface | VLAN | Batam Address | Tanjungpinang Address | SSID |
|---|---:|---|---|---|
| `mhs-f1` | 11 | 10.30.128.20/22 | 10.31.128.20/22 | Kampus-Mahasiswa |
| `mhs-f2` | 21 | 10.30.132.20/22 | 10.31.132.20/22 | Kampus-Mahasiswa |
| `mhs-f3` | 31 | 10.30.136.20/22 | 10.31.136.20/22 | Kampus-Mahasiswa |
| `mhs-f4` | 41 | 10.30.140.20/22 | 10.31.140.20/22 | Kampus-Mahasiswa |
| `pustaka` | 61 | 10.30.144.20/22 | 10.31.144.20/23 | Kampus-Mahasiswa |
| `corp-int` | 90 | 10.30.90.20/23 | 10.31.90.20/23 | Kampus-Staf |
| `guest-int` | 80 | 10.30.80.20/24 | 10.31.80.20/23 | Kampus-Tamu |
| `asrama-int / asrama-putra` | 150 | 10.30.148.20/23 | 10.31.148.20/22 | Kampus-Asrama / Kampus-Asrama-Putra |
| `asrama-putri` | 151 | - | 10.31.152.20/22 | Kampus-Asrama-Putri |

> Production uses one role-based `Kampus-Mahasiswa` SSID with per-AP-group interface overrides. The PT baseline uses flat VLAN 99 and one unique SSID per AP (`3TIMA-BTM-*` / `3TIMA-TJP-*`); the per-building `Kampus-Mahasiswa-F1`..`F4`/`Pustaka` names are compatibility names, not the production target.

## 6. DHCPv4 Design

### 6.1 DHCP Server

| Parameter | Batam | Tanjungpinang |
|---|---|---|
| Server device | Batam-Server-DHCP-DNS (`10.30.70.10`) | Tanjungpinang-Server-DHCP-DNS (`10.31.70.10`) |
| Server VLAN | 70 - SERVER-INTERNAL | 70 - SERVER-INTERNAL |
| Subnet Mask | `255.255.255.0` | `255.255.255.0` |
| Default Gateway | `10.30.70.1` | `10.31.70.1` |
| Service | DHCPv4 + DNS | DHCPv4 + DNS |
| Pool method | Server-PT: Start IP `.21` | Server-PT: Start IP `.21` |
| IOS AP pool (production) | Batam-Core-2 `AP-UTAMA-VLAN95` | Tanjungpinang-Core-2 `AP-UTAMA-VLAN95` |
| IOS client pool (PT baseline) | Batam-Core-2 `WIFI-FLAT-VLAN99` | Tanjungpinang-Core-2 `WIFI-FLAT-VLAN99` |

### 6.2 Server-PT DHCP Pool Plan (Start-IP method)

Server-PT has no exclusion list. Set the pool Start IP to `.21` so gateway, SVI and infrastructure addresses are never handed out.

| VLAN | Network A | Network B | Start IP | Mask | Max users |
|---:|---|---|---|---|---|
| 10 | 10.30.10.0/24 | 10.31.10.0/24 | .21 | /24 | 234 |
| 20 | 10.30.20.0/24 | 10.31.20.0/24 | .21 | /24 | 234 |
| 30 | 10.30.30.0/24 | 10.31.30.0/24 | .21 | /24 | 234 |
| 40 | 10.30.40.0/24 | 10.31.40.0/24 | .21 | /24 | 234 |
| 50 | 10.30.50.0/24 | 10.31.50.0/24 | .21 | /24 | 234 |
| 60 | 10.30.60.0/24 | 10.31.60.0/24 | .21 | /24 | 234 |
| 80 | 10.30.80.0/24 | 10.31.80.0/23 | .21 | /24, /23 | 234, 490 |
| 90 | 10.30.90.0/23 | 10.31.90.0/23 | .21 | /23 | 490 |
| 11 | 10.30.128.0/22 | 10.31.128.0/22 | .21 | /22 | 1002 |
| 21 | 10.30.132.0/22 | 10.31.132.0/22 | .21 | /22 | 1002 |
| 31 | 10.30.136.0/22 | 10.31.136.0/22 | .21 | /22 | 1002 |
| 41 | 10.30.140.0/22 | 10.31.140.0/22 | .21 | /22 | 1002 |
| 61 | 10.30.144.0/22 | 10.31.144.0/23 | .21 | 255.255.252.0 (Batam), 255.255.254.0 (Tanjungpinang) | 1002, 490 |
| 71 | 10.30.71.0/24 | - | .21 | /24 | 234 |
| 120 | 10.30.120.0/24 | - | .21 | /24 | 234 |
| 150 | 10.30.148.0/23 | 10.31.148.0/22 | .21 | /23, /22 | 490, 1002 |
| 151 | - | 10.31.152.0/22 | .21 | /22 | 1002 |
| 115 | - | 10.31.115.0/24 | .21 | /24 | 234 |

VLAN 61 Kampus Tanjungpinang memakai pool `10.31.144.0` dengan mask `255.255.254.0`, gateway `10.31.144.1`, Start IP `.21`, maksimum 490 pengguna.

Leave the default `serverPool` unused. If PT matches pools by relay address (`giaddr`), the pool whose network matches the SVI is chosen; confirm in validation item V10.

VLAN 70 and VLAN 99 use static addressing for servers and infrastructure in the baseline. VLAN 110 uses static addresses and has no pool.

### 6.3 IOS DHCP Pools on Batam-Core-2 - `AP-UTAMA-VLAN95` and `WIFI-FLAT-VLAN99`

Production: `AP-UTAMA-VLAN95` serves APs in VLAN 95 and advertises the WLC with option 150 (Cisco 3702i). This pool is **not used in the PT baseline**, where APs are static:

```text
ip dhcp excluded-address 10.30.95.1 10.30.95.9
ip dhcp excluded-address 10.30.95.251 10.30.95.254
ip dhcp pool AP-UTAMA-VLAN95
 network 10.30.95.0 255.255.255.0
 default-router 10.30.95.1
 option 150 ip 10.30.99.20
 lease 0 8
```

On Tanjungpinang, replace `10.30.95` with `10.31.95` and the WLC address with `10.31.99.20`.

PT baseline: the obsolete `AP-CADANGAN-VLAN99` backup is replaced by the client pool `WIFI-FLAT-VLAN99`. APs are static VLAN 99 (`10.30.99.101-107` / `10.31.99.101-108`); clients lease `.150-.199`:

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.149
ip dhcp excluded-address 10.30.99.200 10.30.99.254
ip dhcp pool WIFI-FLAT-VLAN99
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 dns-server 10.30.70.10
 lease 0 8
```

On Tanjungpinang, use `10.31.99.0`, `10.31.99.1`, and `10.31.70.10`.

The production AP pool is local to VLAN 95 on Batam-Core-2. **No `ip helper-address` on the VLAN 95 SVI.** The PT client pool is local to VLAN 99.

Evidence: `show ip dhcp binding`, `show running-config | include excluded`, `show running-config | section dhcp pool`.

If production option 150 is not supported by the Packet Tracer image, the PT baseline already uses static AP addresses and a manual controller address (documented fallback).

### 6.4 DHCP Relay

Remote client VLANs relay to the centralized server via `ip helper-address` on the SVI (both cores):

```text
interface vlan 10
 ip helper-address 10.30.70.10
```

On Tanjungpinang, use `ip helper-address 10.31.70.10`.

Apply to VLAN 10, 20, 30, 40, 50, 60, 80, 90, 11, 21, 31, 41, 61, 71, 120, 150 and 151. **Do not** apply to VLAN 95 (local AP pool), VLAN 110 (static), VLAN 99 (backup pool), or VLAN 70 (server subnet).

### 6.5 DHCP Verification

```text
show ip dhcp binding
show ip dhcp pool
show ip interface brief
show running-config | include excluded
```

Client:

```text
ipconfig /all
ping <default-gateway>
ping 10.30.70.10
```

Acceptance: correct subnet, mask, gateway (HSRP VIP), DNS; reserved addresses not leased; relay works from every client VLAN; production `AP-UTAMA-VLAN95` leases only `.10-.250`; PT baseline `WIFI-FLAT-VLAN99` leases only `.150-.199` and never leases AP static `.101-.107/.108`.

## 7. Routed Links, External Network and Routing

### 7.1 Transit Block

`10.30.100.0/24` and `10.31.100.0/24` are subdivided into `/30` point-to-point subnets.

### 7.2 Routed Links

| Link | Network | Endpoint A | Endpoint B |
|---|---|---|---|
| Batam-Core-1 F0/24 ↔ Batam-Edge G0/0 | 10.30.100.0/30 | Batam-Core-1: 10.30.100.1 | Batam-Edge: 10.30.100.2 |
| Batam-Core-2 F0/24 ↔ Batam-Edge G0/1 | 10.30.100.4/30 | Batam-Core-2: 10.30.100.5 | Batam-Edge: 10.30.100.6 |
| Batam-Core-1 SVI VLAN 100 ↔ Batam-Core-2 SVI VLAN 100 (Po1) | 10.30.100.8/30 | Batam-Core-1: 10.30.100.9 | Batam-Core-2: 10.30.100.10 |
| Batam-Edge G0/2 ↔ Batam-ISP G0/0 | 203.0.113.0/30 | Batam-ISP: 203.0.113.1 | Batam-Edge: 203.0.113.2 |
| Batam-ISP G0/1 ↔ Internet-Simulasi | 198.51.100.0/24 | Batam-ISP: 198.51.100.1 | Internet-Simulasi: 198.51.100.10 |
| Tanjungpinang-Core-1 F0/24 ↔ Tanjungpinang-Edge G0/0 | 10.31.100.0/30 | Tanjungpinang-Core-1: 10.31.100.1 | Tanjungpinang-Edge: 10.31.100.2 |
| Tanjungpinang-Core-2 F0/24 ↔ Tanjungpinang-Edge G0/1 | 10.31.100.4/30 | Tanjungpinang-Core-2: 10.31.100.5 | Tanjungpinang-Edge: 10.31.100.6 |
| Tanjungpinang-Core-1 SVI VLAN 100 ↔ Tanjungpinang-Core-2 SVI VLAN 100 (Po1) | 10.31.100.8/30 | Tanjungpinang-Core-1: 10.31.100.9 | Tanjungpinang-Core-2: 10.31.100.10 |
| Tanjungpinang-Edge G0/2 ↔ Tanjungpinang-ISP G0/0 | 203.0.113.4/30 | Tanjungpinang-ISP: 203.0.113.5 | Tanjungpinang-Edge: 203.0.113.6 |
| Batam-ISP G0/2 ↔ Tanjungpinang-ISP G0/1 | 203.0.113.8/30 | Batam-ISP: 203.0.113.9 | Tanjungpinang-ISP: 203.0.113.10 |

- **VLAN 100** is carried only on Po1 and is not allowed on any access trunk. No hosts.
- `203.0.113.0/24` and `198.51.100.0/24` are RFC 5737 documentation ranges outside the campus supernets.
- **Internet-Simulasi** is the external test destination (HTTP + HTTPS on, `index.html` "Simulated Internet").

### 7.3 Routing Requirements

- **Core default routes, Batam:**
  - Batam-Core-1: primary via Batam-Edge G0/0 (`10.30.100.2`, AD 1); floating via Batam-Core-2 SVI VLAN 100 (`10.30.100.10`, AD 10).
  - Batam-Core-2: primary via Batam-Edge G0/1 (`10.30.100.6`, AD 1); floating via Batam-Core-1 SVI VLAN 100 (`10.30.100.9`, AD 10).
- **Core default routes, Tanjungpinang:**
  - Tanjungpinang-Core-1: primary via Tanjungpinang-Edge G0/0 (`10.31.100.2`, AD 1); floating via Tanjungpinang-Core-2 SVI VLAN 100 (`10.31.100.10`, AD 10).
  - Tanjungpinang-Core-2: primary via Tanjungpinang-Edge G0/1 (`10.31.100.6`, AD 1); floating via Tanjungpinang-Core-1 SVI VLAN 100 (`10.31.100.9`, AD 10).
- **Batam-Edge return routes per HSRP group** (primary AD 1, floating backup AD 5):
  - Batam-Core-1 group: VLAN 10/24, 11/22, 30/24, 31/22, 50/24, 70/24, 71/24, 90/23, 95/24, 110/24 via `10.30.100.1`; backup via `10.30.100.5`.
  - Batam-Core-2 group: VLAN 20/24, 21/22, 40/24, 41/22, 60/24, 61/22, 80/24, 99/24, 120/24, 150/23 via `10.30.100.5`; backup via `10.30.100.1`.
- **Tanjungpinang-Edge return routes per HSRP group** (primary AD 1, floating backup AD 5):
  - Tanjungpinang-Core-1 group: VLAN 10/24, 11/22, 30/24, 31/22, 50/24, 70/24, 90/23, 95/24, 115/24, 151/22 via `10.31.100.1`; backup via `10.31.100.5`.
  - Tanjungpinang-Core-2 group: VLAN 20/24, 21/22, 40/24, 41/22, 60/24, 61/23, 80/23, 99/24, 150/22 via `10.31.100.5`; backup via `10.31.100.1`.
- **PAT on Batam-Edge:** inside G0/0 and G0/1; outside G0/2; `ip nat inside source list 1 interface g0/2 overload` with ACL `permit 10.30.0.0 0.0.255.255`.
- **PAT on Tanjungpinang-Edge:** inside G0/0 and G0/1; outside G0/2; `ip nat inside source list 1 interface g0/2 overload` with ACL `permit 10.31.0.0 0.0.255.255`.
- **DMZ static NAT:** Batam-Edge forwards HTTPS from `203.0.113.2:443` to `10.30.71.10:443` with `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443`. PT 9.0.1 rejects the port-forwarding form; the explicit form is accepted. The DMZ cannot initiate connections to client VLANs.
- **Default route to ISP:** Batam-Edge via `203.0.113.1`; Tanjungpinang-Edge via `203.0.113.5`.
- ISP routers need no route to the campus supernets because PAT replies go to the edge public addresses. Fallback if PT NAT is unsupported: a static return route on the ISP router, with the limitation recorded.
- **Known behaviour:** if both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry. Documented; not an edge failure recovery.

## 8. Address Reservation Policy

Documented and protected from unintended DHCP allocation:

- HSRP virtual addresses.
- Core SVI addresses.
- Router transit addresses (including VLAN 100).
- Server static addresses (Batam-Server-DHCP-DNS `.10`, Batam-Server-Web-Portal `.12`, Batam-Server-Portal-Riset-DMZ `10.30.71.10`).
- Reserved server slots (DNS `.11`, Batam-Server-Operasional `.13`).
- Management addresses (switches `.10-.16`, WLC `.20`, Batam-PC-Pengelola-Jaringan `.30`, production AP pool `.10-.250`; PT baseline AP static `.101-.107` / `.101-.108` and client pool `.150-.199`).
- Production WLC dynamic interfaces for VLAN 11, 21, 31, 41, 61, 80, 90, 150 and 151. The PT baseline uses only the `management` interface.
- External addresses (ISP LAN, Internet-Simulasi).

Every static assignment is recorded in `vlan-ip-plan.md`.

## 9. IPv4 Verification Plan

| Test ID | Verification | Expected Result |
|---|---|---|
| tes alokasi subnet VLAN | VLAN subnet allocation | Correct subnet per VLAN on both campuses |
| tes gateway HSRP | HSRP gateway | Virtual IP uses `.1` |
| tes alamat SVI core | Core SVI addresses | First core `.2`, second core `.3` |
| tes alokasi DHCP | DHCP allocation | Correct subnet and options (gateway, DNS) |
| tes exclusion DHCP | DHCP exclusions | Infrastructure addresses not leased; AP pool leases only `.10–.250` |
| tes relay DHCP | DHCP relay | Remote VLAN client obtains an address |
| tes konektivitas antar-VLAN | Inter-VLAN connectivity | Authorized traffic succeeds; policy matrix enforced |
| tes static/default routing | Static/default routing | Core defaults (AD 1 + AD 10) and edge per-group return routes present |
| tes keterjangkauan eksternal | External reachability | Internet-Simulasi `198.51.100.10` reachable through PAT (ping + browser) |
| tes failover gateway | Gateway failover | Client retains gateway reachability |
| tes translasi PAT | PAT translations | `show ip nat translations` shows the campus private address translated to the edge public address |
| tes DNS berdasarkan nama | DNS by name | Portal and external names resolve from both campuses |
| tes transit VLAN 100 | VLAN 100 transit | Po1 carries VLAN 100; SVI `.9`/`.10` reachable; not on any access trunk |
| tes pool AP | AP pool | APs receive `.10–.250` from `AP-UTAMA-VLAN95` in VLAN 95; option 150 points to the WLC |
| tes interface dinamis WLC | WLC dynamic interfaces | All WLC client interfaces reachable; wireless clients lease `.21+` in their VLAN |
| tes switch baru | New switches | `Batam-Access-Perpustakaan`, `Batam-Access-Asrama`, `Tanjungpinang-Access-Asrama`, `Tanjungpinang-Access-Stasiun-Laut` have management addresses and correct trunks |
| tes VLAN khusus | Special VLANs | VLAN 71, 110, 120, 115 work as specified |
| tes kapasitas | Capacity | Student and dormitory Wi-Fi subnets at or below 70% utilization |

Useful device commands:

```text
show ip interface brief
show ip route
show standby brief
show ip dhcp binding
show ip dhcp pool
show ip nat translations
show running-config | include excluded
```

## 10. Assumptions and Constraints

1. Batam uses `10.30.0.0/16`; Tanjungpinang uses `10.31.0.0/16`.
2. Wired and service VLANs use `/24`; student Wi-Fi uses `/22`; dormitory and staff Wi-Fi use `/22` or `/23`; routed transit links use `/30`.
3. HSRP uses `.1` as the virtual gateway where implemented. VLAN 100 has no HSRP.
4. Core SVI convention is `.2` and `.3`. VLAN 100 uses `.9` and `.10`.
5. DHCPv4 + DNS servers are `10.30.70.10` and `10.31.70.10`; web servers are `10.30.70.12` and `10.31.70.12`.
6. Management devices use documented static addresses; Batam-PC-Pengelola-Jaringan is `10.30.99.30` or `10.31.99.30`.
7. Core-to-edge transit uses `/30` subnets; VLAN 100 is carried only on Po1.
8. External ranges are RFC 5737 documentation ranges; PAT is configured on each edge router.
9. VLAN 998 and VLAN 999 have no user SVI; VLAN 100 has no hosts.
10. Final interface assignments depend on the selected Packet Tracer devices.
11. All addresses must be checked against the final Packet Tracer topology before implementation.
12. IPv6 SLAAC on VLAN 10-60 uses the same VLAN IDs and does not change any IPv4 subnet or gateway. New VLANs are IPv4 only.
13. Wireless uses Cisco WLC 3504 and AP 3702i (limitasi platform WLC 3504 dan AP 3702i); AP discovery uses DHCP option 150 (limitasi AP discovery butuh DHCP option 150); the WLC trunk uses native VLAN 99 (limitasi WLC mengirim management untagged (native VLAN 99)).
14. VLAN 110 uses static addresses and no DHCP pool.
15. APs are in VLAN 95; Wi-Fi client VLANs are not on ordinary access trunks.
16. The sea station has one uplink (limitasi Stasiun Laut hanya satu uplink). Batam is near the WLC client limit (limitasi Batam dekat batas klien WLC).

## 11. Related Documents

- `project-requirements.md`
- `network-architecture.md`
- `logical-topology.md`
- `physical-topology.md`
- `ipv6-plan.md`
- `vlan-ip-plan.md`
- `00-Foundation/02-kapasitas.md`
- `00-Foundation/04-wireless.md`
- `playbook-batam.md`
- `cli-batam.md`
- `traceability-matrix.xlsx`
- `test-matrix.xlsx`

---

**Document Status:** Version 1.5 - Approved addressing baseline for two campuses, pending implementation validation.
