# NetSage AI — AI-Assisted Network Troubleshooting Helper

> **Cisco Internship Program — Project 2: Applied AI + Network Troubleshooting**

---

## 📋 Project Overview

**NetSage AI** is an AI-assisted troubleshooting assistant for Cisco Packet Tracer lab problems. It reads symptoms and `show` command output, suggests likely causes and next steps, and **always requires a human to review before accepting the fix**.

### Problem Statement

Junior network engineers often know individual commands but struggle to connect a symptom to the real root cause. When a PC gets an IP address but cannot reach a server, is the problem VLAN, routing, DHCP, DNS, ACL, or NAT?

This project builds a troubleshooting assistant for Cisco-style lab networks that uses **symptoms, Packet Tracer notes, and show-command outputs** to recommend:
- A likely fault
- The OSI layer involved
- The next command to run
- An evidence-backed fix

**A human reviewer must approve or correct every diagnosis.**

---

## 🏗️ Architecture

```
NETSAGE/
├── index.html                    # Main dashboard UI
├── index.css                     # Premium dark-theme styling
├── app.js                        # Core application logic (AI engine + UI)
│
├── data/
│   ├── cases.json                # 35 troubleshooting cases (JSON)
│   └── cases.csv                 # Same data in CSV format
│
├── prompts/
│   ├── diagnose_prompt.md        # Primary AI diagnosis prompt template
│   └── helper_prompts.md         # Follow-up, verification, severity prompts
│
├── python/
│   ├── rule_checker.py           # Deterministic rule-based config checker
│   ├── ai_diagnosis.py           # AI diagnosis engine (local simulation)
│   ├── generate_csv.py           # JSON → CSV converter
│   └── requirements.txt          # Python dependencies
│
├── logs/
│   └── responsible_ai_log.json   # 7 documented AI corrections
│
└── PROJECT_INFO.md               # This file
```

---

## 📊 Components

### 1. Case Dataset (35 Cases)

The dataset covers **35 real-world Packet Tracer troubleshooting cases** across these network fault types:

| Category | Count | Examples |
|----------|-------|---------|
| VLAN / Trunk | 5 | VLAN mismatch, missing trunk VLAN, native VLAN mismatch |
| DHCP | 4 | Exclusion range, helper-address, snooping, duplicate IP |
| Routing (OSPF/EIGRP/BGP/Static) | 5 | Area mismatch, AS mismatch, wrong next-hop, BGP update-source |
| NAT | 2 | Missing inside interface, missing static NAT |
| ACL | 3 | Blocking traffic, wrong direction, log abuse (CPU) |
| Interface Configuration | 3 | Admin shutdown, duplex mismatch, line protocol down |
| DNS | 2 | DNS not configured, wrong DNS server |
| Wireless | 2 | AP wrong VLAN, guest isolation failure |
| Security | 2 | Port security violation, DHCP snooping trust |
| Layer 2 (STP/EtherChannel/VTP) | 3 | Wrong root bridge, mode mismatch, password mismatch |
| WAN / VPN | 2 | Encapsulation mismatch, GRE tunnel destination |
| FHRP / Management | 3 | HSRP VIP mismatch, SNMP ACL, NTP access-group |
| Remote Access | 1 | SSH not enabled |

Each case includes:
- **Symptom**: Description of the problem
- **Topology Note**: Brief network topology description
- **Show Output**: Relevant `show` command outputs
- **Expected Fault**: Known correct root cause
- **OSI Layer**: Layer 1-7 classification
- **Concept Tag**: Networking concept category
- **Severity**: Critical / High / Medium / Low

### 2. AI Prompt Library

#### Primary Diagnosis Prompt (`diagnose_prompt.md`)
Structured prompt template that forces JSON output with fields:
```json
{
  "root_cause": "...",
  "confidence": "high | medium | low",
  "osi_layer": "Layer X",
  "concept_tag": "...",
  "evidence": ["..."],
  "next_command": "...",
  "fix_steps": ["..."],
  "severity": "...",
  "alternative_causes": ["..."]
}
```
Includes **3 worked examples** demonstrating the expected input/output format.

#### Helper Prompts (`helper_prompts.md`)
5 additional prompt templates:
1. **Follow-Up Diagnosis** — drill deeper when confidence is low
2. **Severity Assessment** — evaluate business impact
3. **Verification** — confirm fix was effective
4. **Multi-Fault Correlation** — detect compound failures
5. **Learning Summary** — generate study notes for junior engineers

### 3. Python Rule Checker (`rule_checker.py`)

Deterministic rule-based checker with **23 rules** for common misconfigurations:

| Rule Category | Checks |
|---------------|--------|
| Interface | Admin shutdown, interface down, duplex mismatch, high collisions |
| VLAN/Trunk | Missing VLAN on trunk, VLAN mismatch, native VLAN mismatch |
| DHCP | Broad exclusion range, missing helper-address, snooping trust |
| NAT | Missing inside interface |
| ACL | Broad deny rules, ACL log abuse |
| Routing | OSPF area mismatch, EIGRP AS mismatch |
| Security | Port security violation, HSRP VIP mismatch |
| DNS | DNS not configured |
| Encapsulation | Serial link mismatch, STP root issues |

