# CASE-024: ACL Applied in Wrong Direction
## Save as: `CASE-024_acl_wrong_direction.pkt`

---

## Topology Diagram

```
    +---------+     +----------+     +----------+     +----------+
    | ExtPC   |-----|  ISP_SW  |-----|  Router1 |-----|  Int_SW  |-----| WebSrv |
    +---------+     +----------+     | Gi0/0    |     +----------+     +---------+
                                     | Gi0/1    |
                   External          +----------+          Internal
               203.0.113.0/24                          192.168.1.0/24
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 1x Router | 2911 | Router1 |
| 2x Switch | 2960-24TT | ISP_SW, Int_SW |
| 1x PC | PC-PT | ExtPC |
| 1x Server | Server-PT | WebSrv |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| ExtPC | FastEthernet0 | ISP_SW | Fa0/1 | Copper Straight-Through |
| ISP_SW | Gi0/1 | Router1 | Gi0/1 | Copper Straight-Through |
| Router1 | Gi0/0 | Int_SW | Gi0/1 | Copper Straight-Through |
| WebSrv | FastEthernet0 | Int_SW | Fa0/1 | Copper Straight-Through |

---

## Device Configuration

### Router1

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 ip address 192.168.1.1 255.255.255.0
 no shutdown

interface GigabitEthernet0/1
 ip address 203.0.113.1 255.255.255.0
 ! INTENTIONAL FAULT: ACL applied 'out' instead of 'in'
 ip access-group WEB_ACCESS out
 no shutdown

! ACL to allow HTTP to web server
ip access-list extended WEB_ACCESS
 permit tcp any host 192.168.1.100 eq 80
 deny ip any any

end
write memory
```

### WebSrv (Server)
- **IP Address:** 192.168.1.100
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.1.1
- **Enable HTTP service:** Services tab → HTTP → On

### ExtPC
- **IP Address:** 203.0.113.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 203.0.113.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | Web server unreachable from external network; ping works (ICMP not filtered) |
| **Root Cause** | ACL applied in wrong direction — `out` on Gi0/1 instead of `in` |
| **OSI Layer** | Layer 4 |
| **Severity** | High |

## Verification Commands

```
show access-lists
show running-config interface Gi0/1
! From ExtPC: try browsing to 192.168.1.100 — should FAIL
! From ExtPC: ping 192.168.1.100 — may work (no ICMP rule)
```

## Fix (Do NOT apply — reference only)

```
interface GigabitEthernet0/1
 no ip access-group WEB_ACCESS out
 ip access-group WEB_ACCESS in
```
