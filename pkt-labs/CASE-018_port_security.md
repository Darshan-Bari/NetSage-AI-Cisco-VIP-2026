# CASE-018: Port Security Violation (Sticky MAC, Err-Disabled)
## Save as: `CASE-018_port_security.pkt`

---

## Topology Diagram

```
    +------+                +----------+
    |  PC1 |---Fa0 ----X   |          |
    +------+   (moved)  \  |  Switch1 |
                         +--| Fa0/1   |
    +------+                | Fa0/2   |
    | NewPC|---Fa0----------+         |
    +------+                +----------+
```

> **Scenario:** PC1 was originally on Fa0/1 with sticky MAC learned. PC1 is moved to Fa0/2, and a new PC (NewPC) is plugged into Fa0/1 — triggering a violation.

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 1x Switch | 2960-24TT | Switch1 |
| 2x PC | PC-PT | PC1, NewPC |

### Cable Connections

**Step 1:** Initially connect PC1 to Fa0/1 and let MAC learn. Then:
**Step 2:** Disconnect PC1 from Fa0/1, connect it to Fa0/2.
**Step 3:** Connect NewPC to Fa0/1 — this triggers the violation.

| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| NewPC | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| PC1 | FastEthernet0 | Switch1 | Fa0/2 | Copper Straight-Through |

---

## Device Configuration

### Switch1

```
enable
configure terminal
hostname Switch1

vlan 10
 name Sales
exit

interface Fa0/1
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 1
 switchport port-security violation shutdown
 switchport port-security mac-address sticky
 no shutdown

interface Fa0/2
 switchport mode access
 switchport access vlan 10
 no shutdown

end
write memory
```

### Building the Fault Scenario

> **Important:** Follow these steps in order to create the err-disabled state:

1. **First** — connect PC1 to Fa0/1 (let the sticky MAC learn)
2. Wait for the MAC to be learned (check with `show port-security interface Fa0/1`)
3. **Then** — disconnect PC1's cable from Fa0/1
4. Move PC1 cable to Fa0/2
5. Connect NewPC to Fa0/1 — **violation triggers**, Fa0/1 goes err-disabled
6. **Save** the .pkt file at this point

### PC1
- **IP Address:** 192.168.10.5
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.10.1

### NewPC
- **IP Address:** 192.168.10.6
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.10.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | Fa0/1 is err-disabled due to port security violation |
| **Root Cause** | New PC's MAC doesn't match sticky MAC; violation mode is shutdown |
| **OSI Layer** | Layer 2 |
| **Severity** | Medium |

## Verification Commands

```
show port-security interface Fa0/1
show interfaces Fa0/1
show port-security address
```

## Fix (Do NOT apply — reference only)

```
! Clear the sticky MAC and recover the port:
interface Fa0/1
 no switchport port-security mac-address sticky
 shutdown
 no shutdown

! Or use errdisable recovery:
errdisable recovery cause psecure-violation
errdisable recovery interval 300
```
