# Task for opencode: build the 3TIMA Packet Tracer file from scratch

Build one Packet Tracer file containing Batam (Batam), Tanjungpinang (Tanjungpinang), and the ISP. Do the work through the `packet-tracer` MCP (enhanced server). Device configurations come from the existing final documentation, not from invention.

Work stage by stage without waiting for approval, **except** at the "STOP" points and under the stop rules below.

Packet Tracer: 9.0.1. All working files for this task live in the `_opencode-build/` folder.

Note on language: the tool status strings and config flags below (e.g. `ditolak`, `tidak pasti`, `gagal_precondition`) are literal values returned by the tools and are kept exactly as they appear. An English gloss is given in parentheses where useful.

## Tool facts (test results, do not assume otherwise)

| Tool | Returns output / `first`? | Role in this task |
|---|---|---|
| `pt_push_startup_config` / `_all` | Yes: `first` per line, running-config verification | **Main path** for putting IOS config on devices |
| `pt_run_show` | Yes: `first`, status, full output text | **The only source of evidence** (`show ...`) |
| `pt_send_commands`, `pt_get_running_config`, `pt_ping`, `pt_traceroute` | **No.** Only a "sent" confirmation | Never use as evidence. Only for commands that cannot go through push (see Stage 4) |
| `pt_add_device`, `pt_remove_device`, `pt_connect`, `pt_list_devices`, `pt_list_connections`, `pt_query_topology` | Yes | Building and inspecting the topology |

Other things already proven:

- `first=0` only means the command was **accepted**. `first != 0` means failure (wrong command or wrong mode; the two cannot be told apart). The text `% Invalid input` cannot be captured.
- Push runs at about **0.5 seconds per line** (401 lines take about 208 seconds). That is why pushes are done **per device**, never as one call for a whole campus.
- `pt_run_show` only accepts the prefix `show `. Pipes (`|`) are rejected. Output up to 38 KB has been proven complete. Status `output_tidak_lengkap` (incomplete output) means the output must not be used as evidence.
- The push planner does not send lines it does not recognize inside a sub-mode (reported as `tidak pasti`, "uncertain") or sub-mode lines that appear outside a sub-mode.
- A dry run only checks structure, not the validity of values. Wrong values are only rejected by the device (`first != 0`).
- `erase startup-config` and `write erase` have no effect. `terminal length 0` is rejected by PT.
- `ping` and `traceroute` through the `enterCommand` path return no usable output (ping is empty, traceroute is partial), even though `first=0` and the tool status is `ok`. Status `ok` does not guarantee content.
- Since v1.1.0, `pt_ping` ends its result with a `VERDICT:` line. A verdict of `unknown` from a router is an honest result (the output was not captured) and is still not evidence. `pt_ping`, `pt_traceroute`, `pt_show_interfaces`, `pt_send_commands`, `pt_get_running_config`, `pt_save_config`, and `pt_configure_ip` now reject non-IOS devices (PC, Laptop, Server) without sending anything. Do not use them for endpoints; set PC IPs through `pt_configure_pc`.

## Prerequisites (do these before Stage 0)

1. **Confirm the enhanced server.** The `packet-tracer` tool list must include `pt_push_startup_config`, `pt_push_startup_config_all`, `pt_run_show`, `pt_query_topology`, and `pt_bridge_status`. If any is missing, STOP and report (the server was not reloaded or the old server is still running). Do not restart anything.
2. **Check the bridge.** `pt_bridge_status` must be `connected` with normal polling. If `connected:false` or polling is slow, STOP and ask me to check the MCP Bridge webview in PT.
3. **Do not** change `opencode.json`, start or stop the MCP server, call `webview.show()`, or restart Packet Tracer.
4. **Confirm the build container.** The build container is `C:\3TIMA-SRWE-FINAL\08-Packet-Tracer\3TIMA-REWORK.pkt`, which is open in PT and still empty. There is no tool to read the active file, so ASK ME to confirm the PT window title and wait for my answer. Do not use raw JavaScript or any other probe.
5. `pt_list_devices` and `pt_query_topology` must be empty. If any devices exist (e.g. R1, SW1, PC1, PC2 = leftovers from `test.pkt`), STOP and ask me. Do not use `pt_clear_topology`.
6. **Confirm the code version.** In the `packet-tracer-mcp-enhanced` repo:
   `git branch --show-current` must be `fix/topology-links-guard`,
   `git status` must be clean, and `git rev-parse HEAD` must be
   521ff29b3f21fc248349e12a610eef0f4b75a3eb (v1.1.0 plus the ISSUE-002
   topology-links guard and the ISSUE-003 push-planner fix; v1.1.0 alone
   was 4f04e42972edd33db2a0272f98211ffba4d37d24, crashes on any 3702i, and
   mis-plans `ip routing`, DHCP snooping interface lines, and the IPv6 ACL).
   If anything differs, STOP and report. Also report
   `uptime_seconds` from `pt_bridge_status`: I restarted the server right
   before this task started, so uptime must be small. If it is large,
   STOP (old code may still be running).