**Usage:**
```bash
python python/rule_checker.py                    # Check all cases
python python/rule_checker.py --case CASE-001    # Check specific case
python python/rule_checker.py --output summary   # Summary report
python python/rule_checker.py --output json      # JSON output
```

### 4. AI Diagnosis Engine (`ai_diagnosis.py`)

Local AI simulation engine using **weighted pattern matching** — no external API keys required.

Features:
- 26 fault pattern templates with keyword matching
- Weighted scoring algorithm
- Confidence level calculation (high/medium/low)
- Evidence extraction from show output
- Comparison with expected correct answers

**Usage:**
```bash
python python/ai_diagnosis.py                     # Diagnose all cases
python python/ai_diagnosis.py --case CASE-001     # Diagnose specific case
python python/ai_diagnosis.py --compare           # AI vs. expected comparison
python python/ai_diagnosis.py --output json       # JSON output
```

### 5. Web Dashboard

Premium dark-themed web dashboard with 4 tabs:

| Tab | Features |
|-----|----------|
| **Case Browser** | Search, filter by OSI layer/severity/concept/review status. Grid view of all 35 cases with severity badges and review status indicators. |
| **AI Diagnosis** | Click a case to see: symptom, topology, show output, AI diagnosis (root cause, confidence, evidence, next command, fix steps), rule checker results, expected fault comparison, and human review panel. |
| **Analytics** | Summary metrics (total cases, accepted/edited/rejected counts). Charts: Issue Types distribution, Severity distribution, OSI Layer distribution, AI vs Human agreement rate. |
| **Responsible AI Log** | View all corrected AI cases with side-by-side AI vs. human comparison. Export functionality. |

**Design:**
- Glassmorphism dark theme with Cisco-inspired color palette
- Google Fonts (Inter + JetBrains Mono)
- Micro-animations and hover effects
- Fully responsive (mobile-friendly)
- LocalStorage persistence for reviews

### 6. Responsible AI Log

**7 documented cases** where AI diagnosis was reviewed:
- **5 Edited**: AI was partially correct but needed refinement
- **1 Accepted**: AI diagnosis was accurate
- **1 Rejected**: AI diagnosis was fundamentally wrong

Each entry documents:
- AI's original diagnosis
- Human reviewer's correction
- Detailed reason explaining why the correction was needed
- Review date and reviewer identity

---

## 🚀 How to Run

### Web Dashboard
Simply open `index.html` in any modern web browser. No server needed.

```bash
# Windows
start index.html

# Or use a local server for CORS compliance
python -m http.server 8000
# Then navigate to http://localhost:8000
```

### Python Scripts
```bash
# Rule Checker
python python/rule_checker.py

# AI Diagnosis
python python/ai_diagnosis.py --compare

# Generate CSV
python python/generate_csv.py
```

**Requirements:** Python 3.8+ (standard library only — no external packages needed)

---

## ✅ Evaluation Criteria

| Check | Pass Condition | Status |
|-------|---------------|--------|
| Case coverage | At least 30 cases across multiple fault types | ✅ 35 cases, 13+ categories |
| Evidence use | AI references actual show-command evidence | ✅ Evidence extraction from output |
| Human oversight | Reviewer log shows accepted/edited/rejected | ✅ Full review workflow in dashboard |
| Deterministic checks | Python checker catches basic config errors | ✅ 23 rule checks implemented |
| Responsible AI | At least 5 corrected AI cases documented | ✅ 7 entries (5 edited, 1 accepted, 1 rejected) |

---

## 📦 Deliverables Checklist

| Item | File | Status |
|------|------|--------|
| cases.csv | `data/cases.csv` | ✅ 35 cases |
| Prompt files | `prompts/diagnose_prompt.md`, `prompts/helper_prompts.md` | ✅ |
| Python checker | `python/rule_checker.py` | ✅ 23 rules |
| Dashboard | `index.html` + `index.css` + `app.js` | ✅ |
| Responsible AI log | `logs/responsible_ai_log.json` | ✅ 7 entries |
| Demo video | *(Record separately)* | ⏳ |

---

## 👥 Team

- **Course**: Cisco Internship Program
- **Project**: Project 2 — Applied AI + Network Troubleshooting
- **Domain**: Networking Labs
- **Safety Rule**: Human Review Required

---

## 📝 Example Workflow

1. **Open Dashboard** → Case Browser shows all 35 cases
2. **Select a Case** → e.g., CASE-001 (PC can't reach server in VLAN 30)
3. **View AI Diagnosis** → Root cause: "Missing SVI and route for VLAN 30"
4. **Check Rule Results** → Rule checker flags "Missing VLAN on Trunk"
5. **Compare with Expected** → Expected fault matches AI diagnosis
6. **Human Review** → Accept the diagnosis with notes
7. **Analytics** → See updated agreement rate and statistics
8. **Responsible AI Log** → View any corrected diagnoses

---

*Built with ❤️ for the Cisco Internship Program — NetSage AI © 2026*
