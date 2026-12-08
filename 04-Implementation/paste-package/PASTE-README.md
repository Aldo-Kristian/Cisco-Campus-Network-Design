# 3TIMA manual paste package — 22 IOS devices

This package contains full-set CLI text files for the **22 IOS devices only**: 11 in
Campus A and 11 in Campus B. The source of truth is:

- Campus A: `04-Implementation/campus-cli-per-device.md`
- Campus B: `04-Implementation/campus-cli-per-device-KampusB.md`

Each full-set file is an exact copy of that device's block from `enable` through
`write memory`, in document order. Comments (`!`) are kept because they are
harmless when pasted. Do not edit the files.

GUI-only devices (servers, WLC, APs, PCs, laptops) are **not** in this package.
They remain in `MANUAL-STEPS-A.md` and `MANUAL-STEPS-B.md`.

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

## 2. Paste order

Paste **all of Campus A first**, then **all of Campus B**. Inside each campus the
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
> `Blok 2 - IPv6` block. They therefore contain an intermediate
> `end` / `write memory` / `enable` / `configure terminal` at the join. That is
> expected and comes from the source document. If you are pasting chunked parts,
> that intermediate sequence may appear inside a part; let it run.

### Access, edge, ISP

After both cores in a campus are done:

1. Access switches in the numbered order (`ACC-F1`, `ACC-F2`, ...).
2. `EDGE-R1`.
3. `ISP-R1`.

Then repeat the whole sequence for Campus B.

## 3. Per-device checklist

Package numbers are sequential in paste order: `01`–`11` are Campus A,
`12`–`22` are Campus B. They are package sequence numbers, not the row numbers
in the `IMPORT-ORDER.md` table. The `IMPORT-ORDER` column below gives the
corresponding full-config row from `_opencode-build/configs/IMPORT-ORDER.md`.

### Campus A

| Done | # | Device | Full-set file | Lines | Parts | IMPORT-ORDER |
|---|---|---|---|---|---|---|
| [ ] | 01 | CORE-SW1 | `A/01-CORE-SW1.txt` + `A/01-CORE-SW1.0-sdm.txt` | 564 | 4 | 1–2 |
| [ ] | 02 | CORE-SW2 | `A/02-CORE-SW2.txt` + `A/02-CORE-SW2.0-sdm.txt` | 582 | 5 | 3–4 |
| [ ] | 03 | ACC-F1 | `A/03-ACC-F1.txt` | 338 | 3 | 5 |
| [ ] | 04 | ACC-F2 | `A/04-ACC-F2.txt` | 338 | 3 | 6 |
| [ ] | 05 | ACC-F3 | `A/05-ACC-F3.txt` | 339 | 3 | 7 |
| [ ] | 06 | ACC-F4 | `A/06-ACC-F4.txt` | 339 | 3 | 8 |
| [ ] | 07 | ACC-SHARED | `A/07-ACC-SHARED.txt` | 247 | 2 | 9 |
| [ ] | 08 | ACC-LIB | `A/08-ACC-LIB.txt` | 359 | 3 | 10 |
| [ ] | 09 | ACC-ASRAMA | `A/09-ACC-ASRAMA.txt` | 159 | 2 | 11 |
| [ ] | 10 | EDGE-R1 | `A/10-EDGE-R1.txt` | 120 | — | 12 |
| [ ] | 11 | ISP-R1 | `A/11-ISP-R1.txt` | 37 | — | 13 |

### Campus B

| Done | # | Device | Full-set file | Lines | Parts | IMPORT-ORDER |
|---|---|---|---|---|---|---|
| [ ] | 12 | CORE-SW1-B | `B/12-CORE-SW1-B.txt` + `B/12-CORE-SW1-B.0-sdm.txt` | 541 | 4 | 14–15 |
| [ ] | 13 | CORE-SW2-B | `B/13-CORE-SW2-B.txt` + `B/13-CORE-SW2-B.0-sdm.txt` | 554 | 4 | 16–17 |
| [ ] | 14 | ACC-F1-B | `B/14-ACC-F1-B.txt` | 339 | 3 | 18 |
| [ ] | 15 | ACC-F2-B | `B/15-ACC-F2-B.txt` | 339 | 3 | 19 |
| [ ] | 16 | ACC-F3-B | `B/16-ACC-F3-B.txt` | 339 | 3 | 20 |
| [ ] | 17 | ACC-F4-B | `B/17-ACC-F4-B.txt` | 339 | 3 | 21 |
| [ ] | 18 | ACC-SHARED-B | `B/18-ACC-SHARED-B.txt` | 301 | 3 | 22 |
| [ ] | 19 | ACC-ASRAMA-B | `B/19-ACC-ASRAMA-B.txt` | 285 | 2 | 23 |
| [ ] | 20 | ACC-LAUT-B | `B/20-ACC-LAUT-B.txt` | 131 | — | 24 |
| [ ] | 21 | EDGE-R1-B | `B/21-EDGE-R1-B.txt` | 116 | — | 25 |
| [ ] | 22 | ISP-R1-B | `B/22-ISP-R1-B.txt` | 32 | — | 26 |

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

- **2960 access switches only:** PT rejects the three `errdisable recovery`
  lines. You will see an error for each of these:
  - `errdisable recovery cause bpduguard`
  - `errdisable recovery cause psecure-violation`
  - `errdisable recovery interval 300`

  The three errors are expected. Continue pasting. The package keeps these lines
  because the source document contains them. The cores (3560) and the
  edge/ISP routers (2911) do not have these three lines.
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

If you see an error other than the three `errdisable recovery` lines above, stop
and record it. Do not improvise a fix on the device.

## 8. Final step: restore the console timeout (all 22 devices)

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

## 9. Not in this package

The following are GUI-only and remain in `MANUAL-STEPS-A.md` /
`MANUAL-STEPS-B.md`:

- servers (INET-SRV, DHCP/DNS, WEB, DMZ, and Campus B equivalents)
- WLC-3504
- APs (3702i)
- PCs and laptops

This package is only for the 22 IOS CLI devices.
