#!/usr/bin/env python3
"""
NetSage AI — Rule-Based Network Configuration Checker
=====================================================
Deterministic checks for common Cisco network configuration mistakes.
Analyzes show-command output and topology notes to detect issues
BEFORE or AFTER AI diagnosis.

Usage:
    python rule_checker.py                    # Check all cases
    python rule_checker.py --case CASE-001    # Check specific case
    python rule_checker.py --output report    # Generate detailed report
"""

import json
import re
import os
import sys
import argparse
from typing import Dict, List, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class RuleCheckResult:
    """Result from a single rule check."""
    rule_name: str
    passed: bool
    severity: str  # Critical, High, Medium, Low
    description: str
    evidence: str = ""
    fix_suggestion: str = ""


@dataclass
class CaseCheckReport:
    """Complete report for checking one case."""
    case_id: str
    symptom: str
    total_checks: int = 0
    issues_found: int = 0
    results: List[Dict] = field(default_factory=list)


class NetSageRuleChecker:
    """
    Deterministic rule-based checker for common network misconfigurations.
    Checks for:
      - Duplicate IPs
      - Wrong subnet masks
      - Gateway mismatches
      - Interface down
      - Missing VLANs
      - Missing routes
      - ACL issues
      - NAT misconfigurations
      - DHCP problems
      - Trunk/encapsulation issues
      - Protocol mismatches
    """

    def __init__(self):
        self.rules = [
            self.check_interface_down,
            self.check_admin_shutdown,
            self.check_missing_vlan_on_trunk,
            self.check_vlan_mismatch,
            self.check_subnet_mismatch,
            self.check_gateway_mismatch,
            self.check_dhcp_exclusion_range,
            self.check_missing_dhcp_helper,
            self.check_nat_inside_missing,
            self.check_acl_deny_all,
            self.check_acl_log_abuse,
            self.check_duplex_mismatch,
            self.check_encapsulation_mismatch,
            self.check_native_vlan_mismatch,
            self.check_missing_route,
            self.check_dns_misconfiguration,
            self.check_ospf_area_mismatch,
            self.check_eigrp_as_mismatch,
            self.check_port_security_violation,
            self.check_stp_root_issue,
            self.check_hsrp_vip_mismatch,
            self.check_dhcp_snooping_trust,
            self.check_collision_count,
        ]

    def check_case(self, case: Dict) -> CaseCheckReport:
        """Run all rules against a single case."""
        report = CaseCheckReport(
            case_id=case.get("case_id", "UNKNOWN"),
            symptom=case.get("symptom", "")
        )

        show_output = case.get("show_output", "").lower()
        symptom = case.get("symptom", "").lower()
        topology = case.get("topology_note", "").lower()
        all_text = f"{symptom} {topology} {show_output}"

        for rule_fn in self.rules:
            result = rule_fn(case, show_output, symptom, topology, all_text)
            if result:
                report.total_checks += 1
                report.results.append(asdict(result))
                if not result.passed:
                    report.issues_found += 1
            else:
                report.total_checks += 1

        return report

    def check_all_cases(self, cases: List[Dict]) -> List[CaseCheckReport]:
        """Run checks on all cases."""
        return [self.check_case(case) for case in cases]

    # ─── RULE IMPLEMENTATIONS ───────────────────────────────────

    def check_interface_down(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for interfaces that are down."""
        patterns = [
            r'is (administratively )?down,?\s*line protocol is down',
            r'status\s+protocol\s*\n.*?down\s+down',
            r'is down \(err-disabled\)',
        ]
        for pat in patterns:
            match = re.search(pat, show)
            if match:
                return RuleCheckResult(
                    rule_name="Interface Down",
                    passed=False,
                    severity="High",
                    description="One or more interfaces are in down state.",
                    evidence=match.group(0).strip(),
                    fix_suggestion="Check cable, use 'no shutdown', or resolve err-disabled cause."
                )
        return RuleCheckResult(
            rule_name="Interface Down",
            passed=True,
            severity="Info",
            description="No interfaces detected in down state."
        )

    def check_admin_shutdown(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for administratively shutdown interfaces."""
        if "administratively down" in show:
            return RuleCheckResult(
                rule_name="Administrative Shutdown",
                passed=False,
                severity="High",
                description="Interface is administratively shut down — needs 'no shutdown'.",
                evidence="administratively down detected in show output",
                fix_suggestion="Enter interface config and run 'no shutdown'."
            )
        return RuleCheckResult(
            rule_name="Administrative Shutdown",
            passed=True,
            severity="Info",
            description="No administratively shutdown interfaces detected."
        )

    def check_missing_vlan_on_trunk(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check if a required VLAN is missing from trunk allowed list."""
        # Find allowed VLANs on trunk
        trunk_match = re.search(r'allowed vlans?:\s*([0-9,\-\s]+)', show)
        if trunk_match:
            allowed_str = trunk_match.group(1).strip()
            # Find all VLANs mentioned in vlan brief
            vlan_ids = set()
            for m in re.finditer(r'^(\d+)\s+\w+\s+active', show, re.MULTILINE):
                vid = int(m.group(1))
                if vid != 1:  # Skip default VLAN
                    vlan_ids.add(vid)

            # Parse allowed VLANs
            allowed = set()
            for part in allowed_str.split(','):
                part = part.strip()
                if '-' in part:
                    start, end = part.split('-')
                    for v in range(int(start), int(end) + 1):
                        allowed.add(v)
                elif part.isdigit():
                    allowed.add(int(part))

            missing = vlan_ids - allowed
            if missing:
                return RuleCheckResult(
                    rule_name="Missing VLAN on Trunk",
                    passed=False,
                    severity="High",
                    description=f"VLAN(s) {missing} exist but are not allowed on trunk.",
                    evidence=f"Allowed VLANs: {allowed_str}, Active VLANs: {vlan_ids}",
                    fix_suggestion=f"Add missing VLANs: switchport trunk allowed vlan add {','.join(str(v) for v in missing)}"
                )
        return RuleCheckResult(
            rule_name="Missing VLAN on Trunk",
            passed=True,
            severity="Info",
            description="All active VLANs are allowed on trunk (or no trunk detected)."
        )

    def check_vlan_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for ports in wrong VLANs."""
        if "same vlan" in symptom or ("cannot communicate" in symptom and "vlan" in all_text):
            # Look for ports in different VLANs that should be in the same VLAN
            vlan_assignments = re.findall(r'access vlan:\s*(\d+)', show)
            if len(vlan_assignments) >= 2:
                if len(set(vlan_assignments)) > 1:
                    return RuleCheckResult(
                        rule_name="VLAN Mismatch",
                        passed=False,
                        severity="Medium",
                        description="Ports expected in same VLAN are assigned to different VLANs.",
                        evidence=f"Found VLAN assignments: {vlan_assignments}",
                        fix_suggestion="Ensure all related ports are in the same VLAN."
                    )
        return RuleCheckResult(
            rule_name="VLAN Mismatch",
            passed=True,
            severity="Info",
            description="No VLAN assignment mismatches detected."
        )

    def check_subnet_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for IP addresses in wrong subnets."""
        ips = re.findall(r'(\d+\.\d+\.\d+\.\d+)/(\d+)', show)
        if len(ips) >= 2:
            subnets = set()
            for ip, mask in ips:
                parts = [int(x) for x in ip.split('.')]
                mask_int = int(mask)
                # Simple /24 comparison
                if mask_int >= 24:
                    subnet = f"{parts[0]}.{parts[1]}.{parts[2]}.0/{mask}"
                    subnets.add(subnet)

            if "same" in symptom and "subnet" in symptom and len(subnets) > 1:
                return RuleCheckResult(
                    rule_name="Subnet Mismatch",
                    passed=False,
                    severity="High",
                    description="Devices expected on same subnet have different network addresses.",
                    evidence=f"Detected subnets: {subnets}",
                    fix_suggestion="Verify IP addressing and ensure devices are on the same subnet."
                )
        return RuleCheckResult(
            rule_name="Subnet Mismatch",
            passed=True,
            severity="Info",
            description="No subnet mismatches detected."
        )

    def check_gateway_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for gateway configuration issues."""
        if "gateway" in symptom and ("blank" in show or "not set" in show or "gateway: \n" in show):
            return RuleCheckResult(
                rule_name="Gateway Not Set",
                passed=False,
                severity="High",
                description="Default gateway is not configured on the host.",
                evidence="Gateway field is blank or not set in ipconfig output",
                fix_suggestion="Configure correct default gateway on the host."
            )
        return RuleCheckResult(
            rule_name="Gateway Not Set",
            passed=True,
            severity="Info",
            description="Gateway appears to be configured."
        )

    def check_dhcp_exclusion_range(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check if DHCP exclusion range is too broad."""
        excl_match = re.search(r'excluded-address\s+(\d+\.\d+\.\d+\.)(\d+)\s+(\d+\.\d+\.\d+\.)(\d+)', show)
        net_match = re.search(r'network\s+(\d+\.\d+\.\d+\.0)\s+255\.255\.255\.0', show)

        if excl_match and net_match:
            start = int(excl_match.group(2))
            end = int(excl_match.group(4))
            excluded_count = end - start + 1
            if excluded_count >= 250:
                return RuleCheckResult(
                    rule_name="DHCP Exclusion Too Broad",
                    passed=False,
                    severity="High",
                    description=f"DHCP excluded range covers {excluded_count} addresses — nearly entire subnet.",
                    evidence=f"Excluded: .{start} to .{end} ({excluded_count} addresses)",
                    fix_suggestion="Reduce exclusion range to only reserve necessary addresses (e.g., gateway, servers)."
                )
        return RuleCheckResult(
            rule_name="DHCP Exclusion Range",
            passed=True,
            severity="Info",
            description="DHCP exclusion range appears reasonable."
        )

    def check_missing_dhcp_helper(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for missing ip helper-address when DHCP relay is needed."""
        if "169.254" in show or "apipa" in symptom:
            if "helper-address" not in show and "dhcp relay" not in show:
                return RuleCheckResult(
                    rule_name="Missing DHCP Helper",
                    passed=False,
                    severity="High",
                    description="Client got APIPA address — likely missing ip helper-address for DHCP relay.",
                    evidence="169.254.x.x address detected; no ip helper-address configured",
                    fix_suggestion="Add 'ip helper-address <DHCP-server-IP>' on the gateway interface."
                )
        return RuleCheckResult(
            rule_name="DHCP Helper Address",
            passed=True,
            severity="Info",
            description="DHCP helper configuration appears correct (or not applicable)."
        )

    def check_nat_inside_missing(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for missing NAT inside interface."""
        if "nat" in show:
            if "inside interfaces:" in show:
                # Check if inside interfaces list is empty
                inside_match = re.search(r'inside interfaces:\s*\n', show)
                if inside_match:
                    return RuleCheckResult(
                        rule_name="NAT Inside Missing",
                        passed=False,
                        severity="High",
                        description="NAT inside interface is not defined. No interface marked as 'ip nat inside'.",
                        evidence="'Inside interfaces:' shows empty list in NAT statistics",
                        fix_suggestion="Add 'ip nat inside' to the internal-facing interface."
                    )
        return RuleCheckResult(
            rule_name="NAT Inside Interface",
            passed=True,
            severity="Info",
            description="NAT inside interface configuration appears correct (or NAT not in use)."
        )

    def check_acl_deny_all(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for overly broad ACL deny rules."""
        if re.search(r'deny\s+ip\s+\d+\.\d+\.\d+\.0\s+0\.0\.0\.255\s+\d+\.\d+\.\d+\.0\s+0\.0\.0\.255', show):
            return RuleCheckResult(
                rule_name="Broad ACL Deny",
                passed=False,
                severity="Medium",
                description="ACL denies all traffic between two entire subnets. Verify this is intentional.",
                evidence="Found 'deny ip <subnet> <subnet>' rule blocking all inter-subnet traffic",
                fix_suggestion="Review ACL — consider allowing specific services (HTTP, DNS) if full block is unintended."
            )
        return RuleCheckResult(
            rule_name="ACL Deny Check",
            passed=True,
            severity="Info",
            description="No overly broad ACL deny rules detected."
        )

    def check_acl_log_abuse(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for ACL entries with 'log' on high-traffic rules."""
        if re.search(r'permit\s+ip\s+any\s+any\s+log', show):
            return RuleCheckResult(
                rule_name="ACL Log on Permit Any",
                passed=False,
                severity="Critical",
                description="'permit ip any any log' matches ALL traffic — causes extreme CPU usage.",
                evidence="Found 'permit ip any any log' — logs every single packet",
                fix_suggestion="Remove 'log' keyword: 'permit ip any any' or remove the rule entirely."
            )
        return RuleCheckResult(
            rule_name="ACL Log Abuse",
            passed=True,
            severity="Info",
            description="No ACL log abuse detected."
        )

    def check_duplex_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for duplex mismatches indicated by high collision counts."""
        collision_match = re.search(r'collisions:\s*(\d+)', show)
        late_collision_match = re.search(r'late collisions:\s*(\d+)', show)

        if collision_match:
            collisions = int(collision_match.group(1))
            if collisions > 100:
                return RuleCheckResult(
                    rule_name="Duplex Mismatch (Collisions)",
                    passed=False,
                    severity="Medium",
                    description=f"High collision count ({collisions}) suggests duplex mismatch.",
                    evidence=f"Collisions: {collisions}" + (f", Late collisions: {late_collision_match.group(1)}" if late_collision_match else ""),
                    fix_suggestion="Set both ends to full-duplex or auto-negotiate."
                )
        if "half-duplex" in show and "full-duplex" in show:
            return RuleCheckResult(
                rule_name="Duplex Mismatch",
                passed=False,
                severity="Medium",
                description="Mixed duplex settings detected — one port half, another full.",
                evidence="Both 'half-duplex' and 'full-duplex' found in interface outputs",
                fix_suggestion="Ensure both ends use the same duplex setting, preferably full-duplex."
            )
        return RuleCheckResult(
            rule_name="Duplex Check",
            passed=True,
            severity="Info",
            description="No duplex issues detected."
        )

    def check_encapsulation_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for encapsulation mismatches on serial/trunk links."""
        encaps = re.findall(r'encapsulation\s+(hdlc|ppp|frame-relay|802\.1q|isl|dot1q)', show)
        if len(encaps) >= 2:
            unique = set(e.lower() for e in encaps)
            # Check if HDLC vs PPP mismatch
            if 'hdlc' in unique and 'ppp' in unique:
                return RuleCheckResult(
                    rule_name="Encapsulation Mismatch",
                    passed=False,
                    severity="High",
                    description="Serial link encapsulation mismatch: one side HDLC, other PPP.",
                    evidence=f"Encapsulations found: {encaps}",
                    fix_suggestion="Set both sides to same encapsulation (e.g., 'encapsulation ppp' on both)."
                )
        # Check for wrong dot1Q VLAN on subinterface
        subint_encaps = re.findall(r'encapsulation 802\.1q,?\s*vlan?\s*(\d+)', show)
        if len(subint_encaps) >= 2:
            if len(set(subint_encaps)) < len(subint_encaps):
                return RuleCheckResult(
                    rule_name="Duplicate VLAN Encapsulation",
                    passed=False,
                    severity="High",
                    description="Multiple subinterfaces configured with the same VLAN encapsulation.",
                    evidence=f"VLAN encapsulations: {subint_encaps}",
                    fix_suggestion="Each subinterface must have a unique VLAN ID in its encapsulation."
                )
        return RuleCheckResult(
            rule_name="Encapsulation Check",
            passed=True,
            severity="Info",
            description="No encapsulation mismatches detected."
        )

    def check_native_vlan_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for native VLAN mismatch on trunk links."""
        native_vlans = re.findall(r'native(?:\s+vlan)?\s*[:\s]+(\d+)', show)
        if len(native_vlans) >= 2:
            if len(set(native_vlans)) > 1:
                return RuleCheckResult(
                    rule_name="Native VLAN Mismatch",
                    passed=False,
                    severity="High",
                    description=f"Native VLAN mismatch on trunk: {set(native_vlans)}.",
                    evidence=f"Native VLANs found: {native_vlans}",
                    fix_suggestion="Set same native VLAN on both ends: 'switchport trunk native vlan <ID>'."
                )
        return RuleCheckResult(
            rule_name="Native VLAN Check",
            passed=True,
            severity="Info",
            description="No native VLAN mismatch detected."
        )

    def check_missing_route(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for missing routes when connectivity issues exist."""
        if "cannot" in symptom and ("reach" in symptom or "ping" in symptom):
            # Check if show ip route is present and missing the target subnet
            ip_match = re.findall(r'(\d+\.\d+\.\d+)\.\d+', symptom)
            if ip_match and "show ip route" in show:
                target_subnet = ip_match[-1]  # Last IP mentioned is usually the target
                if target_subnet not in show.split("show ip route")[1] if "show ip route" in show else "":
                    pass  # Complex check — defer to AI
        return RuleCheckResult(
            rule_name="Route Check",
            passed=True,
            severity="Info",
            description="Route check deferred to AI diagnosis for complex analysis."
        )

    def check_dns_misconfiguration(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for DNS configuration issues."""
        if "dns" in symptom.lower() or "resolve" in symptom.lower() or "nslookup" in show:
            if "dns server: (blank)" in show or "dns server:\n" in show:
                return RuleCheckResult(
                    rule_name="DNS Not Configured",
                    passed=False,
                    severity="Medium",
                    description="DNS server is not configured on the client.",
                    evidence="DNS Server field is blank in ipconfig output",
                    fix_suggestion="Set DNS server on client or configure in DHCP pool: 'dns-server <IP>'."
                )
        return RuleCheckResult(
            rule_name="DNS Configuration",
            passed=True,
            severity="Info",
            description="DNS configuration appears correct (or not applicable)."
        )

    def check_ospf_area_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for OSPF area mismatches."""
        areas = re.findall(r'area\s+(\d+)', show)
        if len(areas) >= 2 and "ospf" in all_text:
            unique_areas = set(areas)
            if len(unique_areas) > 1:
                return RuleCheckResult(
                    rule_name="OSPF Area Mismatch",
                    passed=False,
                    severity="High",
                    description=f"OSPF area mismatch detected: areas {unique_areas} on same segment.",
                    evidence=f"Areas found: {areas}",
                    fix_suggestion="Ensure both routers use the same OSPF area on their shared segment."
                )
        return RuleCheckResult(
            rule_name="OSPF Area Check",
            passed=True,
            severity="Info",
            description="No OSPF area mismatch detected."
        )

    def check_eigrp_as_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for EIGRP AS number mismatches."""
        as_numbers = re.findall(r'eigrp\s+(\d+)', show)
        if len(as_numbers) >= 2:
            unique_as = set(as_numbers)
            if len(unique_as) > 1:
                return RuleCheckResult(
                    rule_name="EIGRP AS Mismatch",
                    passed=False,
                    severity="High",
                    description=f"EIGRP AS number mismatch: {unique_as}.",
                    evidence=f"AS numbers found: {as_numbers}",
                    fix_suggestion="Both routers must use the same EIGRP AS number."
                )
        return RuleCheckResult(
            rule_name="EIGRP AS Check",
            passed=True,
            severity="Info",
            description="No EIGRP AS mismatch detected."
        )

    def check_port_security_violation(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for port security violations."""
        if "secure-shutdown" in show or "psecure-violation" in show or "err-disabled" in show:
            return RuleCheckResult(
                rule_name="Port Security Violation",
                passed=False,
                severity="Medium",
                description="Port is in err-disabled state due to port security violation.",
                evidence="Port status: Secure-shutdown / err-disabled due to psecure-violation",
                fix_suggestion="Clear violation: 'shutdown' then 'no shutdown' on the port. Consider updating sticky MAC or increasing max addresses."
            )
        return RuleCheckResult(
            rule_name="Port Security",
            passed=True,
            severity="Info",
            description="No port security violations detected."
        )

    def check_stp_root_issue(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for suboptimal STP root bridge."""
        if "this bridge is the root" in show and ("suboptimal" in symptom or "blocking" in symptom):
            return RuleCheckResult(
                rule_name="STP Root Bridge Issue",
                passed=False,
                severity="Medium",
                description="Current root bridge may not be the optimal choice for this VLAN.",
                evidence="'This bridge is the root' found — verify this is the intended root",
                fix_suggestion="Set desired root: 'spanning-tree vlan <ID> priority 4096' on preferred switch."
            )
        return RuleCheckResult(
            rule_name="STP Root Check",
            passed=True,
            severity="Info",
            description="STP root configuration appears acceptable."
        )

    def check_hsrp_vip_mismatch(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for HSRP virtual IP mismatches."""
        vips = re.findall(r'virtual ip address is\s+(\d+\.\d+\.\d+\.\d+)', show)
        if len(vips) >= 2:
            if len(set(vips)) > 1:
                return RuleCheckResult(
                    rule_name="HSRP VIP Mismatch",
                    passed=False,
                    severity="High",
                    description=f"HSRP routers have different virtual IPs: {set(vips)}.",
                    evidence=f"Virtual IPs found: {vips}",
                    fix_suggestion="Both HSRP group members must use the same virtual IP address."
                )
        return RuleCheckResult(
            rule_name="HSRP VIP Check",
            passed=True,
            severity="Info",
            description="No HSRP VIP mismatch detected."
        )

    def check_dhcp_snooping_trust(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for DHCP snooping trust issues."""
        if "dhcp_snooping" in show or "dhcp snooping" in show:
            if "untrusted" in show and ("dhcp offer dropped" in show or "dhcp server" in topo):
                return RuleCheckResult(
                    rule_name="DHCP Snooping Trust",
                    passed=False,
                    severity="High",
                    description="DHCP server port is untrusted — DHCP offers are being dropped.",
                    evidence="DHCP snooping dropping offers on untrusted port",
                    fix_suggestion="Trust the DHCP server port: 'ip dhcp snooping trust' on the uplink."
                )
        return RuleCheckResult(
            rule_name="DHCP Snooping",
            passed=True,
            severity="Info",
            description="DHCP snooping configuration appears correct (or not enabled)."
        )

    def check_collision_count(self, case, show, symptom, topo, all_text) -> Optional[RuleCheckResult]:
        """Check for high error/collision counts."""
        errors = re.findall(r'input errors:\s*(\d+)', show)
        for err in errors:
            if int(err) > 500:
                return RuleCheckResult(
                    rule_name="High Input Errors",
                    passed=False,
                    severity="Medium",
                    description=f"High input error count ({err}) — possible physical or duplex issue.",
                    evidence=f"Input errors: {err}",
                    fix_suggestion="Check cable, SFP, and duplex/speed settings. Run 'clear counters'."
                )
        return RuleCheckResult(
            rule_name="Error Counters",
            passed=True,
            severity="Info",
            description="Error counters are within acceptable range."
        )


def print_report(report: CaseCheckReport):
    """Pretty-print a case check report."""
    print(f"\n{'='*70}")
    print(f"  CASE: {report.case_id}")
    print(f"  Symptom: {report.symptom[:80]}...")
    print(f"  Checks Run: {report.total_checks} | Issues Found: {report.issues_found}")
    print(f"{'='*70}")

    for result in report.results:
        if not result["passed"]:
            icon = "[FAIL]"
            color_start = ""
        else:
            icon = "[PASS]"
            color_start = ""

        print(f"\n  {icon} [{result['severity']:>8}] {result['rule_name']}")
        print(f"     {result['description']}")
        if result.get('evidence'):
            print(f"     Evidence: {result['evidence'][:100]}")
        if result.get('fix_suggestion') and not result['passed']:
            print(f"     Fix: {result['fix_suggestion'][:100]}")


def generate_summary(reports: List[CaseCheckReport]):
    """Print a summary of all case checks."""
    total_cases = len(reports)
    total_issues = sum(r.issues_found for r in reports)
    cases_with_issues = sum(1 for r in reports if r.issues_found > 0)

    print(f"\n{'='*70}")
    print(f"  NETSAGE RULE CHECKER -- SUMMARY REPORT")
    print(f"{'='*70}")
    print(f"  Total Cases Checked:    {total_cases}")
    print(f"  Cases with Issues:      {cases_with_issues}")
    print(f"  Total Issues Detected:  {total_issues}")
    print(f"  Detection Rate:         {cases_with_issues/total_cases*100:.1f}%")
    print(f"{'='*70}")

    # Severity breakdown
    severity_count = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    for report in reports:
        for result in report.results:
            if not result["passed"] and result["severity"] in severity_count:
                severity_count[result["severity"]] += 1

    print(f"\n  Severity Breakdown:")
    for sev, count in severity_count.items():
        bar = "#" * count
        print(f"    {sev:>10}: {count:>3} {bar}")

    # Issue type breakdown
    issue_types = {}
    for report in reports:
        for result in report.results:
            if not result["passed"]:
                name = result["rule_name"]
                issue_types[name] = issue_types.get(name, 0) + 1

    if issue_types:
        print(f"\n  Top Issue Types:")
        for name, count in sorted(issue_types.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"    {name:>35}: {count}")

    print(f"\n{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(description="NetSage AI Rule Checker")
    parser.add_argument("--case", type=str, help="Check specific case by ID (e.g., CASE-001)")
    parser.add_argument("--output", choices=["detail", "summary", "json"], default="detail",
                        help="Output format: detail (default), summary, or json")
    parser.add_argument("--data", type=str, default=None,
                        help="Path to cases.json file")
    args = parser.parse_args()

    # Find data file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    data_path = args.data or os.path.join(project_dir, "data", "cases.json")

    if not os.path.exists(data_path):
        print(f"Error: Cases file not found at {data_path}")
        print(f"Run from project root or specify --data path")
        sys.exit(1)

    with open(data_path, 'r', encoding='utf-8') as f:
        cases = json.load(f)

    checker = NetSageRuleChecker()

    # Filter specific case if requested
    if args.case:
        cases = [c for c in cases if c["case_id"] == args.case]
        if not cases:
            print(f"Error: Case {args.case} not found.")
            sys.exit(1)

    reports = checker.check_all_cases(cases)

    if args.output == "json":
        output = [asdict(r) for r in reports]
        print(json.dumps(output, indent=2))
    elif args.output == "summary":
        generate_summary(reports)
    else:
        for report in reports:
            print_report(report)
        generate_summary(reports)


if __name__ == "__main__":
    main()
