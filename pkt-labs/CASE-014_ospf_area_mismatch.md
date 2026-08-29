# CASE-014: OSPF Area Mismatch
## Save as: `CASE-014_ospf_area_mismatch.pkt`

---

## Topology Diagram

```
    +------+     +----------+               +----------+     +------+
    |  PC1 |-----|  Switch1  |---|  Router1 |---|  Router2 |-----|  PC2 |
    +------+     +----------+   | Gi0/0    |   | Gi0/0    |   +------+
                                | Gi0/1    |   | Gi0/1    |
                                +----------+   +----------+
                           10.0.0.0/24 (shared LAN)
                     192.168.1.0/24            192.168.2.0/24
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

router ospf 1
 router-id 1.1.1.1
 network 10.0.0.0 0.0.0.255 area 0
 network 192.168.1.0 0.0.0.255 area 0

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
 ip address 192.168.2.1 255.255.255.0
 no shutdown

! INTENTIONAL FAULT: Shared link in Area 1 instead of Area 0
router ospf 1
 router-id 2.2.2.2
 network 10.0.0.0 0.0.0.255 area 1
 network 192.168.2.0 0.0.0.255 area 1

end
write memory
```

### PC1
- **IP Address:** 192.168.1.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.1.1

### PC2
- **IP Address:** 192.168.2.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.2.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | OSPF adjacency stuck in INIT state |
| **Root Cause** | Area mismatch — Router1 in Area 0, Router2 in Area 1 on shared 10.0.0.0/24 segment |
| **OSI Layer** | Layer 3 |
| **Severity** | High |

## Verification Commands

```
show ip ospf neighbor          ! On both — stuck in INIT
show ip ospf interface Gi0/0   ! Compare area numbers
show ip route                  ! Missing OSPF-learned routes
```

## Fix (Do NOT apply — reference only)

```
! On Router2:
router ospf 1
 no network 10.0.0.0 0.0.0.255 area 1
 network 10.0.0.0 0.0.0.255 area 0
```
