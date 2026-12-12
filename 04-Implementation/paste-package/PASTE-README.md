# 3TIMA manual paste package — 22 IOS devices

This package contains full-set CLI text files for the **22 IOS devices only**: 11 in
Batam and 11 in Tanjungpinang. The source of truth is:

- Batam: `04-Implementation/cli-batam.md`
- Tanjungpinang: `04-Implementation/cli-tanjungpinang.md`

Each full-set file is an exact copy of that device's block from `enable` through
`write memory`, in document order. Comments (`!`) are kept because they are
harmless when pasted. Do not edit the files by hand; regenerate them from the CLI
documents when the CLI changes.

> **Regenerated 2026-12-12 (baseline PT 9.0.1):** package ini memuat permit HSRP
> di `ACL-AP-MASUK` dan `ACL-LAB-INDUSTRI-MASUK`, nama VLAN/ACL kanonik, port AP
> **access VLAN 99**, dan DHCP client `WIFI-FLAT-VLAN99` di Core-2. AP memakai
> static VLAN 99; tidak ada pool AP dan tidak memakai option 150. WLC dikonfigurasi
> manual lewat GUI dengan management `VLAN Identifier 0`/untagged dan semua WLAN
> ke interface `management`. Lihat `07-Documentation/wlc-flat-ssid-plan.md`.

GUI-only devices (servers, Batam-WLC / Tanjungpinang-WLC, APs, PCs, laptops) are **not** in this package.
They remain in `playbook-batam.md` and `playbook-tanjungpinang.md`.

## 1. Before pasting: clean the device first

Every IOS device must start clean. On a device that still has an old
configuration or old VLAN database, do this first:

```text
enable
delete flash:vlan.dat
erase startup-config
reload
```

- Confirm `delete flash:vlan.dat` if PT asks. If the file is not found, that is fine.
- Confirm `erase startup-config` if PT asks.
- At `reload`, answer **no** to any `Save? [yes/no]` prompt.
- At the initial configuration dialog, answer **no**.
- Wait until the device has reloaded, then log in and paste the package file.

Do not paste a new configuration on top of an old one.

> **Power-cycle warning:** `reload`/power cycle loads `startup-config`, not unsaved `running-config`. Run `write memory` on every IOS device, save the PT project, and verify `show startup-config` before power cycling. An unsaved WLC can reset to `192.168.1.1/28`; see `07-Documentation/session-decisions-20261212.md`.

## 2. Paste order

Paste **all of Batam first**, then **all of Tanjungpinang**. Inside each campus the
order is: **cores → access switches → edge router → ISP router**.

### Cores (4 devices)

For each core, in this order:

1. Paste the core's `.0-sdm.txt` file. It ends with `reload`.
2. At `reload`, answer **no** to any `Save? [yes/no]` prompt and **no** to the
   initial configuration dialog.
3. Wait for the reload to finish, log in, and run `show sdm prefer`. Confirm the
   dual IPv4/IPv6 template is active. PT may display it as
   `desktop IPv4 and IPv6 default`.
4. Paste the core's full-set file (`NN-CORE-....txt`).

The SDM step is mandatory before the core's IPv6 configuration. Never paste the
core full-set file before the SDM file and reload.

> Core full-set files are the document's main block followed by its
> `Konfigurasi IPv6 - IPv6` block. They therefore contain an intermediate
> `end` / `write memory` / `enable` / `configure terminal` at the join. That is
> expected and comes from the source document. If you are pasting chunked parts,
> that intermediate sequence may appear inside a part; let it run.

### Access, edge, ISP

After both cores in a campus are done:

1. Access switches in the numbered order (`Batam-Access-FTIM`, `Batam-Access-FTDS`, ...).
2. `Batam-Edge`.
3. `Batam-ISP`.

Then repeat the whole sequence for Tanjungpinang.

## 3. Per-device checklist

Package numbers are sequential in paste order: `01`–`11` are Batam,
`12`–`22` are Tanjungpinang. They are package sequence numbers, not the row numbers
in the `IMPORT-ORDER.md` table. The `IMPORT-ORDER` column below gives the
corresponding full-config row from `_opencode-build/configs/IMPORT-ORDER.md`.

### Batam

