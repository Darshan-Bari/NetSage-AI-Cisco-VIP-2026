# CASE-023: EtherChannel Mode Mismatch (PAgP vs Static)
## Save as: `CASE-023_etherchannel_mismatch.pkt`

---

## Topology Diagram

```
    +----------+  Fa0/1---Fa0/1  +----------+
    |  Switch1 |=================|  Switch2 |
    |          |  Fa0/2---Fa0/2  |          |
    +----------+  (EtherChannel) +----------+
        |                            |
     +------+                     +------+
     |  PC1 |                     |  PC2 |
     +------+                     +------+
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
| Switch1 | Fa0/1 | Switch2 | Fa0/1 | Copper Crossover |
| Switch1 | Fa0/2 | Switch2 | Fa0/2 | Copper Crossover |
| PC1 | FastEthernet0 | Switch1 | Fa0/3 | Copper Straight-Through |
| PC2 | FastEthernet0 | Switch2 | Fa0/3 | Copper Straight-Through |

---

## Device Configuration

### Switch1

```
enable
configure terminal
hostname Switch1

vlan 10
 name Sales
exit

interface range Fa0/1 - 2
 switchport mode trunk
 channel-group 1 mode desirable
 no shutdown

interface Fa0/3
 switchport mode access
 switchport access vlan 10
 no shutdown

interface Port-channel1
 switchport mode trunk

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
exit

! INTENTIONAL FAULT: mode 'on' does not negotiate with PAgP 'desirable'
interface range Fa0/1 - 2
 switchport mode trunk
 channel-group 1 mode on
 no shutdown

interface Fa0/3
 switchport mode access
 switchport access vlan 10
 no shutdown

interface Port-channel1
 switchport mode trunk

end
write memory
```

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
| **Symptom** | EtherChannel Port-channel1 is down (SD state); individual ports show (I) |
| **Root Cause** | Mode mismatch — Switch1 uses PAgP `desirable`, Switch2 uses `on` (static) |
| **OSI Layer** | Layer 2 |
| **Severity** | High |

## Verification Commands

```
show etherchannel summary       ! On both — Po1 should show SD
show etherchannel port-channel
show running-config | section channel
```

## Fix (Do NOT apply — reference only)

```
! On Switch2 — match PAgP:
interface range Fa0/1 - 2
 no channel-group 1
 channel-group 1 mode desirable

! OR on Switch1 — match static:
interface range Fa0/1 - 2
 no channel-group 1
 channel-group 1 mode on
```
