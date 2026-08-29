# CASE-019: EIGRP AS Number Mismatch
## Save as: `CASE-019_eigrp_as_mismatch.pkt`

---

## Topology Diagram

```
    +------+     +----------+               +----------+     +------+
    |  PC1 |-----|  Switch1  |---|  Router1 |---|  Router2 |-----|  PC2 |
    +------+     +----------+   | Gi0/0    |   | Gi0/0    |   +------+
                                | Gi0/1    |   | Gi0/1    |
                                +----------+   +----------+
                            10.0.0.0/24 (link)
                    192.168.1.0/24             172.16.1.0/24
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 2x Router | 2911 | Router1, Router2 |
| 2x Switch | 2960-24TT | Switch1, Switch2 |
| 2x PC | PC-PT | PC1, PC2 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC1 | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| Switch1 | Gi0/1 | Router1 | Gi0/1 | Copper Straight-Through |
| Router1 | Gi0/0 | Router2 | Gi0/0 | Copper Crossover |
| Router2 | Gi0/1 | Switch2 | Gi0/1 | Copper Straight-Through |
| PC2 | FastEthernet0 | Switch2 | Fa0/1 | Copper Straight-Through |

---

## Device Configuration

### Router1

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 ip address 10.0.0.1 255.255.255.0
 no shutdown

interface GigabitEthernet0/1
 ip address 192.168.1.1 255.255.255.0
 no shutdown

router eigrp 100
 network 10.0.0.0 0.0.0.255
 network 192.168.1.0 0.0.0.255
 no auto-summary

end
write memory
```

### Router2

```
enable
configure terminal
hostname Router2

interface GigabitEthernet0/0
 ip address 10.0.0.2 255.255.255.0
 no shutdown

interface GigabitEthernet0/1
 ip address 172.16.1.1 255.255.255.0
 no shutdown

! INTENTIONAL FAULT: AS 200 instead of AS 100
router eigrp 200
 network 10.0.0.0 0.0.0.255
 network 172.16.1.0 0.0.0.255
 no auto-summary

end
write memory
```

### PC1
- **IP Address:** 192.168.1.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.1.1

### PC2
- **IP Address:** 172.16.1.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 172.16.1.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | EIGRP neighbors not forming; no EIGRP-learned routes |
| **Root Cause** | AS number mismatch — Router1 uses AS 100, Router2 uses AS 200 |
| **OSI Layer** | Layer 3 |
| **Severity** | High |

## Verification Commands

```
show ip eigrp neighbors         ! On both — should be empty
show ip protocols               ! Check AS number
show ip route                   ! No EIGRP (D) routes
ping 172.16.1.10                ! From PC1 — should FAIL
```

## Fix (Do NOT apply — reference only)

```
! On Router2:
no router eigrp 200
router eigrp 100
 network 10.0.0.0 0.0.0.255
 network 172.16.1.0 0.0.0.255
 no auto-summary
```
