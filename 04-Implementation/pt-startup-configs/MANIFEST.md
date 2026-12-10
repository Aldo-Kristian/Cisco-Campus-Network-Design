# 3TIMA startup-config package

Generated from the 22 full device configs in `_opencode-build/configs-push/A` and `_opencode-build/configs-push/B`.
SDM-only blocks are excluded; the four core SDM blocks remain separate in `configs-push/A-sdm` and `configs-push/B-sdm`.
Rows follow `_opencode-build/configs/IMPORT-ORDER.md`: Campus A first, then Campus B; cores, access, edge, ISP.

## Important reload rule

**First test device: ACC-F1.** Load `ACC-F1.txt`, reload, and if Packet Tracer asks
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
| 1 | CORE-SW1 | `CORE-SW1.txt` | Yes | Enter `configure terminal`; paste `_opencode-build/configs-push/A-sdm/CORE-SW1.txt`; then run `write memory` and reload. Then load `CORE-SW1.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 2 | CORE-SW2 | `CORE-SW2.txt` | Yes | Enter `configure terminal`; paste `_opencode-build/configs-push/A-sdm/CORE-SW2.txt`; then run `write memory` and reload. Then load `CORE-SW2.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 3 | ACC-F1 | `ACC-F1.txt` | Yes - **first test**; answer **NO** to Save? | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 4 | ACC-F2 | `ACC-F2.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 5 | ACC-F3 | `ACC-F3.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 6 | ACC-F4 | `ACC-F4.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 7 | ACC-SHARED | `ACC-SHARED.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 8 | ACC-LIB | `ACC-LIB.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 9 | ACC-ASRAMA | `ACC-ASRAMA.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 10 | EDGE-R1 | `EDGE-R1.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show ip interface brief`; `show ip route`; `show ip nat translations`; `show ip access-lists`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 11 | ISP-R1 | `ISP-R1.txt` | Yes | - | (none) | `show running-config`; `show ip interface brief`; `show ip route`; `show cdp neighbors`; `show startup-config` |
| 12 | CORE-SW1-B | `CORE-SW1-B.txt` | Yes | Enter `configure terminal`; paste `_opencode-build/configs-push/B-sdm/CORE-SW1-B.txt`; then run `write memory` and reload. Then load `CORE-SW1-B.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 13 | CORE-SW2-B | `CORE-SW2-B.txt` | Yes | Enter `configure terminal`; paste `_opencode-build/configs-push/B-sdm/CORE-SW2-B.txt`; then run `write memory` and reload. Then load `CORE-SW2-B.txt` and reload again. | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show sdm prefer`; `show vlan brief`; `show etherchannel summary`; `show etherchannel port-channel`; `show standby brief`; `show ip route`; `show ip access-lists`; `show interfaces trunk`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 14 | ACC-F1-B | `ACC-F1-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 15 | ACC-F2-B | `ACC-F2-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 16 | ACC-F3-B | `ACC-F3-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 17 | ACC-F4-B | `ACC-F4-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 18 | ACC-SHARED-B | `ACC-SHARED-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show port-security`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 19 | ACC-ASRAMA-B | `ACC-ASRAMA-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 20 | ACC-LAUT-B | `ACC-LAUT-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show vlan brief`; `show interfaces status`; `show interfaces trunk`; `show ip dhcp snooping`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 21 | EDGE-R1-B | `EDGE-R1-B.txt` | Yes | - | `crypto key generate rsa general-keys modulus 1024` | `show running-config`; `show ip interface brief`; `show ip route`; `show ip nat translations`; `show ip access-lists`; `show cdp neighbors`; `show crypto key mypubkey rsa`; `show startup-config` |
| 22 | ISP-R1-B | `ISP-R1-B.txt` | Yes | - | (none) | `show running-config`; `show ip interface brief`; `show ip route`; `show cdp neighbors`; `show startup-config` |

## Notes

- `exec-commands.txt` lists the same crypto-key command per device; it is intentionally not inside any startup file.
- All startup files use only `!` comment lines. No other comment style was present in the source.
- Every startup file ends with a single `end`; the intermediate core block boundary `end` was removed when joining the IPv4 and IPv6 blocks.
- No `sdm prefer` line was inside any full device config, so none was added to the startup files.