| Done | # | Device | Full-set file | Lines | Parts | IMPORT-ORDER |
|---|---|---|---|---|---|---|
| [ ] | 01 | Batam-Core-1 | `A/01-Batam-Core-1.txt` + `A/01-Batam-Core-1.0-sdm.txt` | 567 | 4 | 1–2 |
| [ ] | 02 | Batam-Core-2 | `A/02-Batam-Core-2.txt` + `A/02-Batam-Core-2.0-sdm.txt` | 578 | 5 | 3–4 |
| [ ] | 03 | Batam-Access-FTIM | `A/03-Batam-Access-FTIM.txt` | 335 | 3 | 5 |
| [ ] | 04 | Batam-Access-FTDS | `A/04-Batam-Access-FTDS.txt` | 335 | 3 | 6 |
| [ ] | 05 | Batam-Access-FMPL | `A/05-Batam-Access-FMPL.txt` | 336 | 3 | 7 |
| [ ] | 06 | Batam-Access-FBPI | `A/06-Batam-Access-FBPI.txt` | 336 | 3 | 8 |
| [ ] | 07 | Batam-Access-Rektorat-IT | `A/07-Batam-Access-Rektorat-IT.txt` | 245 | 2 | 9 |
| [ ] | 08 | Batam-Access-Perpustakaan | `A/08-Batam-Access-Perpustakaan.txt` | 356 | 3 | 10 |
| [ ] | 09 | Batam-Access-Asrama | `A/09-Batam-Access-Asrama.txt` | 156 | 2 | 11 |
| [ ] | 10 | Batam-Edge | `A/10-Batam-Edge.txt` | 120 | — | 12 |
| [ ] | 11 | Batam-ISP | `A/11-Batam-ISP.txt` | 37 | — | 13 |

### Tanjungpinang

| Done | # | Device | Full-set file | Lines | Parts | IMPORT-ORDER |
|---|---|---|---|---|---|---|
| [ ] | 12 | Tanjungpinang-Core-1 | `B/12-Tanjungpinang-Core-1.txt` + `B/12-Tanjungpinang-Core-1.0-sdm.txt` | 548 | 4 | 14–15 |
| [ ] | 13 | Tanjungpinang-Core-2 | `B/13-Tanjungpinang-Core-2.txt` + `B/13-Tanjungpinang-Core-2.0-sdm.txt` | 554 | 4 | 16–17 |
| [ ] | 14 | Tanjungpinang-Access-FKP | `B/14-Tanjungpinang-Access-FKP.txt` | 336 | 3 | 18 |
| [ ] | 15 | Tanjungpinang-Access-FPP | `B/15-Tanjungpinang-Access-FPP.txt` | 336 | 3 | 19 |
| [ ] | 16 | Tanjungpinang-Access-FAPP | `B/16-Tanjungpinang-Access-FAPP.txt` | 336 | 3 | 20 |
| [ ] | 17 | Tanjungpinang-Access-FKBM | `B/17-Tanjungpinang-Access-FKBM.txt` | 336 | 3 | 21 |
| [ ] | 18 | Tanjungpinang-Access-Rektorat-IT | `B/18-Tanjungpinang-Access-Rektorat-IT.txt` | 299 | 3 | 22 |
| [ ] | 19 | Tanjungpinang-Access-Asrama | `B/19-Tanjungpinang-Access-Asrama.txt` | 282 | 2 | 23 |
| [ ] | 20 | Tanjungpinang-Access-Stasiun-Laut | `B/20-Tanjungpinang-Access-Stasiun-Laut.txt` | 128 | — | 24 |
| [ ] | 21 | Tanjungpinang-Edge | `B/21-Tanjungpinang-Edge.txt` | 116 | — | 25 |
| [ ] | 22 | Tanjungpinang-ISP | `B/22-Tanjungpinang-ISP.txt` | 32 | — | 26 |

## 4. How to paste a full-set file

1. Click the device, open the **CLI** tab, and press Enter.
2. Paste the whole file. If PT truncates the paste or the CLI becomes slow,
   paste the chunked parts instead.
3. Wait until the prompt returns and `write memory` has finished. You should see
   a save confirmation such as `Building configuration... [OK]`.
4. Keep all `!` comment lines; they are part of the source and are harmless.

## 5. How to paste chunked parts

Files longer than 150 lines also have copies in the campus `parts/` folder.
Paste them in numeric order:

- `part1` begins with `enable` and `configure terminal`.
- Every later part begins with `configure terminal`.
- Every part except the last ends with `end`.
- The last part ends with `end` and `write memory`.

Paste `part1`, wait for the prompt, then `part2`, and so on. Do not skip a part
and do not paste two parts at the same time. The parts contain the same lines as
the full-set file; only the mode lines (`enable`, `configure terminal`, `end`,
`write memory`) differ at the chunk boundaries.

## 6. Reload rules

Whenever a reload is needed:

- Answer **no** to any `Save? [yes/no]` prompt.
- Answer **no** to the initial configuration dialog.
- Wait for the reload to finish before logging in again.

This applies to the clean-device `reload` and to the core SDM `reload`.

## 7. Known expected messages and errors

These are expected and are **not** reasons to stop:

