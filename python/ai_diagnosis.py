#!/usr/bin/env python3
"""
NetSage AI — AI Diagnosis Engine (Local Simulation)
====================================================
A local AI diagnosis engine that uses keyword matching, pattern analysis,
and weighted scoring to simulate AI-quality network fault diagnosis.

No external API keys required — runs entirely offline.

Usage:
    python ai_diagnosis.py                     # Diagnose all cases
    python ai_diagnosis.py --case CASE-001     # Diagnose specific case
    python ai_diagnosis.py --compare           # Compare AI vs. expected answers
"""

import json
import re
import os
import sys
import argparse
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict


# ─── KNOWLEDGE BASE ─────────────────────────────────────────────

FAULT_PATTERNS = {
    "interface_down": {
        "keywords": ["administratively down", "line protocol is down", "err-disabled", "is down"],
        "weight": 0.9,
        "root_cause_template": "Interface is {state} — {reason}.",
        "osi_layer": "Layer 1",
        "concept": "Interface Configuration",
        "confidence": "high",
        "next_command": "show interfaces status",
        "fix_template": [
            "Enter interface configuration mode",
            "Run 'no shutdown' to bring the interface up",
            "Verify with 'show ip interface brief'"
        ]
    },
    "vlan_trunk_missing": {
        "keywords": ["allowed vlans", "not allowed", "trunk"],
        "patterns": [r"allowed vlans?:\s*[\d,]+"],
        "weight": 0.85,
        "root_cause_template": "VLAN not allowed on trunk link, preventing inter-VLAN communication.",
        "osi_layer": "Layer 2",
        "concept": "Trunk Configuration",
        "confidence": "high",
        "next_command": "show interfaces trunk",
        "fix_template": [
            "Add missing VLAN to trunk: 'switchport trunk allowed vlan add <VLAN-ID>'",
            "Verify with 'show interfaces trunk'"
        ]
    },
    "vlan_mismatch": {
        "keywords": ["access vlan", "wrong vlan", "different vlan"],
        "weight": 0.8,
        "root_cause_template": "Port assigned to wrong VLAN — traffic is being segmented incorrectly.",
        "osi_layer": "Layer 2",
        "concept": "VLAN",
        "confidence": "high",
        "next_command": "show vlan brief",
        "fix_template": [
            "Change port VLAN assignment: 'switchport access vlan <correct-VLAN>'",
            "Verify with 'show vlan brief'"
        ]
    },
    "dhcp_exclusion": {
        "keywords": ["excluded-address", "dhcp", "no addresses"],
        "patterns": [r"excluded-address\s+\S+\s+\S+"],
        "weight": 0.9,
        "root_cause_template": "DHCP excluded-address range is too broad — no addresses available for clients.",
        "osi_layer": "Layer 7",
        "concept": "DHCP",
        "confidence": "high",
        "next_command": "show ip dhcp pool",
        "fix_template": [
            "Remove broad exclusion range",
            "Add narrower exclusion for gateway/servers only",
            "Verify clients can obtain addresses"
        ]
    },
    "dhcp_helper_missing": {
        "keywords": ["169.254", "apipa", "helper-address", "dhcp relay"],
        "weight": 0.85,
        "root_cause_template": "Missing 'ip helper-address' — DHCP broadcasts not being relayed across subnets.",
        "osi_layer": "Layer 7",
        "concept": "DHCP",
        "confidence": "high",
        "next_command": "show ip helper-address",
        "fix_template": [
            "Add 'ip helper-address <DHCP-server-IP>' on gateway interface",
            "Verify DHCP lease with 'show ip dhcp binding'"
        ]
    },
    "dns_missing": {
        "keywords": ["dns", "nslookup", "resolve", "dns server: (blank)"],
        "weight": 0.8,
        "root_cause_template": "DNS server not configured — host can reach IPs but cannot resolve domain names.",
        "osi_layer": "Layer 7",
        "concept": "DNS",
        "confidence": "high",
        "next_command": "ipconfig /all",
        "fix_template": [
            "Configure DNS server on client or in DHCP pool",
            "Verify with 'nslookup <hostname>'"
        ]
    },
    "nat_misconfiguration": {
        "keywords": ["ip nat", "nat inside", "nat outside", "nat translations"],
        "patterns": [r"inside interfaces:\s*\n", r"nat outside source"],
        "weight": 0.85,
        "root_cause_template": "NAT misconfiguration — inside interface not defined or NAT direction is reversed.",
        "osi_layer": "Layer 3",
        "concept": "NAT",
        "confidence": "high",
        "next_command": "show ip nat statistics",
        "fix_template": [
            "Mark internal interface with 'ip nat inside'",
            "Fix NAT rule direction if needed",
            "Verify with 'show ip nat translations'"
        ]
    },
    "acl_blocking": {
        "keywords": ["access-list", "deny", "access-group", "acl"],
        "weight": 0.75,
        "root_cause_template": "ACL is blocking legitimate traffic between subnets.",
        "osi_layer": "Layer 4",
        "concept": "ACL",
        "confidence": "medium",
        "next_command": "show access-lists",
        "fix_template": [
            "Review ACL rules and identify deny entries blocking desired traffic",
            "Add permit entries before implicit deny or remove unnecessary deny rules",
            "Verify ACL direction (in/out) is correct on the interface"
        ]
    },
    "acl_direction_wrong": {
        "keywords": ["access-group", "out", "in", "wrong direction"],
        "weight": 0.8,
        "root_cause_template": "ACL applied in wrong direction on interface.",
        "osi_layer": "Layer 4",
        "concept": "ACL",
        "confidence": "medium",
        "next_command": "show run interface <interface>",
        "fix_template": [
            "Remove ACL from wrong direction",
            "Re-apply ACL in correct direction (in/out)",
            "Verify with 'show ip interface <intf>'"
        ]
    },
    "routing_protocol_mismatch": {
        "keywords": ["ospf", "eigrp", "area", "as number", "autonomous system"],
        "weight": 0.85,
        "root_cause_template": "Routing protocol parameter mismatch preventing neighbor adjacency.",
        "osi_layer": "Layer 3",
        "concept": "Routing",
        "confidence": "high",
        "next_command": "show ip protocols",
        "fix_template": [
            "Verify matching parameters on both routers (area, AS, timers)",
            "Correct the mismatched parameter",
            "Verify adjacency with 'show ip ospf neighbor' or 'show ip eigrp neighbors'"
        ]
    },
    "static_route_wrong_nexthop": {
        "keywords": ["ip route", "static", "next-hop", "via"],
        "weight": 0.8,
        "root_cause_template": "Static route points to incorrect or unreachable next-hop address.",
        "osi_layer": "Layer 3",
        "concept": "Static Routing",
        "confidence": "high",
        "next_command": "show ip route",
        "fix_template": [
            "Remove incorrect static route",
            "Add route with correct next-hop: 'ip route <network> <mask> <correct-next-hop>'",
            "Verify with 'show ip route' and 'ping <destination>'"
        ]
    },
    "encapsulation_mismatch": {
        "keywords": ["encapsulation", "hdlc", "ppp", "frame-relay"],
        "weight": 0.85,
        "root_cause_template": "WAN link encapsulation mismatch — both sides must use the same protocol.",
        "osi_layer": "Layer 2",
        "concept": "WAN Configuration",
        "confidence": "high",
        "next_command": "show interfaces serial",
        "fix_template": [
            "Set same encapsulation on both ends",
            "Verify with 'show interfaces <serial-interface>'"
        ]
    },
    "native_vlan_mismatch": {
        "keywords": ["native vlan", "native"],
        "weight": 0.85,
        "root_cause_template": "Native VLAN mismatch on trunk link causing traffic drops.",
        "osi_layer": "Layer 2",
        "concept": "Trunk Configuration",
        "confidence": "high",
        "next_command": "show interfaces trunk",
        "fix_template": [
            "Set same native VLAN on both ends: 'switchport trunk native vlan <ID>'",
            "Verify with 'show interfaces trunk'"
        ]
    },
    "port_security": {
        "keywords": ["port-security", "secure-shutdown", "err-disabled", "psecure-violation", "sticky mac"],
        "weight": 0.85,
        "root_cause_template": "Port security violation — port shut down due to unauthorized MAC address.",
        "osi_layer": "Layer 2",
        "concept": "Port Security",
        "confidence": "high",
        "next_command": "show port-security interface <intf>",
        "fix_template": [
            "Clear the sticky MAC if needed",
            "Shutdown then 'no shutdown' the port",
            "Consider adjusting max MAC addresses or violation mode"
        ]
    },
    "stp_root": {
        "keywords": ["spanning-tree", "root", "blocking", "suboptimal"],
        "weight": 0.7,
        "root_cause_template": "Suboptimal STP root bridge causing traffic to take longer paths.",
        "osi_layer": "Layer 2",
        "concept": "STP",
        "confidence": "medium",
        "next_command": "show spanning-tree vlan <ID>",
        "fix_template": [
            "Set preferred switch as root: 'spanning-tree vlan <ID> priority 4096'",
            "Verify with 'show spanning-tree vlan <ID>'"
        ]
    },
    "hsrp_mismatch": {
        "keywords": ["standby", "hsrp", "virtual ip", "preempt"],
        "weight": 0.8,
        "root_cause_template": "HSRP virtual IP mismatch — standby router cannot take over correctly.",
        "osi_layer": "Layer 3",
        "concept": "FHRP (HSRP)",
        "confidence": "high",
        "next_command": "show standby brief",
        "fix_template": [
            "Ensure both HSRP routers share the same virtual IP address",
            "Verify with 'show standby'"
        ]
    },
    "duplex_mismatch": {
        "keywords": ["half-duplex", "collisions", "late collisions", "duplex"],
        "weight": 0.75,
        "root_cause_template": "Duplex mismatch causing collisions and degraded performance.",
        "osi_layer": "Layer 1",
        "concept": "Interface Configuration",
        "confidence": "medium",
        "next_command": "show interfaces <intf>",
        "fix_template": [
            "Set both ends to same duplex: 'duplex full'",
            "Clear counters and monitor for improvement"
        ]
    },
    "etherchannel_mismatch": {
        "keywords": ["channel-group", "etherchannel", "pagp", "lacp", "mode on", "mode desirable"],
        "weight": 0.8,
        "root_cause_template": "EtherChannel mode mismatch — both sides must use compatible modes.",
        "osi_layer": "Layer 2",
        "concept": "EtherChannel",
        "confidence": "high",
        "next_command": "show etherchannel summary",
        "fix_template": [
            "Set compatible modes (both PAgP: desirable/auto, both LACP: active/passive, or both 'on')",
            "Verify with 'show etherchannel summary'"
        ]
    },
    "dhcp_snooping": {
        "keywords": ["dhcp snooping", "untrusted", "dhcp offer dropped"],
        "weight": 0.85,
        "root_cause_template": "DHCP snooping dropping legitimate DHCP offers on untrusted port.",
        "osi_layer": "Layer 2",
        "concept": "DHCP Snooping",
        "confidence": "high",
        "next_command": "show ip dhcp snooping",
        "fix_template": [
            "Trust the DHCP server port: 'ip dhcp snooping trust'",
            "Verify with 'show ip dhcp snooping'"
        ]
    },
    "wireless_vlan": {
        "keywords": ["wireless", "wi-fi", "wifi", "access point", "ssid"],
        "weight": 0.7,
        "root_cause_template": "Wireless clients in wrong VLAN — AP port misconfigured.",
        "osi_layer": "Layer 2",
        "concept": "Wireless",
        "confidence": "medium",
        "next_command": "show vlan brief",
        "fix_template": [
            "Assign AP port to correct VLAN",
            "Verify VLAN mapping and DHCP for wireless clients"
        ]
    },
    "guest_isolation": {
        "keywords": ["guest", "isolation", "internal server", "security"],
        "weight": 0.8,
        "root_cause_template": "Guest network not isolated — no ACL preventing guest access to internal resources.",
        "osi_layer": "Layer 3",
        "concept": "Wireless Security",
        "confidence": "high",
        "next_command": "show access-lists",
        "fix_template": [
            "Create ACL to deny guest VLAN → internal VLAN traffic",
            "Apply ACL inbound on guest VLAN interface",
            "Verify isolation"
        ]
    },
    "bgp_update_source": {
        "keywords": ["bgp", "update-source", "loopback", "active state"],
        "weight": 0.8,
        "root_cause_template": "BGP session failing due to update-source misconfiguration.",
        "osi_layer": "Layer 3",
        "concept": "Routing (BGP)",
        "confidence": "high",
        "next_command": "show ip bgp summary",
        "fix_template": [
            "Remove 'update-source Loopback0' for eBGP peering",
            "Or ensure ISP peers with the loopback address",
            "Verify with 'show ip bgp summary'"
        ]
    },
    "vtp_password": {
        "keywords": ["vtp", "password", "configuration revision"],
        "weight": 0.8,
        "root_cause_template": "VTP password mismatch preventing VLAN propagation.",
        "osi_layer": "Layer 2",
        "concept": "VTP",
        "confidence": "high",
        "next_command": "show vtp status",
        "fix_template": [
            "Set same VTP password on all switches in the domain",
            "Verify with 'show vtp status'"
        ]
    },
    "duplicate_ip": {
        "keywords": ["duplicate", "conflict", "same ip", "gratuitous arp"],
        "weight": 0.85,
        "root_cause_template": "IP address conflict — two devices with the same IP causing intermittent connectivity.",
        "osi_layer": "Layer 3",
        "concept": "DHCP",
        "confidence": "high",
        "next_command": "show ip dhcp conflict",
        "fix_template": [
            "Identify and change the static IP conflicting with DHCP range",
            "Or exclude the static IP from the DHCP pool",
            "Verify with 'show ip dhcp conflict'"
        ]
    },
    "tunnel_mismatch": {
        "keywords": ["tunnel", "gre", "tunnel destination", "tunnel source"],
        "weight": 0.8,
        "root_cause_template": "GRE tunnel destination mismatch — remote endpoint IP incorrect.",
        "osi_layer": "Layer 3",
        "concept": "VPN/Tunneling",
        "confidence": "high",
        "next_command": "show interfaces tunnel",
        "fix_template": [
            "Correct tunnel destination to match remote router's actual IP",
            "Verify tunnel source can reach tunnel destination",
            "Check with 'show interfaces tunnel 0'"
        ]
    },
    "cpu_high": {
        "keywords": ["cpu utilization", "98%", "99%", "100%", "high cpu"],
        "weight": 0.8,
        "root_cause_template": "Excessive CPU usage — likely caused by logging or process storm.",
        "osi_layer": "Layer 3",
        "concept": "Performance",
        "confidence": "medium",
        "next_command": "show processes cpu sorted",
        "fix_template": [
            "Identify top CPU-consuming process",
            "Remove 'log' keyword from high-traffic ACL rules",
            "Consider rate-limiting or removing debug commands"
        ]
    }
}


