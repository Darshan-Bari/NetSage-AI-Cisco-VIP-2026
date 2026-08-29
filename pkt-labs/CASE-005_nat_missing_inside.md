# CASE-005: NAT Inside Interface Missing
## Save as: `CASE-005_nat_missing_inside.pkt`

---

## Topology Diagram

```
    +------+     +----------+     +----------+     +-----------+
    |  PC1 |-----|  Switch1  |-----|  Router1 |-----|  ISP_RTR  |
    +------+     | Fa0/1    |     | Gi0/0    |     | Gi0/0     |
                 +----------+     | Gi0/1    |     +-----------+
                                  +----------+
                              Internal   External
                         192.168.1.0/24  203.0.113.0/24
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 2x Router | 2911 | Router1, ISP_RTR |
| 1x Switch | 2960-24TT | Switch1 |
| 1x PC | PC-PT | PC1 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC1 | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| Switch1 | Gi0/1 | Router1 | Gi0/0 | Copper Straight-Through |
| Router1 | Gi0/1 | ISP_RTR | Gi0/0 | Copper Crossover |

---

## Device Configuration

### Router1

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 ip address 192.168.1.1 255.255.255.0
 ! INTENTIONAL FAULT: Missing 'ip nat inside'
 no shutdown

interface GigabitEthernet0/1
 ip address 203.0.113.2 255.255.255.0
 ip nat outside
 no shutdown

! INTENTIONAL FAULT: NAT rule is backwards
ip nat outside source static 203.0.113.2 192.168.1.1

! Default route to ISP
ip route 0.0.0.0 0.0.0.0 203.0.113.1

end
write memory
```

### ISP_RTR

```
enable
configure terminal
hostname ISP_RTR

interface GigabitEthernet0/0
 ip address 203.0.113.1 255.255.255.0
 no shutdown

! Simulated internet - route back to internal net (for testing)
ip route 192.168.1.0 255.255.255.0 203.0.113.2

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
- **IP Address:** 192.168.1.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.1.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | Internal hosts cannot reach the internet; pings from Router1 external interface succeed |
| **Root Cause** | Gi0/0 missing `ip nat inside`; NAT rule uses `outside source` instead of `inside source` |
| **OSI Layer** | Layer 3 |
| **Severity** | High |

## Verification Commands

```
show ip nat translations
show ip nat statistics
show running-config | section nat
ping 203.0.113.1    ! From PC1 — should FAIL
```

## Fix (Do NOT apply — reference only)

```
no ip nat outside source static 203.0.113.2 192.168.1.1
ip nat inside source list 1 interface Gi0/1 overload
access-list 1 permit 192.168.1.0 0.0.0.255

interface Gi0/0
 ip nat inside
```
