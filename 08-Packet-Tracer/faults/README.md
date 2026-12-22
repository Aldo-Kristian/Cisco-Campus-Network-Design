# Five Reconstructed Troubleshooting Scenarios

These are five fault-injected Packet Tracer files for the SRWE final project.
They were reconstructed from the healthy build `../Aldo_Intelligence_Complete.pkt`
because the instructor-provided `FLT-0X-fault.pkt` files were not available.

The files are intentionally left in the faulty state. Apply the documented fix
during the demo; do not overwrite the originals.

| File | Fault | Status |
|---|---|---|
| `FLT-01-fault.pkt` | Access trunk allowed VLAN list changed to `20` | Injected, symptom verified |
| `FLT-02-fault.pkt` | Both default routes removed from `Batam-Core-1` | Injected, symptom verified |
| `FLT-03-fault.pkt` | DHCP helper removed from `Vlan10` on both Batam cores | Injected, symptom verified |
| `FLT-04-fault.pkt` | Global IPv6 address removed from `Batam-Core-1 Vlan10` | Injected, symptom verified |
| `FLT-05-fault.pkt` | Wrong static secure MAC `dead.beef.0001` on `Batam-Access-FTIM F0/11` | Injected, symptom verified |

**Test client note:** In FLT-01, FLT-02, FLT-04, and FLT-05, `Batam-PC-FTIM`
uses a static `10.30.10.21/24` with gateway `10.30.10.1` and DNS `10.30.70.10`
to emulate a retained DHCP lease. Packet Tracer does not preserve DHCP leases
across save/reopen, and this keeps the L2/L3/IPv6/security symptoms focused on
the intended fault. FLT-03 remains on DHCP because the missing relay is the
fault being demonstrated.

**PT behavior note:** Each file has `spanning-tree portfast` on
`Batam-Access-FTIM FastEthernet0/11`. Without it, PT can leave the access port
in STP learning for about 30 seconds, which makes every scenario look like a
connectivity failure. The first ping after opening a file can also die on ARP;
retry once. If the port is still learning, call `pt_fast_forward()` or wait for
the STP timers.

Baseline and backup:

- `../Aldo_Intelligence_Complete.pkt` — healthy build, used as the source.
- `../Aldo_Intelligence_Complete-before-wlc-rename.pkt` — backup before the
  Tanjungpinang WLC device label was corrected.

## Suggested demo order

1. FLT-05 — Security / port-security + FHRP observation
2. FLT-02 — Layer 3 / missing default route
3. FLT-04 — IPv6 / missing global address and RA
4. FLT-01 — Layer 2 / trunk allowed-VLAN mismatch
5. FLT-03 — DHCP / missing helper address

This order moves from the most visual fault (err-disabled port) to the most
fundamental, while keeping the two routing faults close together.

## FLT-01 — Layer 2 trunk allowed-VLAN mismatch

**File:** `FLT-01-fault.pkt`

**Injection (Batam-Access-FTIM):**

```text
configure terminal
interface GigabitEthernet0/1
 switchport trunk allowed vlan 20
 exit
interface GigabitEthernet0/2
 switchport trunk allowed vlan 20
 exit
end
write memory
```

**Symptom:** `Batam-PC-FTIM` cannot reach the VLAN 10 gateway or the web
server. DHCP also fails because the client VLAN is no longer carried.

**Observed evidence:**

```text
Batam-Access-FTIM#show interfaces trunk

Port        Mode         Encapsulation  Status        Native vlan
Gig0/1      on           802.1q         trunking      999
Gig0/2      on           802.1q         trunking      999

Port        Vlans allowed on trunk
Gig0/1      20
Gig0/2      20
```

The access switch does not define VLAN 20, so `Vlans allowed and active`
reports `none`. The important value is the allowed list: `20` instead of
`10,95,99,110`.

**Root cause:** Both access trunks carry only VLAN 20, so VLAN 10 frames from
`Batam-PC-FTIM` never reach the core. The core-side trunks are correct; this is
an access-side allowed-list mismatch.

**Fix:**

```text
configure terminal
interface GigabitEthernet0/1
 switchport trunk allowed vlan 10,95,99,110
 exit
interface GigabitEthernet0/2
 switchport trunk allowed vlan 10,95,99,110
 exit
end
```

**Verification:** `show interfaces trunk` shows `10,95,99,110` on both trunks;
`ipconfig /renew` on the PC succeeds; ping to `10.30.10.1` and `10.30.70.12`
succeeds.

