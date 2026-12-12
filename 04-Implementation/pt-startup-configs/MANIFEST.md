# 3TIMA startup-config package

Generated from the 22 full device configs in `_opencode-build/configs-push/A` and `_opencode-build/configs-push/B`.
SDM-only blocks are excluded; the four core SDM blocks remain separate in `configs-push/A-sdm` and `configs-push/B-sdm`.
Rows follow `_opencode-build/configs/IMPORT-ORDER.md`: Batam first, then Tanjungpinang; cores, access, edge, ISP.

## Important reload rule

**First test device: Batam-Access-FTIM.** Load `Batam-Access-FTIM.txt`, reload, and if Packet Tracer asks
`System configuration has been modified. Save? [yes/no]`, answer **NO**.
Use the same answer for every startup-config reload in this package: answering **NO** keeps the loaded startup file;
answering **YES** would overwrite it with the current running config.

## Core Step 0 (four cores only)

Before loading a core startup file, enter global configuration, paste its 2-line SDM block from `configs-push/A-sdm` or `configs-push/B-sdm`,
run `write memory`, and reload. The SDM template only takes effect after that reload.
Then load the core startup file and reload a second time. Do not merge the SDM block into the startup file.
Answer **NO** to any Save prompt on the SDM reload as well; the SDM setting is already saved by `write memory`.

## Per-device manifest

| # | Device | Startup file | Reload | Step 0 (cores only) | Exec-only command | Verify afterwards |
|---:|---|---|---|---|---|---|
| 1 | Batam-Core-1 | `Batam-Core-1.txt` | Yes | Enter `configure terminal`; paste the SDM block for Batam-Core-1 from `_opencode-build/configs-push/A-sdm`; then run `write memory` and reload. Then load `Batam-Core-1.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 2 | Batam-Core-2 | `Batam-Core-2.txt` | Yes | Enter `configure terminal`; paste the SDM block for Batam-Core-2 from `_opencode-build/configs-push/A-sdm`; then run `write memory` and reload. Then load `Batam-Core-2.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 3 | Batam-Access-FTIM | `Batam-Access-FTIM.txt` | Yes - **first test**; answer **NO** to Save? | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 4 | Batam-Access-FTDS | `Batam-Access-FTDS.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 5 | Batam-Access-FMPL | `Batam-Access-FMPL.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 6 | Batam-Access-FBPI | `Batam-Access-FBPI.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 7 | Batam-Access-Rektorat-IT | `Batam-Access-Rektorat-IT.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 8 | Batam-Access-Perpustakaan | `Batam-Access-Perpustakaan.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 9 | Batam-Access-Asrama | `Batam-Access-Asrama.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 10 | Batam-Edge | `Batam-Edge.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show ip interface brief`; `show ip route`; `show ip nat translations`; `show ip access-lists`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 11 | Batam-ISP | `Batam-ISP.txt` | Yes | - | (none) | `show running-config`; `show ip interface brief`; `show ip route`; `show cdp neighbors`; `show startup-config` |
| 12 | Tanjungpinang-Core-1 | `Tanjungpinang-Core-1.txt` | Yes | Enter `configure terminal`; paste the SDM block for Tanjungpinang-Core-1 from `_opencode-build/configs-push/B-sdm`; then run `write memory` and reload. Then load `Tanjungpinang-Core-1.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 13 | Tanjungpinang-Core-2 | `Tanjungpinang-Core-2.txt` | Yes | Enter `configure terminal`; paste the SDM block for Tanjungpinang-Core-2 from `_opencode-build/configs-push/B-sdm`; then run `write memory` and reload. Then load `Tanjungpinang-Core-2.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 14 | Tanjungpinang-Access-FKP | `Tanjungpinang-Access-FKP.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 15 | Tanjungpinang-Access-FPP | `Tanjungpinang-Access-FPP.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 16 | Tanjungpinang-Access-FAPP | `Tanjungpinang-Access-FAPP.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 17 | Tanjungpinang-Access-FKBM | `Tanjungpinang-Access-FKBM.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 18 | Tanjungpinang-Access-Rektorat-IT | `Tanjungpinang-Access-Rektorat-IT.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 19 | Tanjungpinang-Access-Asrama | `Tanjungpinang-Access-Asrama.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 20 | Tanjungpinang-Access-Stasiun-Laut | `Tanjungpinang-Access-Stasiun-Laut.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 21 | Tanjungpinang-Edge | `Tanjungpinang-Edge.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show ip interface brief`; `show ip route`; `show ip nat translations`; `show ip access-lists`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 22 | Tanjungpinang-ISP | `Tanjungpinang-ISP.txt` | Yes | - | (none) | `show running-config`; `show ip interface brief`; `show ip route`; `show cdp neighbors`; `show startup-config` |

## Notes

- **STP root split fix 2026-12-12:** after all 22 devices are up, run `paste-package/FINAL-STP-PVST.txt` on all four cores, wait 30-50 s, then `paste-package/FINAL-STP-RAPID.txt` on all four cores. This is required by PT 9.0.1 when both cores claim root for VLAN 20/40/60 and HSRP flaps. VLAN 999 is now in the Core-1 root-primary / Core-2 root-secondary lists.
- **Wireless baseline 2026-12-12:** access-switch AP ports are access VLAN 99; Core-2 runs `WIFI-FLAT-VLAN99` (`.150-.199`) and no AP DHCP pool. APs are static VLAN 99 (`10.30.99.101-.107` / `10.31.99.101-.108`). Production AP VLAN 95/`AP-UTAMA-VLAN95` is documented separately.
- `exec-commands.txt` lists the same crypto-key command per device; it is intentionally not inside any startup file.
- All startup files use only `!` comment lines. No other comment style was present in the source.
- Every startup file ends with a single `end`; the intermediate core block boundary `end` was removed when joining the IPv4 and IPv6 blocks.
- No `sdm prefer` line was inside any full device config, so none was added to the startup files.
