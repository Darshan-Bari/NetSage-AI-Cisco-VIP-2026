# CASE-001: Missing Inter-VLAN Route & VLAN Not on Trunk
## Save as: `CASE-001_intervlan_routing.pkt`

---

## Topology Diagram

```
                    +----------+
                    |   MLS1   |  (Layer 3 Switch - 3560)
                    | Gi0/1    |--- trunk to nothing (uplink)
                    | Fa0/1-2  |--- VLAN 10 (Sales)
                    | Fa0/3-4  |--- VLAN 20 (HR)
                    | Fa0/5    |--- VLAN 30 (Servers)
                    +----------+
                   /     |       \
              PC1(V10) PC2(V20) Server1(V30)
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 1x Layer 3 Switch | 3560-24PS | MLS1 |
| 2x PC | PC-PT | PC1, PC2 |
| 1x Server | Server-PT | Server1 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC1 | FastEthernet0 | MLS1 | Fa0/1 | Copper Straight-Through |
| PC2 | FastEthernet0 | MLS1 | Fa0/3 | Copper Straight-Through |
| Server1 | FastEthernet0 | MLS1 | Fa0/5 | Copper Straight-Through |

---

## Device Configuration

### MLS1 (3560 Layer 3 Switch)

```
enable
configure terminal
hostname MLS1

! Create VLANs
vlan 10
 name Sales
vlan 20
 name HR
vlan 30
 name Servers
exit

! Assign ports to VLANs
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
interface Fa0/4
 switchport mode access
 switchport access vlan 20
 no shutdown
interface Fa0/5
 switchport mode access
 switchport access vlan 30
 no shutdown

! Enable IP routing
ip routing

! Configure SVIs - INTENTIONAL FAULT: No SVI for VLAN 30
interface Vlan10
 ip address 192.168.10.1 255.255.255.0
 no shutdown
interface Vlan20
 ip address 192.168.20.1 255.255.255.0
 no shutdown
! NOTE: VLAN 30 SVI is intentionally NOT configured

! Configure trunk (with FAULT: VLAN 30 not allowed)
interface Gi0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown

end
write memory
```

### PC1 (VLAN 10)
- **IP Address:** 192.168.10.5
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.10.1
- **DNS:** 8.8.8.8

### PC2 (VLAN 20)
- **IP Address:** 192.168.20.5
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.20.1
- **DNS:** 8.8.8.8

### Server1 (VLAN 30)
- **IP Address:** 192.168.30.100
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.30.1
- **DNS:** 8.8.8.8

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | PC1 can ping gateway but cannot reach Server1 |
| **Root Cause** | No SVI for VLAN 30 + VLAN 30 not allowed on trunk |
| **OSI Layer** | Layer 3 |
| **Severity** | High |

## Verification Commands

```
show ip route
show vlan brief
show interfaces trunk
ping 192.168.30.100    ! From PC1 — should FAIL
ping 192.168.10.1      ! From PC1 — should SUCCEED
```

## Fix (Do NOT apply — this is for reference only)

```
interface Vlan30
 ip address 192.168.30.1 255.255.255.0
 no shutdown

interface Gi0/1
 switchport trunk allowed vlan add 30
```
