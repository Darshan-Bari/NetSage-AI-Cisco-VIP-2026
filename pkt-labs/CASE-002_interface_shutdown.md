# CASE-002: Router Interface Administratively Down
## Save as: `CASE-002_interface_shutdown.pkt`

---

## Topology Diagram

```
    +------+          +----------+          +----------+
    |  PC0 |---Fa0----|  Switch1  |---Gi0/1----|  Router1 |
    +------+          | Fa0/1    |          | Gi0/0    |
                      +----------+          +----------+
```

## Topology Setup (Device Placement)

### Devices to Place
| Device | Type | Label |
|--------|------|-------|
| 1x Router | 2911 | Router1 |
| 1x Switch | 2960-24TT | Switch1 |
| 1x PC | PC-PT | PC0 |

### Cable Connections
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| PC0 | FastEthernet0 | Switch1 | Fa0/1 | Copper Straight-Through |
| Switch1 | Gi0/1 | Router1 | Gi0/0 | Copper Straight-Through |

---

## Device Configuration

### Router1

```
enable
configure terminal
hostname Router1

interface GigabitEthernet0/0
 ip address 192.168.1.1 255.255.255.0
 ! INTENTIONAL FAULT: interface is left in shutdown state (default)
 ! Do NOT add 'no shutdown'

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
interface Gi0/1
 no shutdown

end
write memory
```

### PC0
- **IP Address:** 192.168.1.10
- **Subnet Mask:** 255.255.255.0
- **Default Gateway:** 192.168.1.1

---

## Fault Summary

| Item | Detail |
|------|--------|
| **Symptom** | PC0 cannot ping default gateway 192.168.1.1; link lights are green |
| **Root Cause** | Router1 Gi0/0 is administratively down (needs `no shutdown`) |
| **OSI Layer** | Layer 1 |
| **Severity** | High |

## Verification Commands

```
show ip interface brief
show interfaces GigabitEthernet0/0
ping 192.168.1.1    ! From PC0 — should FAIL
```

## Fix (Do NOT apply — reference only)

```
interface GigabitEthernet0/0
 no shutdown
```
