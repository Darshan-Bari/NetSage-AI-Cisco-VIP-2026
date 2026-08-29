# CASE-006: Wrong VLAN Encapsulation on Router Subinterface
## Save as: `CASE-006_ros_vlan_mismatch.pkt`

---

## Topology Diagram

```
    +------+                              +----------+
    |  PC1 |---Fa0/1---+                  |  Router1 |
    +------+ (VLAN 10) |   +----------+  | Gi0/0.10 |
                        +---|  Switch1  |--| Gi0/0.20 |
    +------+ (VLAN 20) |   | Fa0/24   |  | Gi0/0    |
    |  PC3 |---Fa0/3---+   | (trunk)  |  +----------+
    +------+                +----------+
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 1x Router | 2911 | Router1 |
| 1x Switch | 2960-24TT | Switch1 |
| 3x PC | PC-PT | PC1, PC2, PC3 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC1 | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| PC2 | FastEthernet0 | Switch1 | Fa0/2 | Copper Straight-Through |
| PC3 | FastEthernet0 | Switch1 | Fa0/3 | Copper Straight-Through |
| Switch1 | Fa0/24 | Router1 | Gi0/0 | Copper Straight-Through |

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
interface Fa0/2
 switchport mode access
 switchport access vlan 10
 no shutdown
interface Fa0/3
 switchport mode access
 switchport access vlan 20
 no shutdown

interface Fa0/24
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown

end
write memory
```

### Router1

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 no shutdown

interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 ip address 192.168.10.1 255.255.255.0

! INTENTIONAL FAULT: Encapsulation says VLAN 10 instead of VLAN 20
interface GigabitEthernet0/0.20
 encapsulation dot1Q 10
 ip address 192.168.20.1 255.255.255.0

end
write memory
```

### PC1 (VLAN 10)
- **IP Address:** 192.168.10.5
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.10.1

### PC2 (VLAN 10)
- **IP Address:** 192.168.10.6
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.10.1

### PC3 (VLAN 20)
- **IP Address:** 192.168.20.5
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.20.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | PC1 can ping PC2 but cannot ping PC3 (VLAN 20) |
| **Root Cause** | Subinterface Gi0/0.20 encapsulated as VLAN 10 instead of VLAN 20 |
| **OSI Layer** | Layer 2 |
| **Severity** | High |

## Verification Commands

```
show interfaces GigabitEthernet0/0.10
show interfaces GigabitEthernet0/0.20
show interfaces trunk           ! On Switch1
ping 192.168.20.5               ! From PC1 — should FAIL
ping 192.168.10.6               ! From PC1 — should SUCCEED
```

## Fix (Do NOT apply — reference only)

```
interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
```
