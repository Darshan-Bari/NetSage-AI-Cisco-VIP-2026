# CASE-003: DHCP Exclusion Range Covers Entire Subnet
## Save as: `CASE-003_dhcp_exclusion.pkt`

---

## Topology Diagram

```
    +------+          +----------+          +----------+
    |  PC1 |---Fa0----|  Switch1  |---Gi0/1----|  Router1 |
    +------+          | Fa0/1    |          | Gi0/0    |
    +------+          | Fa0/2    |          | (DHCP    |
    |  PC2 |---Fa0----+----------+          |  Server) |
    +------+                                +----------+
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

### Router1

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 ip address 192.168.10.1 255.255.255.0
 no shutdown

! DHCP Configuration with INTENTIONAL FAULT
! Exclusion range covers the ENTIRE usable subnet
ip dhcp excluded-address 192.168.10.1 192.168.10.254

ip dhcp pool VLAN10_POOL
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 8.8.8.8

end
write memory
```

### Switch1

```
enable
configure terminal
hostname Switch1

interface Fa0/1
 no shutdown
interface Fa0/2
 no shutdown
interface Gi0/1
 no shutdown

end
write memory
```

### PC1 & PC2
- Set IP configuration to **DHCP** (Desktop → IP Configuration → DHCP)
- They should NOT receive an IP address (fault behavior)

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | DHCP clients not receiving IP addresses |
| **Root Cause** | `ip dhcp excluded-address 192.168.10.1 192.168.10.254` excludes ALL usable IPs |
| **OSI Layer** | Layer 7 |
| **Severity** | High |

## Verification Commands

```
show ip dhcp pool
show ip dhcp binding
show running-config | section dhcp
```

## Fix (Do NOT apply — reference only)

```
no ip dhcp excluded-address 192.168.10.1 192.168.10.254
ip dhcp excluded-address 192.168.10.1 192.168.10.10
```
