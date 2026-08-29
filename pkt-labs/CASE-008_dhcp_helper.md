# CASE-008: Missing DHCP Helper Address (Relay)
## Save as: `CASE-008_dhcp_helper.pkt`

---

## Topology Diagram

```
    +------+     +----------+     +----------+     +----------+
    |  PC1 |-----|  Switch1  |-----|  Router1 |-----|  Router2 |
    +------+     | Fa0/1    |     | Gi0/0    |     | Gi0/0    |
                 +----------+     | Gi0/1    |     | (DHCP    |
                                  +----------+     |  Server) |
                             10.0.1.0/24    10.0.2.0/24
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 2x Router | 2911 | Router1, Router2 |
| 1x Switch | 2960-24TT | Switch1 |
| 1x PC | PC-PT | PC1 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC1 | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| Switch1 | Gi0/1 | Router1 | Gi0/0 | Copper Straight-Through |
| Router1 | Gi0/1 | Router2 | Gi0/0 | Copper Crossover |

---

## Device Configuration

### Router2 (DHCP Server)

```
enable
configure terminal
hostname Router2

interface GigabitEthernet0/0
 ip address 10.0.2.1 255.255.255.0
 no shutdown

! DHCP pool for remote subnet
ip dhcp pool REMOTE_LAN
 network 10.0.1.0 255.255.255.0
 default-router 10.0.1.1
 dns-server 8.8.8.8

ip dhcp excluded-address 10.0.1.1 10.0.1.10

! Route back to client subnet
ip route 10.0.1.0 255.255.255.0 10.0.2.2

end
write memory
```

### Router1 (Relay — with fault)

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 ip address 10.0.1.1 255.255.255.0
 ! INTENTIONAL FAULT: Missing 'ip helper-address 10.0.2.1'
 no shutdown

interface GigabitEthernet0/1
 ip address 10.0.2.2 255.255.255.0
 no shutdown

end
write memory
```

### Switch1

```
enable
configure terminal
hostname Switch1
end
write memory
```

### PC1
- Set IP configuration to **DHCP** (Desktop → IP Configuration → DHCP)
- PC should get APIPA address 169.254.x.x (fault behavior)

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | PC receives APIPA address (169.254.x.x) instead of 10.0.1.x |
| **Root Cause** | Missing `ip helper-address` on Router1 Gi0/0 — DHCP broadcasts not relayed |
| **OSI Layer** | Layer 7 |
| **Severity** | High |

## Verification Commands

```
show running-config interface Gi0/0    ! On Router1
ipconfig                                ! On PC1
show ip dhcp binding                    ! On Router2
```

## Fix (Do NOT apply — reference only)

```
interface GigabitEthernet0/0
 ip helper-address 10.0.2.1
```