## FLT-02 — Layer 3 missing default route

**File:** `FLT-02-fault.pkt`

**Injection (Batam-Core-1):**

```text
configure terminal
no ip route 0.0.0.0 0.0.0.0 10.30.100.2
no ip route 0.0.0.0 0.0.0.0 10.30.100.10 10
end
write memory
```

**Symptom:** Internal services remain reachable, but Internet destinations
fail. `Batam-Edge` is still correct; the core has no last resort.

**Observed evidence:**

```text
Batam-Core-1#show ip route
Gateway of last resort is not set

C       10.30.10.0/24 is directly connected, Vlan10
C       10.30.70.0/24 is directly connected, Vlan70
C       10.30.100.0/30 is directly connected, FastEthernet0/24
```

**Root cause:** Both the primary default route and the floating default route
were removed from `Batam-Core-1`. Packets to `198.51.100.10` reach the core but
have no next hop toward `Batam-Edge`.

**Fix:**

```text
configure terminal
ip route 0.0.0.0 0.0.0.0 10.30.100.2
ip route 0.0.0.0 0.0.0.0 10.30.100.10 10
end
```

**Verification:** `show ip route` shows `S* 0.0.0.0/0 [1/0] via 10.30.100.2`;
ping to `198.51.100.10` succeeds and `show ip nat translations` on
`Batam-Edge` shows the PAT translation to `203.0.113.2`.

## FLT-03 — DHCP helper missing on both cores

**File:** `FLT-03-fault.pkt`

**Injection (Batam-Core-1 and Batam-Core-2):**

```text
configure terminal
interface Vlan10
 no ip helper-address 10.30.70.10
 exit
end
write memory
```

**Symptom:** `Batam-PC-FTIM` does not receive a DHCP lease. The DHCP scope on
`Batam-Server-DHCP-DNS` is still correct; the broadcast never reaches the
server because the relay is missing on both HSRP peers.

**Observed evidence:**

```text
Batam-Core-1#show ip interface Vlan10
Vlan10 is up, line protocol is up
  Internet address is 10.30.10.2/24
  Helper address is not set

Batam-Core-2#show ip interface Vlan10
Vlan10 is up, line protocol is up
  Internet address is 10.30.10.3/24
  Helper address is not set
```

**Root cause:** Both cores lost `ip helper-address 10.30.70.10` on `Vlan10`.
DHCP DISCOVER frames stay local to VLAN 10 and never reach the DHCP server.

**Fix:**

```text
configure terminal
interface Vlan10
 ip helper-address 10.30.70.10
 exit
end
```

Apply on both cores.

**Verification:** `show ip interface Vlan10` shows the helper on both cores;
`ipconfig /renew` on the PC obtains an address and ping to the gateway succeeds.

## FLT-04 — IPv6 global address missing from Vlan10

**File:** `FLT-04-fault.pkt`

**Injection (Batam-Core-1):**

```text
configure terminal
interface Vlan10
 no ipv6 address 2001:DB8:3000:10::1/64
 exit
end
write memory
```

**Symptom:** IPv4 still works, but `Batam-PC-FTIM` has only an IPv6 link-local
address and no IPv6 default gateway. No Router Advertisement is sent for VLAN 10.

**Observed evidence:**

```text
Batam-Core-1#show ipv6 interface brief
Vlan10                     [up/up]
    unassigned
Vlan20                     [up/up]
    FE80::203:E4FF:FE5C:4503
    2001:DB8:3000:20::1
```

`show ipv6 interface Vlan10` returns empty on PT 9.0.1 after the global
address is removed. The brief output is the reliable evidence.

**Root cause:** `Vlan10` lost `2001:DB8:3000:10::1/64`. Without a global
address, the SVI does not advertise the prefix, so the PC cannot form a SLAAC
address or an IPv6 default route.

**Fix:**

```text
configure terminal
interface Vlan10
 ipv6 address 2001:DB8:3000:10::1/64
 exit
end
```

**Verification:** `show ipv6 interface brief` shows the global address on
`Vlan10`; `show ipv6 interface Vlan10` shows `ND router advertisements are
sent`; the PC shows a `2001:DB8:3000:10::/64` address and can ping
`2001:DB8:3000:10::1`.

## FLT-05 — Port-security wrong static MAC

**File:** `FLT-05-fault.pkt`