@dataclass
class AIDiagnosis:
    """AI diagnosis result for a network case."""
    case_id: str
    root_cause: str
    confidence: str
    osi_layer: str
    concept_tag: str
    evidence: List[str]
    next_command: str
    fix_steps: List[str]
    severity: str
    match_score: float
    matched_pattern: str
    matches_expected: bool = False


class NetSageAIEngine:
    """
    Local AI diagnosis engine using pattern matching and weighted scoring.
    Simulates AI diagnosis without requiring external API calls.
    """

    def __init__(self):
        self.patterns = FAULT_PATTERNS

    def diagnose(self, case: Dict) -> AIDiagnosis:
        """Analyze a case and return a diagnosis."""
        show_output = case.get("show_output", "").lower()
        symptom = case.get("symptom", "").lower()
        topology = case.get("topology_note", "").lower()
        all_text = f"{symptom} {topology} {show_output}"

        # Score each pattern
        scores: List[Tuple[str, float]] = []
        for pattern_name, pattern_data in self.patterns.items():
            score = self._score_pattern(pattern_data, all_text, show_output, symptom)
            if score > 0:
                scores.append((pattern_name, score))

        scores.sort(key=lambda x: x[1], reverse=True)

        if not scores:
            return AIDiagnosis(
                case_id=case["case_id"],
                root_cause="Unable to determine root cause from available evidence.",
                confidence="low",
                osi_layer="Unknown",
                concept_tag="Unknown",
                evidence=["Insufficient pattern matches in show output"],
                next_command="show running-config",
                fix_steps=["Collect additional show command outputs", "Escalate to senior engineer"],
                severity=case.get("severity", "Medium"),
                match_score=0,
                matched_pattern="none"
            )

        best_pattern_name, best_score = scores[0]
        best_pattern = self.patterns[best_pattern_name]

        # Extract evidence from show output
        evidence = self._extract_evidence(show_output, best_pattern)

        # Determine confidence
        if best_score >= 0.7:
            confidence = "high"
        elif best_score >= 0.4:
            confidence = "medium"
        else:
            confidence = "low"

        # Build diagnosis
        diagnosis = AIDiagnosis(
            case_id=case["case_id"],
            root_cause=best_pattern["root_cause_template"],
            confidence=confidence,
            osi_layer=best_pattern["osi_layer"],
            concept_tag=best_pattern["concept"],
            evidence=evidence,
            next_command=best_pattern["next_command"],
            fix_steps=best_pattern["fix_template"],
            severity=case.get("severity", "Medium"),
            match_score=round(best_score, 3),
            matched_pattern=best_pattern_name
        )

        # Compare with expected
        expected_fault = case.get("expected_fault", "").lower()
        expected_concept = case.get("concept_tag", "").lower()
        if (best_pattern["concept"].lower() in expected_concept or
                expected_concept in best_pattern["concept"].lower() or
                any(kw in expected_fault for kw in best_pattern["keywords"][:3])):
            diagnosis.matches_expected = True

        return diagnosis

    def _score_pattern(self, pattern: Dict, all_text: str, show: str, symptom: str) -> float:
        """Score how well a pattern matches the case."""
        score = 0.0
        keyword_hits = 0

        for keyword in pattern["keywords"]:
            if keyword in all_text:
                keyword_hits += 1
                # Higher weight for keywords found in show output vs symptom
                if keyword in show:
                    score += 0.15
                elif keyword in symptom:
                    score += 0.10

        # Regex pattern matching
        if "patterns" in pattern:
            for regex_pat in pattern["patterns"]:
                if re.search(regex_pat, show):
                    score += 0.2

        # Apply weight multiplier
        if keyword_hits > 0:
            score *= pattern["weight"]
            # Bonus for multiple keyword hits
            score += min(keyword_hits * 0.05, 0.2)

        return score

    def _extract_evidence(self, show: str, pattern: Dict) -> List[str]:
        """Extract relevant evidence lines from show output."""
        evidence = []
        lines = show.split('\n')

        for keyword in pattern["keywords"]:
            for line in lines:
                if keyword in line and line.strip() and len(line.strip()) > 5:
                    clean_line = line.strip()
                    if clean_line not in evidence:
                        evidence.append(clean_line)
                    if len(evidence) >= 3:
                        break
            if len(evidence) >= 3:
                break

        if not evidence:
            evidence.append("Pattern matched based on symptom and topology analysis")

        return evidence

    def diagnose_all(self, cases: List[Dict]) -> List[AIDiagnosis]:
        """Diagnose all cases."""
        return [self.diagnose(case) for case in cases]


