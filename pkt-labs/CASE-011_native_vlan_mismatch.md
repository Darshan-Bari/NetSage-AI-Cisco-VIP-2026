# CASE-011: Native VLAN Mismatch on Trunk
## Save as: `CASE-011_native_vlan_mismatch.pkt`

---

## Topology Diagram

```
    +------+     +----------+     +----------+     +------+
    |  PC1 |-----|  Switch1  |=====|  Switch2  |-----|  PC2 |
    +------+     | Fa0/1    |Gi0/1 Gi0/1|    | Fa0/1|     |
                 +----------+ trunk  trunk+----------+     +------+
               VLAN 10              VLAN 10
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 2x Switch | 2960-24TT | Switch1, Switch2 |
| 2x PC | PC-PT | PC1, PC2 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC1 | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| Switch1 | Gi0/1 | Switch2 | Gi0/1 | Copper Crossover |
| PC2 | FastEthernet0 | Switch2 | Fa0/1 | Copper Straight-Through |

---

## Device Configuration

### Switch1

```
enable
configure terminal
hostname Switch1

vlan 10
 name Sales
vlan 20
 name HR
exit

interface Fa0/1
 switchport mode access
 switchport access vlan 10
 no shutdown

interface Gi0/1
 switchport mode trunk
 switchport trunk allowed vlan 1,10,20
 switchport trunk native vlan 1
 no shutdown

end
write memory
```

### Switch2

```
enable
configure terminal
hostname Switch2

vlan 10
 name Sales
vlan 20
 name HR
exit

interface Fa0/1
 switchport mode access
 switchport access vlan 10
 no shutdown

! INTENTIONAL FAULT: Native VLAN 99 does not match Switch1 native VLAN 1
interface Gi0/1
 switchport mode trunk
 switchport trunk allowed vlan 1,10,20
 switchport trunk native vlan 99
 no shutdown

end
write memory
```

### PC1
- **IP Address:** 192.168.1.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.1.1

### PC2
- **IP Address:** 192.168.1.20
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.1.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | PC1 and PC2 on same VLAN across switches cannot ping each other |
| **Root Cause** | Native VLAN mismatch — Switch1 native VLAN 1, Switch2 native VLAN 99 |
| **OSI Layer** | Layer 2 |
| **Severity** | High |

## Verification Commands

```
show interfaces trunk       ! On both switches — compare native VLAN
show cdp neighbors          ! May show CDP native VLAN mismatch warning
ping 192.168.1.20           ! From PC1 — should FAIL or intermittent
```

## Fix (Do NOT apply — reference only)

```
! On Switch2:
interface Gi0/1
 switchport trunk native vlan 1
```
