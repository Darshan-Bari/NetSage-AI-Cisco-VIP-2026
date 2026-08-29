# CASE-022: Wrong STP Root Bridge
## Save as: `CASE-022_stp_root_bridge.pkt`

---

## Topology Diagram

```
              +------+
              |  SW1 |
             /| Fa0/1|\ 
            / | Fa0/2| \
           /  +------+  \
          /               \
    +------+          +------+
    |  SW2 |----------|  SW3 |
    | Fa0/1|  Fa0/2   | Fa0/1|
    | Fa0/2|          | Fa0/2|
    +------+          +------+
       |                 |
    +------+          +------+
    |  PC1 |          |  PC2 |
    +------+          +------+
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 3x Switch | 2960-24TT | SW1, SW2, SW3 |
| 2x PC | PC-PT | PC1, PC2 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| SW1 | Fa0/1 | SW2 | Fa0/1 | Copper Crossover |
| SW1 | Fa0/2 | SW3 | Fa0/1 | Copper Crossover |
| SW2 | Fa0/2 | SW3 | Fa0/2 | Copper Crossover |
| PC1 | FastEthernet0 | SW2 | Fa0/3 | Copper Straight-Through |
| PC2 | FastEthernet0 | SW3 | Fa0/3 | Copper Straight-Through |

---

## Device Configuration

### SW1

```
enable
configure terminal
hostname SW1

vlan 10
 name Sales
exit

interface Fa0/1
 switchport mode trunk
 no shutdown
interface Fa0/2
 switchport mode trunk
 no shutdown

! SW1 SHOULD be root but is NOT — we don't set priority here
! INTENTIONAL FAULT: SW1 has default priority and higher MAC than SW3

end
write memory
```

### SW2

```
enable
configure terminal
hostname SW2

vlan 10
 name Sales
exit

interface Fa0/1
 switchport mode trunk
 no shutdown
interface Fa0/2
 switchport mode trunk
 no shutdown
interface Fa0/3
 switchport mode access
 switchport access vlan 10
 no shutdown

end
write memory
```

### SW3

```
enable
configure terminal
hostname SW3

vlan 10
 name Sales
exit

interface Fa0/1
 switchport mode trunk
 no shutdown
interface Fa0/2
 switchport mode trunk
 no shutdown
interface Fa0/3
 switchport mode access
 switchport access vlan 10
 no shutdown

! INTENTIONAL FAULT: SW3 becomes root due to lowest MAC (default priority)
! All switches have priority 32778 but SW3 has lowest MAC → root

end
write memory
```

> **Note:** In Packet Tracer, the root bridge is elected by lowest bridge ID (priority + MAC). Since all have default priority, the switch with the lowest MAC becomes root. SW3 will likely become root. The fault is that SW1 *should* be root for optimal traffic flow.

### PC1
- **IP Address:** 192.168.10.10
- **Subnet Mask:** 255.255.255.0

### PC2
- **IP Address:** 192.168.10.20
- **Subnet Mask:** 255.255.255.0

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | Suboptimal STP path; wrong root bridge elected |
| **Root Cause** | SW3 became root bridge via lowest MAC; SW1 needs `spanning-tree vlan 10 priority 4096` |
| **OSI Layer** | Layer 2 |
| **Severity** | Medium |

## Verification Commands

```
show spanning-tree vlan 10     ! On all 3 switches
! Check which bridge says "This bridge is the root"
```

## Fix (Do NOT apply — reference only)

```
! On SW1:
spanning-tree vlan 10 priority 4096
```