**Injection (Batam-Access-FTIM):**

```text
clear port-security sticky
configure terminal
interface FastEthernet0/11
 no switchport port-security
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address dead.beef.0001
 switchport port-security violation shutdown
 shutdown
 no shutdown
 exit
end
write memory
```

**Symptom:** `Batam-PC-FTIM` still has a valid VLAN 10 address, but ping to the
gateway and web server fails. `F0/11` is `err-disabled`; the AP port `F0/1`
remains connected on VLAN 99.

**Observed evidence:**

```text
Batam-Access-FTIM#show port-security interface FastEthernet0/11
Port Security              : Enabled
Port Status                : Secure-shutdown
Violation Mode             : Shutdown
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Configured MAC Addresses   : 1
Security Violation Count   : 1

Batam-Access-FTIM#show port-security address
Vlan    Mac Address       Type                          Ports
  10    DEAD.BEEF.0001    SecureConfigured              Fa0/11
```

```text
Batam-Access-FTIM#show interfaces status
Fa0/11    Endpoint - VLAN 10    err-disabled  10
Fa0/1     AP - access VLAN 9    connected     99
```

**Root cause:** Port-security only permits `dead.beef.0001`, while the PC's
MAC is `0040.0BDB.0334`. The first frame from the PC raises the violation count
and shuts the port.

**Fix:**

```text
configure terminal
interface FastEthernet0/11
 no switchport port-security mac-address dead.beef.0001
 shutdown
 no shutdown
 exit
end
clear port-security sticky
```

If `clear port-security sticky interface FastEthernet0/11` is rejected in
PT 9.0.1, use the global `clear port-security sticky` command. Reapply
`switchport port-security mac-address sticky` if the normal design requires
sticky learning.

**Verification:** `show port-security interface FastEthernet0/11` shows
`Secure-up`; `show interfaces status` shows `connected` on VLAN 10; ping from
the PC succeeds. `show standby brief` on `Batam-Core-1` confirms HSRP is still
normal (Active/Standby), so the fault is access-layer security, not FHRP.

## Screenshots

Three 1600x900 PNG evidence cards per fault are in `screenshots/`:

| Fault | Symptom | Diagnosis | Fix / After |
|---|---|---|---|
| FLT-01 | `FLT-01-01-symptom.png` | `FLT-01-02-diagnosis.png` | `FLT-01-03-fix-after.png` |
| FLT-02 | `FLT-02-01-symptom.png` | `FLT-02-02-diagnosis.png` | `FLT-02-03-fix-after.png` |
| FLT-03 | `FLT-03-01-symptom.png` | `FLT-03-02-diagnosis.png` | `FLT-03-03-fix-after.png` |
| FLT-04 | `FLT-04-01-symptom.png` | `FLT-04-02-diagnosis.png` | `FLT-04-03-fix-after.png` |
| FLT-05 | `FLT-05-01-symptom.png` | `FLT-05-02-diagnosis.png` | `FLT-05-03-fix-after.png` |

Each card shows the device prompt, the command, and the actual output. They
were rendered from live PT command output because the MCP GUI capture path is
Windows-only on this Linux host. They are presentation-grade PNGs, not literal
operating-system window captures.

## Evidence capture note

The MCP GUI capture path (`pt_ui_capture`, `pt_cli(show=True)`) is Windows-only.
On this Linux host, the commands themselves work, but device-window PNG capture
is unavailable. The command outputs above and the PNG cards in `screenshots/`
are the actual observed evidence. If literal PT-window screenshots are required,
open each `.pkt` on Windows and capture the commands listed in
`06-Troubleshooting/evidence/INDEX.md`; the expected filenames are already
defined there.

## Rubric mapping

| Scenario | Rubric area | What it demonstrates |
|---|---|---|
| FLT-01 | Switching, VLAN, inter-VLAN | Trunk allowed-list diagnosis and repair |
| FLT-02 | Routing | Default/floating route reasoning and edge NAT verification |
| FLT-03 | DHCPv4 | Relay/helper dependency and redundancy across HSRP peers |
| FLT-04 | IPv6 SLAAC | Router Advertisement and global-address dependency |
| FLT-05 | LAN security, FHRP | Port-security violation recovery and HSRP observation |

## Lab credentials

IOS devices use the local lab account documented in the playbooks; WLC
management is reachable from the campus management PC. Do not place passwords
in screenshots or in the submitted report.
