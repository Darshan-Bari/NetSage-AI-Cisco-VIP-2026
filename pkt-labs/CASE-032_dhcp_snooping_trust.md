# CASE-032: DHCP Snooping Trust Port Not Configured
## Save as: `CASE-032_dhcp_snooping_trust.pkt`

---

## Topology Diagram

```
    +------+     +----------+     +----------+
    |  PC1 |-----|  Switch1  |-----|  Router1 |
    +------+     | Fa0/1    |     | Gi0/0    |
    +------+     | Fa0/2    |     | (DHCP    |
    |  PC2 |-----|          |Gi0/1|  Server) |
    +------+     +----------+     +----------+
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 1x Router | 2911 | Router1 |
| 1x Switch | 2960-24TT | Switch1 |
| 2x PC | PC-PT | PC1, PC2 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC1 | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| PC2 | FastEthernet0 | Switch1 | Fa0/2 | Copper Straight-Through |
| Switch1 | Gi0/1 | Router1 | Gi0/0 | Copper Straight-Through |

---

## Device Configuration

### Router1 (DHCP Server)

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 ip address 192.168.10.1 255.255.255.0
 no shutdown

ip dhcp pool LAN_POOL
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 8.8.8.8

ip dhcp excluded-address 192.168.10.1 192.168.10.10

end
write memory
```

### Switch1

```
enable
configure terminal
hostname Switch1

vlan 10
 name Users
exit

interface Fa0/1
 switchport mode access
 switchport access vlan 10
 no shutdown

interface Fa0/2
 switchport mode access
 switchport access vlan 10
 no shutdown

interface Gi0/1
 switchport mode access
 switchport access vlan 10
 ! INTENTIONAL FAULT: Missing 'ip dhcp snooping trust'
 no shutdown

! Enable DHCP snooping
ip dhcp snooping
ip dhcp snooping vlan 10

end
write memory
```

### PC1 & PC2
- Set IP configuration to **DHCP** (Desktop → IP Configuration → DHCP)
- PCs should NOT receive IP addresses (DHCP offers dropped by snooping)

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | DHCP clients cannot get IP addresses after enabling DHCP snooping |
| **Root Cause** | Gi0/1 (uplink to DHCP server) is untrusted — DHCP offers are dropped |
| **OSI Layer** | Layer 2 |
| **Severity** | High |

## Verification Commands

```
show ip dhcp snooping
show ip dhcp snooping binding
show interfaces Gi0/1          ! Check trust state
! On Router1:
show ip dhcp binding            ! Should be empty (offers dropped)
```

## Fix (Do NOT apply — reference only)

```
interface Gi0/1
 ip dhcp snooping trust
```
