# NetSage AI — Packet Tracer Lab Files Guide

> **15 Packet Tracer Lab Topologies** for the NetSage AI Troubleshooting Cases

## Selected Cases (15)

| # | Case ID | Category | Fault Summary |
|---|---------|----------|---------------|
| 1 | CASE-001 | Inter-VLAN Routing | Missing SVI / VLAN 30 not on trunk |
| 2 | CASE-002 | Interface Config | Router interface admin shutdown |
| 3 | CASE-003 | DHCP | Exclusion range covers entire subnet |
| 4 | CASE-005 | NAT | Missing `ip nat inside` |
| 5 | CASE-006 | Inter-VLAN (RoS) | Wrong VLAN encapsulation on subinterface |
| 6 | CASE-008 | DHCP Relay | Missing `ip helper-address` |
| 7 | CASE-011 | Trunk Config | Native VLAN mismatch |
| 8 | CASE-013 | WAN | Serial encapsulation mismatch (HDLC vs PPP) |
| 9 | CASE-014 | OSPF | Area mismatch between routers |
| 10 | CASE-018 | Port Security | Sticky MAC violation, err-disabled |
| 11 | CASE-019 | EIGRP | AS number mismatch |
| 12 | CASE-022 | STP | Wrong root bridge elected |
| 13 | CASE-023 | EtherChannel | Channel mode mismatch (PAgP vs static) |
| 14 | CASE-024 | ACL | ACL applied in wrong direction |
| 15 | CASE-032 | DHCP Snooping | Trust port not configured |

## How to Use

1. Open each `.md` guide in the `pkt-labs/` folder
2. Follow the **Topology Setup** section to place and connect devices
3. Follow the **Device Configuration** section — paste CLI commands exactly
4. Save as the indicated `.pkt` filename
5. The resulting topology will have the **intentional fault** embedded
6. Use NetSage AI dashboard to diagnose each case

## Naming Convention

Files should be saved as: `CASE-XXX_short_description.pkt`