def print_diagnosis(diag: AIDiagnosis):
    """Pretty-print a diagnosis."""
    match_icon = "[OK]" if diag.matches_expected else "[!!]"

    print(f"\n{'-'*70}")
    print(f"  CASE: {diag.case_id}  {match_icon} {'Matches Expected' if diag.matches_expected else 'Differs from Expected'}")
    print(f"{'-'*70}")
    print(f"  Root Cause:   {diag.root_cause}")
    print(f"  Confidence:   {diag.confidence} (score: {diag.match_score})")
    print(f"  OSI Layer:    {diag.osi_layer}")
    print(f"  Concept:      {diag.concept_tag}")
    print(f"  Severity:     {diag.severity}")
    print(f"  Next Command: {diag.next_command}")
    print(f"\n  Evidence:")
    for e in diag.evidence:
        print(f"    - {e}")
    print(f"\n  Fix Steps:")
    for i, step in enumerate(diag.fix_steps, 1):
        print(f"    {i}. {step}")
    print(f"\n  Pattern: {diag.matched_pattern}")


def print_comparison_summary(diagnoses: List[AIDiagnosis]):
    """Print a comparison summary of AI vs expected answers."""
    total = len(diagnoses)
    matches = sum(1 for d in diagnoses if d.matches_expected)
    rate = matches / total * 100 if total > 0 else 0

    print(f"\n{'='*70}")
    print(f"  AI vs. EXPECTED ANSWER COMPARISON")
    print(f"{'='*70}")
    print(f"  Total Cases:      {total}")
    print(f"  Matches:          {matches}")
    print(f"  Mismatches:       {total - matches}")
    print(f"  Agreement Rate:   {rate:.1f}%")
    print(f"{'='*70}")

    if total - matches > 0:
        print(f"\n  Mismatched Cases:")
        for d in diagnoses:
            if not d.matches_expected:
                print(f"    [!!]  {d.case_id}: AI said '{d.concept_tag}', pattern: {d.matched_pattern}")

    # Confidence distribution
    conf_dist = {"high": 0, "medium": 0, "low": 0}
    for d in diagnoses:
        conf_dist[d.confidence] = conf_dist.get(d.confidence, 0) + 1

    print(f"\n  Confidence Distribution:")
    for conf, count in conf_dist.items():
        bar = "#" * count
        print(f"    {conf:>8}: {count:>3} {bar}")

    print(f"\n{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(description="NetSage AI Diagnosis Engine")
    parser.add_argument("--case", type=str, help="Diagnose specific case by ID")
    parser.add_argument("--compare", action="store_true", help="Show AI vs expected comparison")
    parser.add_argument("--output", choices=["detail", "summary", "json"], default="detail")
    parser.add_argument("--data", type=str, default=None, help="Path to cases.json file")
    args = parser.parse_args()

    # Find data file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    data_path = args.data or os.path.join(project_dir, "data", "cases.json")

    if not os.path.exists(data_path):
        print(f"Error: Cases file not found at {data_path}")
        sys.exit(1)

    with open(data_path, 'r', encoding='utf-8') as f:
        cases = json.load(f)

    engine = NetSageAIEngine()

    if args.case:
        cases = [c for c in cases if c["case_id"] == args.case]
        if not cases:
            print(f"Error: Case {args.case} not found.")
            sys.exit(1)

    diagnoses = engine.diagnose_all(cases)

    if args.output == "json":
        output = [asdict(d) for d in diagnoses]
        print(json.dumps(output, indent=2))
    else:
        for diag in diagnoses:
            print_diagnosis(diag)

    if args.compare or args.output != "json":
        print_comparison_summary(diagnoses)


if __name__ == "__main__":
    main()