- **2960 access switches only:** Packet Tracer 9.0.1 rejects the `errdisable recovery` commands, so these lines have been removed from this package. If a port becomes err-disabled, recover it manually with `shutdown` then `no shutdown` (limitasi errdisable recovery ditolak).
- **`banner motd`** is accepted when pasted. PT may store or display the
  delimiter as `^C`; the banner text is still correct.
- **`crypto key generate rsa general-keys modulus 1024`** is accepted when
  pasted. The modulus is already in the command, so no extra prompt is needed.
- **`sdm prefer ...`** may not appear in `show running-config` until the core
  reloads. That is normal; the reload applies the template.
- PT may hide `no shutdown`, hide port-security maximum/violation defaults, and
  expand `interface range` into single interfaces in show output. These are
  display differences, not paste failures.
- Secrets may appear as `[REDACTED]` or `****` in show output. That is normal
  masking.

If you see an unexpected error, stop and record it. Do not improvise a fix on the device.

- **AP addressing:** baseline PT memakai AP static VLAN 99 dan controller static.
  Tidak ada `option 150` dan tidak ada pool AP. Kalau AP tetap `0.0.0.0`, isi
  `Config -> GigabitEthernet0` dan `Config -> WLC` di GUI AP; jangan membuat pool
  VLAN 95 duplikat di Server-PT.

## 8. STP root split fix

The Tanjungpinang core full-set files `B/12-Tanjungpinang-Core-1.txt` and `B/13-Tanjungpinang-Core-2.txt` now include the fix in the same paste:

- start in `spanning-tree mode pvst`;
- configure all VLANs, SVIs, Po1, and access ports;
- reassert the root priorities and switch to `spanning-tree mode rapid-pvst` at the end.

This forces PT 9.0.1 to recalculate RSTP after Po1 and the access links exist, and prevents both cores from claiming to be root for VLAN 20/40/60.

Symptoms if it still happens:

- `show spanning-tree vlan 20`, `vlan 40`, or `vlan 60` says `This bridge is the root` on **both** cores.
- `%SPANTREE-2-ROOTGUARDBLOCK` appears in the log.
- `show standby brief` shows both cores Active/Speak for the same VLAN.

Fallback for a project built before this update:

1. Paste `FINAL-STP-PVST.txt` on all four cores.
2. Wait **30-50 seconds**.
3. Paste `FINAL-STP-RAPID.txt` on the same four cores.
4. Wait **30-50 seconds**.

Verify:

```text
show spanning-tree vlan 20
show spanning-tree vlan 40
show spanning-tree vlan 60
show standby brief
show etherchannel summary
```

Expected:

- VLAN 10/30/50: root `Tanjungpinang-Core-1` (Batam: `Batam-Core-1`).
- VLAN 20/40/60: root `Tanjungpinang-Core-2` (Batam: `Batam-Core-2`).
- `Po1(SU)` with `Gig0/1(P) Gig0/2(P)`.
- One Active and one Standby per HSRP group; no duplicate Active.

> VLAN 999 is included in the Core-1 root-primary list and Core-2 root-secondary list. This stops root guard from blocking native VLAN 999 on access-facing core ports.

## 9. Final step: restore the console timeout (all 22 devices)

Do this **only after all devices have been pasted and verified**. It is the last
step of the build.

Paste `FINAL-console-timeout.txt` on each of the 22 IOS devices:

```text
enable
configure terminal
line con 0
 exec-timeout 5 0
exit
end
write memory
```

This restores the console idle timeout to 5 minutes and saves it. It is not part
of any device full-set file, and it must not be pasted earlier.

## 10. Not in this package

The following are GUI-only and remain in `playbook-batam.md` /
`playbook-tanjungpinang.md`:

- servers (Internet-Simulasi, DHCP/DNS, WEB, DMZ, and Tanjungpinang equivalents)
- Batam-WLC / Tanjungpinang-WLC
- APs (3702i)
- PCs and laptops

This package is only for the 22 IOS CLI devices. `FINAL-STP-PVST.txt` and `FINAL-STP-RAPID.txt` are exec scripts for the four cores, not full-set configs.

## 11. Wireless baseline singkat

- Port AP di semua access switch: `switchport mode access` + `switchport access vlan 99`.
- AP 3702i: static `10.30.99.101-.107` (Batam) / `10.31.99.101-.108` (Tj), gateway `.99.1`, controller `.99.20`.
- Client wireless: DHCP `WIFI-FLAT-VLAN99` di Core-2, range `.150-.199`.
- WLC: management `VLAN Identifier 0`/untagged; semua WLAN interface `management`; satu SSID unik per AP.
- Produksi tetap AP VLAN 95 dan VLAN Wi-Fi per gedung; baseline PT tidak memakai dynamic VLAN.