7. **Confirm the server is not loading the ping branch.** Call `pt_run_show` with a device that does not exist (e.g. `NO-SUCH-DEVICE`) and the command `ping 10.0.0.1`. The status must be `ditolak` (rejected: the allowlist refuses before touching the bridge or any device). If the status is `device_tidak_ada` (device not found) or anything else, the server is still loading the ping branch: STOP and report. Do not check out a branch and do not restart anything.

## Source of truth

Priority order when documents disagree:

1. `04-Implementation/cli-batam.md` and `cli-tanjungpinang.md`: the configuration of each device.
2. `04-Implementation/packet-tracer-build-map.md` and `02-Architecture/physical-topology.md`: device list, models, ports, cables, and cable types.
3. `04-Implementation/playbook-batam.md` and the Tanjungpinang version: build order, GUI steps, and fallbacks.
4. `03-Addressing/vlan-ip-plan.md`: endpoint and server IP addresses.

Ignore the `_arsip/` (archive) folder. It holds old documents that must not be used as a reference.

If two documents conflict and the order above does not resolve it, record it in `_opencode-build/BUILD-ISSUES.md` and then follow the stop rules.

## Decisions already made

- **One `.pkt` file** for both campuses, because there is an Batam-ISP G0/2 to Tanjungpinang-ISP G0/1 link.
- **1 AP per building**, plugged into the first AP port on that building's switch according to the port table. Exception: Tanjungpinang-Access-Asrama gets 2 APs (boys and girls), because VLAN 150 and 151 each need their own AP to be proven. Other AP ports are configured as access VLAN 99 in the PT baseline (produksi VLAN 95); they just have no AP attached.
- **Core ports F0/6 and F0/7** for the new switches are approved (OPEN-QUESTIONS no. 3).

## Hard rules

