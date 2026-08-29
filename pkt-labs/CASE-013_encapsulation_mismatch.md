# CASE-013: Serial Link Encapsulation Mismatch (HDLC vs PPP)
## Save as: `CASE-013_encapsulation_mismatch.pkt`

---

## Topology Diagram

```
    +----------+  Se0/0/0      Se0/0/0  +----------+
    |  Router1 |========================|  Router2 |
    |  DCE     |   Serial Link          |  DTE     |
    | 10.0.0.1 |                        | 10.0.0.2 |
    +----------+                        +----------+
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 2x Router | 1941 | Router1, Router2 |

> **Note:** Use routers with HWIC-2T serial interface modules. In Packet Tracer, you may need to power off the router, add a HWIC-2T module, and power back on.

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| Router1 | Se0/0/0 (DCE) | Router2 | Se0/0/0 (DTE) | Serial DCE |

---

## Device Configuration

### Router1

```
enable
configure terminal
hostname Router1

interface Serial0/0/0
 ip address 10.0.0.1 255.255.255.252
 clock rate 64000
 encapsulation hdlc
 no shutdown

end
write memory
```

### Router2

```
enable
configure terminal
hostname Router2

! INTENTIONAL FAULT: Encapsulation is PPP, mismatches Router1's HDLC
interface Serial0/0/0
 ip address 10.0.0.2 255.255.255.252
 encapsulation ppp
 no shutdown

end
write memory
```

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | Two routers on serial link cannot ping each other; both show up/up |
| **Root Cause** | Encapsulation mismatch — Router1 uses HDLC, Router2 uses PPP |
| **OSI Layer** | Layer 2 |
| **Severity** | High |

## Verification Commands

```
show interfaces Serial0/0/0    ! On both routers — check encapsulation
ping 10.0.0.2                   ! From Router1 — should FAIL
```

## Fix (Do NOT apply — reference only)

```
! On Router2:
interface Serial0/0/0
 encapsulation hdlc

! OR on Router1:
interface Serial0/0/0
 encapsulation ppp
```