1. Do not open, edit, or overwrite any other `.pkt` file, including `test.pkt` and old `.pkt` files. All work happens only in `3TIMA-REWORK.pkt`.
2. Do not invent commands. Config files are exact copies of each device's block in the CLI documents. No extra commands, except fallbacks already written in the documents' limitations sections. One mechanical exception for push-ready files, see Stage 1.
3. Do not edit the documentation. One exception: the AP-count line in the "Nyata vs PT" ("Real vs PT") table may be changed to "1 AP per building (2 in dorm B)".
4. Do not change Planned or Validated status in the documents, and never write "passed". Verification output is stored as evidence in the `evidence/` folder. The team decides the status.
5. Device names in PT must match the documents exactly (e.g. `Batam-Core-1`, `Tanjungpinang-Core-1`, `Tanjungpinang-Access-Stasiun-Laut`).
6. One device per MCP call. After every 5 devices, run `pt_list_devices` or `pt_list_connections` and compare against the plan.
7. Record progress in `_opencode-build/BUILD-LOG.md` after every step. If the session is interrupted, resume from this log and do not start over.
8. **Saving.** Never call any `.pkt` save command. At every STOP point, ask me to press Ctrl+S to save `3TIMA-REWORK.pkt`, then save a copy under the checkpoint name given in that stage to `C:\3TIMA-SRWE-FINAL\08-Packet-Tracer\checkpoints\`. Wait for my confirmation.
9. **Evidence.** Only `pt_run_show` output with status `ok` may be stored as evidence. Use `mask_secrets=True` (the default). Never store `mask_secrets=False` output in any file. The `evidence/` folder must not go into git. **Status `ok` alone is not enough:** output that is empty or far shorter than reasonable is not evidence. Evidence must contain the content that command is expected to produce (e.g. the hostname, interface names, the lines being looked for). Otherwise mark it "no evidence" in `evidence/INDEX.md`.

## Technical rules (apply in all stages)

- **A. Error detection.** A failed command = `first != 0`, push status `pushed_with_errors`, or a line that does not appear in verification. A `tidak pasti` (uncertain) line from the planner means it was **not sent**, so it must be handled before continuing. Never conclude success from `first=0` alone.
- **B. No `| include`.** Use the full `pt_run_show show running-config` and filter it yourself. Verification warnings for `vlan N`, `interface range`, `no shutdown`, and the spacing difference in `interface vlan 1` can appear because PT displays them differently; confirm with `pt_run_show show vlan brief` or the appropriate show command, and do not simply ignore them.
- **C. Prohibited.** `terminal length 0`, `erase startup-config`, `write erase`, `getIpcTerminalLine()`, `pt_clear_topology`, `pt_fix_topology(confirm=True)`, and `webview.show()` from the agent.
- **D. Device preconditions.** The push tools and `pt_run_show` handle `[yes/no]` prompts, `logout` mode, and `user` mode themselves (up to 5 attempts). If a tool reports `gagal_precondition` (precondition failed), STOP, report, and ask me to check the device. Do not retry without limit.
- **E. Topology changes** only through `pt_add_device`, `pt_connect`, and similar tools, one at a time (rule 6).
- **F. Timing and lock.** Push and `pt_run_show` share the same lock. Status `sibuk` (busy) means wait and retry once, never in parallel. Record the duration of each push in `BUILD-LOG.md`.
- **G. File size of `3TIMA-REWORK.pkt`** is recorded for information only.
- **H. Console timeout.** During the build the CLI docs set `line con 0` to `exec-timeout 0 0` (no idle logout), so the console should stay logged in. If a tool still returns `gagal_precondition` because the console shows `Username:`, STOP and ask me to log in; do not retry in a loop. The final value `exec-timeout 5 0` is restored only at the very end of Stage 7 (see below).

## When to stop and ask

Stop, write the problem in `_opencode-build/BUILD-ISSUES.md`, show it in chat, and wait for my answer if:

- A device model or port name in the documents does not exist in PT 9.0.1.
- A config line fails (`first != 0`) or has status `tidak pasti`, and the documents have no fallback for that command.
- A dry run produces flagged lines (`dugaan`, `tidak pasti`, or a sub-mode line outside a sub-mode).
- Push verification shows an important line missing that cannot be explained by the PT quirks in rule B.
- An MCP call fails twice in a row, or a port 54321 or "getPort of null" error appears and does not go away after one retry.
- Bridge `connected:false` or polling slows down mid-work.
  Ask me to check the Bridge webview AND whether there is a modal error
  dialog in PT (such a dialog stops polling until I press OK).
  State the last tool you called.
- The work requires installing a module on a PC, Laptop, or Server (e.g.
  a Wi-Fi card on a Laptop-PT). I do this manually. According to the
  extension audit, the module-install path calls `skipBoot()` without a
  type check and can raise a dialog that kills the bridge.
- A tool reports `gagal_precondition`, or a device is left in an odd mode.
- The `pt_list_connections` result does not match the cable table and you cannot fix it by re-plugging a single cable.
- The AP join test or the static NAT DMZ test fails. Do not apply a fallback immediately, because fallbacks change the design.

If a command fails but the documents have its fallback (e.g. LACP to `mode on`, DHCP snooping not supported), apply that fallback, record it in `BUILD-ISSUES.md` with the limitation ID from the documents, and continue.

## Stages

**Stage 0: Check MCP and models.**
Make sure all prerequisites are met. In an empty area, add one device for each model the documents use: 3560-24PS, 2960-24TT, 2911, Batam-WLC 3504, AP 3702i, Server-PT, PC-PT, and Laptop-PT. For each model, check with `pt_get_device_info` that the port names the documents use exist (e.g. F0/24 and Gi0/1-2 on the 3560-24PS, G0/0-G0/2 on the 2911). Then remove the test devices one by one with `pt_remove_device` and confirm that `pt_list_devices` is empty again. Write the results to `_opencode-build/MODEL-CHECK.md`. If any model or port does not match, STOP.

**Stage 1: Per-device config files.**
Take each device's block from the CLI documents and save it as a text file:

- `configs/A/<DEVICE-NAME>.txt` and `configs/B/<DEVICE-NAME>.txt`, containing everything from `enable` through `write memory` (exact copy).
- For cores, the SDM block is saved separately as `configs/A/Batam-Core-1.00-sdm.txt` (and so on), because it must be run and reloaded first.
- `configs/IMPORT-ORDER.md` holds the import order following the playbook phases: core (SDM, reload, then full config), access, edge, ISP. Batam first, then Tanjungpinang.
- **Push-ready files** in `configs-push/A/` and `configs-push/B/`: mechanical copies of `configs/` with **only** the lines `enable`, `configure terminal`, `write memory`, and `reload` removed (the tool handles modes itself, and `write_memory=True` replaces `write memory`). No commands may be added or changed. This is the only exception to rule 2; record it in `BUILD-LOG.md`. File names must exactly match the device names in PT. The SDM blocks also get push-ready versions.
- Run the bulk dry run (`pt_push_startup_config_all(dry_run=True, config_dir=...)`) for `configs-push/A` and `configs-push/B` once the devices are placed (Stage 3). Before that, just compare line counts.

Compare each file's line count with its original block (a push-ready file must be shorter by exactly the number of removed lines). If anything differs, fix it before continuing.

**Stage 2: Place devices.**
Take the device list from the inventory in the build map, for both campuses. Layout: Batam on the left, ISP and Internet-Simulasi top center, Tanjungpinang on the right. In each campus, the core is in the middle, access switches in a row below it, and endpoints below their switches. Endpoints follow the build map. If the build map names no endpoint for a wired VLAN, add one sample PC for that VLAN. Also add one Laptop-PT per SSID per campus as a sample Wi-Fi client. Their wireless configuration will be done manually later.

**Stage 3: Cabling.**
Connect cables according to the port table in the build map and physical topology, using the cable types from the build map's "Cable Types" section. Tanjungpinang-Access-Stasiun-Laut has only one uplink (to Tanjungpinang-Core-1 F0/7), and that is intentional. When finished, compare `pt_list_connections` against the cable table with a small script and save the result in `_opencode-build/CABLE-CHECK.md`.

`pt_query_topology` may report a different cable type than `pt_connect`
reported, even though both ports are up/up. Match the device and port;
compare the cable type against what you sent to `pt_connect`. A cable-type
difference in `pt_query_topology` is recorded as information in
CABLE-CHECK.md, not as a mismatch.

**STOP:** ask me to press Ctrl+S, then save a copy as `checkpoints\01-pemasangan-kabel.pkt`.

**Stage 4: Import Batam config.**
The main path is `pt_push_startup_config`, **per device**, using files from `configs-push/A/`.

1. **Dry run first** for the whole folder (`pt_push_startup_config_all(dry_run=True)`). Report ALL flagged lines. If there are any flags, STOP.
2. **Test one access switch first** (not the core): `dry_run=False`, `write_memory=False`. Verify with the full `pt_run_show show running-config` and confirm quirks with the appropriate show command (rule B). Report a per-line table (number, content, mode, `first`). If it succeeds and I agree, continue to the other devices.
3. **Push order** follows `IMPORT-ORDER.md`, one device per call, with `write_memory=True` once the step 2 test is approved. `write memory` is automatically skipped if any line failed.
4. **Core with SDM:** push the SDM block with `write_memory=True`, then **STOP and ask me to reload the core manually in PT** (tell me: if the reload asks "System configuration has been modified. Save? [yes/no]", answer **no**, because answering yes saves a partial config into startup-config) (the reload confirmation prompt cannot be answered through MCP, and `pt_send_commands` returns no output). After I confirm, continue with the core's full config. If the device is left at `logout` or `[yes/no]` after the reload, the tool handles it through its precondition handling (rule D).
5. After each device: `pt_run_show show running-config` (full), confirm the `hostname` is correct, and store it as evidence (rule 9). Record the push duration.
6. **`pt_send_commands`** only for commands that cannot go through push (interactive commands such as `banner motd` and `crypto key generate`, which the planner skips and reports). Because it returns no output, the result must be verified with `pt_run_show`. If such a command is important and unverified, write it in `BUILD-ISSUES.md` and ask me to do it manually.

Batam-WLC, AP, servers, and PCs remain manual (see MANUAL-STEPS).

**STOP:** ask me to press Ctrl+S, then save a copy as `checkpoints\E-external.pkt`.

**Stage 5: Batam manual steps and risk tests.**
Write `_opencode-build/manual-steps-batam.md` containing the exact values from the documents for the steps that must go through the GUI:

- Server-PT services (DHCP pool, DNS, HTTPS);
- Batam-WLC 3504 (dynamic interface, SSID, AP group);
- endpoint IP settings that cannot be set through `pt_configure_pc`;
- Wi-Fi clients (including any module install, such as a Wi-Fi card on a Laptop-PT; this is always done by me).

**STOP:** wait until I have finished those manual steps. After that, run the two highest-risk tests:

1. AP join (VLAN 95 to the Batam-WLC in VLAN 99, via option 150). Evidence: `pt_run_show` on the relevant switch/Batam-WLC (e.g. `show cdp neighbors`, `show ip dhcp binding`); the AP join status on the Batam-WLC is confirmed manually by me.
2. Static NAT DMZ from Internet-Simulasi. Evidence: `pt_run_show show ip nat translations` on the edge. Then ask me to run the access test from Internet-Simulasi and report the result (the tool cannot run ping from a server).

Store the output in `evidence/`. If either test fails, STOP and show the fallback written in the documents. Do not apply it before I agree.

**STOP:** ask me to press Ctrl+S, then save a copy as `checkpoints\A-manual-tested.pkt`.

**Stage 6: Tanjungpinang.**
Repeat Stages 4 and 5 for Tanjungpinang (using `configs-push/B`), including the inter-campus link. Write `manual-steps-tanjungpinang.md`.

**STOP:** ask me to press Ctrl+S, then save a copy as `checkpoints\12-perluasan-tanjungpinang.pkt`.

**Stage 7: Verification.**
Run the verification commands from the verification section of both campuses' CLI documents and the tests in the test matrix, only through `pt_run_show` (prefix `show `): `show standby brief`, `show ip dhcp binding`, `show ip nat translations`, `show access-lists`, `show vlan brief`, `show etherchannel summary`, `show ip route`, and similar. Store each output as `evidence/<TEST-ID>.txt` (rule 9).

Tests that need `ping` or `traceroute`:

- `ping` and `traceroute` are **not supported** by `pt_run_show`. Real tests showed ping returning empty output and traceroute only partial output, even with tool status `ok`. Do not try them and do not use them as evidence.
- Every test that needs ping or traceroute is marked **"needs manual"** in `evidence/INDEX.md`. Ask me to run them on the PT devices and save screenshots to `evidence/`. Never write ping results from guesses or from the configuration.
- As **indirect** evidence (not a substitute for ping), you may store `show ip route`, `show ip arp`, `show cdp neighbors`, and `show ip interface brief`. Label them clearly as showing only routes or adjacency, not reachability.
- Tests from PCs, laptops, and servers are always manual (those devices have no IOS CLI).

Do not write "passed" in the documents.

**Restore the console timeout (last step, only after all verification is stored and I confirm no more troubleshooting is needed).**
CLI doc section 15 gives the block to restore `exec-timeout 5 0` on `line con 0`. Create `configs-push/final-console/<DEVICE>.txt` for every IOS device (22 devices: the 11 per campus that have a `line con 0` block), containing only `line con 0`, ` exec-timeout 5 0`, and `exit` (a mechanical copy of section 15; `write memory` is replaced by `write_memory=True`). Record this in `BUILD-LOG.md`; it is part of the documented exception to rule 2. Push each device (`dry_run=False`, `write_memory=True`), then verify right away with `pt_run_show show running-config` (status `ok`; `line con 0` shows `exec-timeout 5 0`). Do this last, because after it the console logs out again after 5 idle minutes.

**STOP:** ask me to press Ctrl+S, then save a copy as `checkpoints\final-verified.pkt`.

## Per-stage report

Initial and final `pt_bridge_status`, devices and cables compared with the plan, failed lines (`first != 0`) and the fallback used, push durations, and files created. The size and timestamp of `3TIMA-REWORK.pkt` are for information only.

## Final report (show in chat)

- Devices and cables installed, compared with the plan.
- Failed lines and the fallback used.
- Contents of `BUILD-ISSUES.md`.
- List of tests with their evidence files in `evidence/`, with results as they are (succeeded, failed, or not testable through the tools).
- Manual steps still remaining.
