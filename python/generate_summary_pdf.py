"""
NetSage AI - Individual Summary Document PDF Generator
Generates a clean, professional PDF summary document.
"""

from fpdf import FPDF


class SummaryPDF(FPDF):
    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        pass

    def footer(self):
        pass

    def section_title(self, num, title):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(20, 20, 50)
        self.ln(4)
        self.cell(0, 8, f'{num}. {title}', new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(0, 0, 0)
        self.set_line_width(0.6)
        self.line(10, self.get_y(), 80, self.get_y())
        self.set_line_width(0.2)
        self.ln(4)

    def sub_title(self, title):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(40, 40, 80)
        self.ln(2)
        self.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def bullet_point(self, text, indent=15):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(30, 30, 30)
        self.set_x(10 + indent)
        self.cell(5, 5.5, '-  ', new_x="END")
        w = self.w - self.get_x() - 10  # available width
        self.multi_cell(w, 5.5, text)

    def table_header(self, cols, widths):
        self.set_font('Helvetica', 'B', 9)
        self.set_fill_color(35, 35, 60)
        self.set_text_color(255, 255, 255)
        for i, col in enumerate(cols):
            self.cell(widths[i], 7, col, border=1, fill=True, align='C')
        self.ln()

    def table_row(self, cols, widths, fill=False):
        self.set_font('Helvetica', '', 9)
        self.set_text_color(30, 30, 30)
        if fill:
            self.set_fill_color(240, 243, 248)
        else:
            self.set_fill_color(255, 255, 255)
        for i, col in enumerate(cols):
            align = 'L' if i == len(cols) - 1 or len(col) > 15 else 'C'
            self.cell(widths[i], 6.5, col, border=1, fill=True, align=align)
        self.ln()


def build_pdf():
    pdf = SummaryPDF()

    # ========== COVER PAGE ==========
    pdf.add_page()
    pdf.ln(30)

    # Title block
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(20, 20, 50)
    pdf.cell(0, 14, 'NetSage AI', align='C', new_x="LMARGIN", new_y="NEXT")

    pdf.set_font('Helvetica', '', 14)
    pdf.set_text_color(80, 80, 100)
    pdf.cell(0, 8, 'AI-Assisted Network Troubleshooting Helper', align='C', new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.8)
    pdf.line(70, pdf.get_y(), 140, pdf.get_y())
    pdf.set_line_width(0.2)
    pdf.ln(8)

    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(20, 20, 50)
    pdf.cell(0, 8, 'Individual Summary Document', align='C', new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)
    pdf.set_font('Helvetica', '', 12)
    pdf.set_text_color(40, 40, 60)
    pdf.cell(0, 8, 'Cisco Virtual Internship Program 2026', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, 'Project 2: Applied AI + Network Troubleshooting', align='C', new_x="LMARGIN", new_y="NEXT")

    pdf.ln(16)

    # Student details box
    box_x = 50
    box_w = 110
    box_y = pdf.get_y()
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.4)
    pdf.rect(box_x, box_y, box_w, 50)
    pdf.set_line_width(0.2)

    pdf.ln(4)
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 7, 'Student Details', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    details = [
        ('Name', 'Darshan Bari'),
        ('PRN', '202501040436'),
        ('Branch', 'Computer Engineering'),
    ]
    for label, value in details:
        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(60, 60, 60)
        pdf.cell(80, 7, f'        {label}:', align='R')
        pdf.set_font('Helvetica', '', 10)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(0, 7, f'  {value}', new_x="LMARGIN", new_y="NEXT")

    pdf.ln(30)
    pdf.set_font('Helvetica', 'I', 9)
    pdf.set_text_color(130, 130, 130)
    pdf.cell(0, 6, 'Domain: Networking Labs   |   Safety Rule: Human Review Required', align='C', new_x="LMARGIN", new_y="NEXT")

    # ========== PAGE 2: PROJECT OVERVIEW ==========
    pdf.add_page()

    pdf.section_title('1', 'Project Overview')
    pdf.body_text(
        'NetSage AI is an AI-assisted troubleshooting assistant built for Cisco Packet Tracer lab environments. '
        'It reads network symptoms, show command outputs, and topology notes, then provides structured diagnoses '
        'including root cause analysis, OSI layer classification, evidence-based reasoning, and recommended fix steps.'
    )
    pdf.body_text(
        'The core principle of the project is Human-in-the-Loop safety: every AI diagnosis must be reviewed by '
        'a human engineer before any fix is applied to the network. This ensures accountability, prevents AI '
        'hallucinations from causing network outages, and creates a feedback loop for continuous improvement.'
    )

    pdf.section_title('2', 'Problem Statement')
    pdf.body_text(
        'Junior network engineers often know individual Cisco CLI commands but struggle to connect a symptom to '
        'the real root cause. When a PC gets an IP address but cannot reach a server, is the problem VLAN '
        'misconfiguration, a missing route, DHCP exclusion, DNS, ACL blocking, or NAT?'
    )
    pdf.body_text(
        'This project builds a troubleshooting assistant that uses symptoms, Packet Tracer notes, and '
        'show-command outputs to recommend a likely fault, the OSI layer involved, the next command to run, '
        'and an evidence-backed fix. A human reviewer must approve or correct every diagnosis.'
    )

    pdf.section_title('3', 'My Specific Contributions')
    pdf.body_text('The following sections detail my individual contributions to the NetSage AI project:')

    contributions = [
        'Designed and built the complete 35-case troubleshooting dataset (cases.json and cases.csv) covering '
        '13+ network fault categories across all OSI layers',
        'Developed the AI diagnosis engine (ai_diagnosis.py) with 26 weighted fault pattern templates, '
        'achieving 94.3% agreement with ground truth',
        'Built the deterministic rule checker (rule_checker.py) with 23 rules for automated config error detection',
        'Created the AI prompt engineering templates (diagnose_prompt.md and helper_prompts.md) with '
        '3 worked examples and 5 helper prompt formats',
        'Designed and implemented the full web dashboard (index.html, index.css, app.js) with 4 tabs: '
        'Case Browser, AI Diagnosis, Analytics, and Responsible AI Log',
        'Built 10 Cisco Packet Tracer lab files (.pkt) with intentionally embedded faults for hands-on demonstration',
        'Created step-by-step lab build guides for all 15 selected cases with topology diagrams, '
        'CLI configurations, and verification commands',
        'Documented 7 Responsible AI log entries (5 edited, 1 accepted, 1 rejected) showing genuine human oversight',
        'Wrote the complete project documentation (PROJECT_INFO.md) and this summary report',
    ]
    for c in contributions:
        pdf.bullet_point(c)
    pdf.ln(2)

    # ========== PAGE 3: ARCHITECTURE ==========
    pdf.add_page()

    pdf.section_title('4', 'Architecture and Technology Stack')

    pdf.sub_title('Project File Structure')
    files = [
        ('index.html', 'Main dashboard UI'),
        ('index.css', 'Premium dark-theme CSS styling'),
        ('app.js', 'Core application logic and AI engine'),
        ('data/cases.json', '35 troubleshooting cases (JSON)'),
        ('data/cases.csv', 'Same data in CSV format'),
        ('python/rule_checker.py', 'Deterministic config checker (23 rules)'),
        ('python/ai_diagnosis.py', 'AI diagnosis engine (pattern matching)'),
        ('prompts/diagnose_prompt.md', 'Primary AI prompt template'),
        ('prompts/helper_prompts.md', 'Follow-up and verification prompts'),
        ('logs/responsible_ai_log.json', '7 documented AI corrections'),
        ('pkt-labs/*.pkt', '10 Packet Tracer lab files'),
    ]
    widths = [70, 120]
    pdf.table_header(['File', 'Purpose'], widths)
    for i, (f, p) in enumerate(files):
        pdf.table_row([f, p], widths, fill=(i % 2 == 0))

    pdf.ln(4)
    pdf.sub_title('Technology Stack')
    stack = [
        ('Frontend', 'HTML5, CSS3, JavaScript (Vanilla)'),
        ('Styling', 'Glassmorphism dark theme, Cisco color palette'),
        ('Typography', 'Inter + JetBrains Mono (Google Fonts)'),
        ('Backend Logic', 'Python 3.8+ (standard library only)'),
        ('Data Format', 'JSON and CSV'),
        ('Lab Simulations', 'Cisco Packet Tracer (.pkt files)'),
        ('Persistence', 'Browser LocalStorage for review data'),
    ]
    widths = [50, 140]
    pdf.table_header(['Layer', 'Technology'], widths)
    for i, (l, t) in enumerate(stack):
        pdf.table_row([l, t], widths, fill=(i % 2 == 0))

    # ========== PAGE 4: CASE DATASET ==========
    pdf.add_page()

    pdf.section_title('5', 'Case Dataset -- 35 Troubleshooting Scenarios')
    pdf.body_text(
        'I designed and built a dataset of 35 real-world Packet Tracer troubleshooting cases spanning '
        '13+ network fault categories. Each case includes: symptom description, topology notes, relevant '
        'show command outputs, expected fault diagnosis, OSI layer classification, concept tag, and severity.'
    )

    pdf.sub_title('Category Distribution')
    cats = [
        ('VLAN / Trunk', '5', 'VLAN mismatch, missing trunk VLAN, native VLAN'),
        ('DHCP', '4', 'Exclusion range, helper-address, snooping, duplicate IP'),
        ('Routing (OSPF/EIGRP/BGP/Static)', '5', 'Area mismatch, AS mismatch, wrong next-hop'),
        ('NAT', '2', 'Missing inside interface, missing static NAT'),
        ('ACL', '3', 'Blocking traffic, wrong direction, log abuse'),
        ('Interface Configuration', '3', 'Admin shutdown, duplex mismatch, line protocol'),
        ('DNS', '2', 'DNS not configured, wrong DNS server'),
        ('Wireless', '2', 'AP wrong VLAN, guest isolation failure'),
        ('Security', '2', 'Port security violation, DHCP snooping trust'),
        ('Layer 2 (STP/EtherChannel/VTP)', '3', 'Wrong root, mode mismatch, password mismatch'),
        ('WAN / VPN', '2', 'Encapsulation mismatch, GRE tunnel'),
        ('FHRP / Management', '3', 'HSRP VIP, SNMP ACL, NTP access-group'),
        ('Remote Access', '1', 'SSH not enabled'),
    ]
    widths = [65, 12, 113]
    pdf.table_header(['Category', 'Count', 'Examples'], widths)
    for i, (cat, cnt, ex) in enumerate(cats):
        pdf.table_row([cat, cnt, ex], widths, fill=(i % 2 == 0))

    pdf.ln(3)
    pdf.sub_title('Severity and OSI Layer Breakdown')
    sev = [
        ('Critical', '2', '5.7%'),
        ('High', '22', '62.9%'),
        ('Medium', '8', '22.9%'),
        ('Low', '3', '8.6%'),
    ]
    widths_s = [60, 30, 30]
    pdf.table_header(['Severity', 'Count', 'Percentage'], widths_s)
    for i, row in enumerate(sev):
        pdf.table_row(list(row), widths_s, fill=(i % 2 == 0))

    # ========== PAGE 5: PKT LAB FILES ==========
    pdf.add_page()

    pdf.section_title('6', 'Packet Tracer Lab Files')
    pdf.body_text(
        'I built 10 Cisco Packet Tracer (.pkt) lab files with intentionally embedded network faults. '
        'Each lab was constructed following detailed topology guides with exact device placement, '
        'cable connections, CLI configurations, and verification commands. These labs serve as '
        'proof-of-concept demonstrations for the NetSage AI diagnosis engine.'
    )

    labs = [
        ('1', 'CASE-001', 'Inter-VLAN Routing', 'Missing SVI + VLAN not on trunk', 'High'),
        ('2', 'CASE-002', 'Interface Config', 'Router Gi0/0 admin shutdown', 'High'),
        ('3', 'CASE-003', 'DHCP', 'Exclusion range covers entire subnet', 'High'),
        ('4', 'CASE-006', 'Router-on-a-Stick', 'Wrong VLAN encapsulation', 'High'),
        ('5', 'CASE-008', 'DHCP Relay', 'Missing ip helper-address', 'High'),
        ('6', 'CASE-011', 'Trunk Config', 'Native VLAN mismatch', 'High'),
        ('7', 'CASE-013', 'WAN', 'HDLC vs PPP encapsulation mismatch', 'High'),
        ('8', 'CASE-014', 'OSPF', 'Area mismatch (Area 0 vs Area 1)', 'High'),
        ('9', 'CASE-018', 'Port Security', 'Sticky MAC violation, err-disabled', 'Medium'),
        ('10', 'CASE-024', 'ACL', 'ACL applied out instead of in', 'High'),
    ]
    widths_l = [10, 24, 36, 80, 20]
    pdf.table_header(['#', 'Case ID', 'Category', 'Intentional Fault', 'Severity'], widths_l)
    for i, row in enumerate(labs):
        pdf.table_row(list(row), widths_l, fill=(i % 2 == 0))

    pdf.ln(3)
    pdf.body_text(
        'Additionally, I created step-by-step lab build guides (Markdown files) for all 15 selected cases, '
        'and a comprehensive Packet Tracer Guide (PACKET_TRACER_GUIDE.md) covering installation, device '
        'placement, cabling, CLI configuration, testing, and saving procedures.'
    )

    # ========== PAGE 6: AI ENGINE + RULE CHECKER ==========
    pdf.add_page()

    pdf.section_title('7', 'AI Diagnosis Engine')
    pdf.body_text(
        'I developed the AI diagnosis engine (python/ai_diagnosis.py) using weighted pattern matching with '
        '26 fault pattern templates. The engine runs locally with no external API keys required. Each pattern '
        'includes keywords, weights, and scoring thresholds to produce confidence levels (high, medium, low).'
    )

    pdf.sub_title('Engine Features')
    features = [
        '26 fault pattern templates with keyword-based weighted scoring',
        'Confidence level calculation: high (score > 0.7), medium (0.4-0.7), low (< 0.4)',
        'Evidence extraction from show command output text',
        'Automatic comparison against expected ground truth answers',
        'Structured output: root cause, OSI layer, concept tag, evidence, fix steps',
    ]
    for f in features:
        pdf.bullet_point(f)

    pdf.ln(2)
    pdf.sub_title('AI Performance Results')
    results = [
        ('Total Cases Evaluated', '35'),
        ('Correct Diagnoses', '33'),
        ('Mismatches', '2'),
        ('Agreement Rate', '94.3%'),
        ('High Confidence Cases', '4'),
        ('Medium Confidence Cases', '20'),
        ('Low Confidence Cases', '11'),
    ]
    widths_r = [80, 40]
    pdf.table_header(['Metric', 'Value'], widths_r)
    for i, row in enumerate(results):
        pdf.table_row(list(row), widths_r, fill=(i % 2 == 0))

    pdf.ln(3)
    pdf.body_text(
        'Mismatched cases: CASE-006 (AI diagnosed "Trunk Configuration" instead of "Inter-VLAN Routing") '
        'and CASE-028 (AI diagnosed "ACL" instead of "Network Management/SNMP"). Both represent edge cases '
        'where multiple valid interpretations exist.'
    )

    pdf.section_title('8', 'Deterministic Rule Checker')
    pdf.body_text(
        'I built a Python-based deterministic rule checker (python/rule_checker.py) with 23 rules for '
        'automated detection of common Cisco misconfigurations. This operates as a complementary layer '
        'alongside the AI engine, catching straightforward config errors without AI interpretation.'
    )

    rules = [
        ('Interface', 'Admin shutdown, interface down, duplex mismatch, collisions'),
        ('VLAN / Trunk', 'Missing VLAN on trunk, VLAN mismatch, native VLAN mismatch'),
        ('DHCP', 'Broad exclusion range, missing helper-address, snooping trust'),
        ('NAT', 'Missing inside interface'),
        ('ACL', 'Broad deny rules, ACL log abuse'),
        ('Routing', 'OSPF area mismatch, EIGRP AS mismatch'),
        ('Security', 'Port security violation, HSRP VIP mismatch'),
        ('DNS / WAN', 'DNS not configured, encapsulation mismatch, STP root'),
    ]
    widths_ru = [45, 145]
    pdf.table_header(['Category', 'Checks Performed'], widths_ru)
    for i, row in enumerate(rules):
        pdf.table_row(list(row), widths_ru, fill=(i % 2 == 0))

    pdf.ln(2)
    pdf.body_text(
        'Rule Checker Results: 17 of 35 cases flagged, 21 total issues detected, 48.6% detection rate. '
        'The rule checker is intentionally conservative -- it catches deterministic, pattern-based errors '
        'while deferring complex multi-factor diagnosis to the AI engine.'
    )

    # ========== PAGE 7: PROMPT ENGINEERING + DASHBOARD ==========
    pdf.add_page()

    pdf.section_title('9', 'AI Prompt Engineering')
    pdf.body_text(
        'I designed two prompt template files for structured AI interaction:'
    )

    pdf.sub_title('Primary Diagnosis Prompt (diagnose_prompt.md)')
    pdf.body_text(
        'A structured prompt template that forces JSON output with the following fields: root_cause, '
        'confidence (high/medium/low), osi_layer, concept_tag, evidence array, next_command, fix_steps, '
        'severity, and alternative_causes. Includes 3 worked examples demonstrating the expected '
        'input/output format.'
    )

    pdf.sub_title('Helper Prompts (helper_prompts.md)')
    helpers = [
        'Follow-Up Diagnosis -- drill deeper when initial confidence is low',
        'Severity Assessment -- evaluate business impact of the detected fault',
        'Verification -- confirm that the applied fix was effective',
        'Multi-Fault Correlation -- detect compound failures with multiple root causes',
        'Learning Summary -- generate study notes for junior engineers',
    ]
    for h in helpers:
        pdf.bullet_point(h)

    pdf.ln(2)
    pdf.section_title('10', 'Web Dashboard')
    pdf.body_text(
        'I designed and implemented a premium dark-themed web dashboard with 4 functional tabs:'
    )

    tabs = [
        ('Case Browser', 'Search, filter by OSI layer/severity/concept/review status. '
         'Grid view of all 35 cases with severity badges and review indicators.'),
        ('AI Diagnosis', 'Select any case to view: symptom, topology, show output, AI diagnosis '
         '(root cause, confidence, evidence, next command, fix steps), rule checker results, '
         'expected fault comparison, and human review panel.'),
        ('Analytics', 'Summary metrics, issue type distribution chart, severity distribution, '
         'OSI layer distribution, and AI vs Human agreement rate.'),
        ('Responsible AI Log', 'All corrected AI cases with side-by-side AI vs. human diagnosis '
         'comparison. Export functionality for audit purposes.'),
    ]
    widths_t = [35, 155]
    pdf.table_header(['Tab', 'Features'], widths_t)
    for i, row in enumerate(tabs):
        pdf.table_row(list(row), widths_t, fill=(i % 2 == 0))

    pdf.ln(2)
    pdf.sub_title('Design Features')
    design = [
        'Glassmorphism dark theme with Cisco-inspired color palette',
        'Google Fonts integration (Inter for UI, JetBrains Mono for code)',
        'Micro-animations and hover effects for enhanced user experience',
        'Fully responsive layout (mobile-friendly)',
        'LocalStorage persistence for human review data (no backend required)',
    ]
    for d in design:
        pdf.bullet_point(d)

    # ========== PAGE 8: RESPONSIBLE AI + RESULTS ==========
    pdf.add_page()

    pdf.section_title('11', 'Responsible AI and Human-in-the-Loop')
    pdf.body_text(
        'NetSage AI enforces a strict Human-in-the-Loop policy: every AI diagnosis must be reviewed by '
        'a human engineer before any fix is applied to the network. I documented 7 AI review cases in '
        'the Responsible AI Log (logs/responsible_ai_log.json) to demonstrate genuine human oversight.'
    )

    reviews = [
        ('CASE-003', 'Edited', 'AI missed that exclusion range covered the entire subnet'),
        ('CASE-006', 'Edited', 'AI identified trunk issue but missed VLAN encapsulation error'),
        ('CASE-011', 'Edited', 'AI flagged VLAN issue but did not specify native VLAN mismatch'),
        ('CASE-014', 'Accepted', 'AI correctly identified OSPF area mismatch'),
        ('CASE-020', 'Edited', 'AI flagged duplex but did not highlight collision count'),
        ('CASE-025', 'Rejected', 'AI misdiagnosed IPv6 subnet mismatch as ACL issue'),
        ('CASE-028', 'Edited', 'AI found ACL issue but missed SNMP community string mismatch'),
    ]
    widths_rv = [22, 18, 150]
    pdf.table_header(['Case', 'Action', 'Reason for Correction'], widths_rv)
    for i, row in enumerate(reviews):
        pdf.table_row(list(row), widths_rv, fill=(i % 2 == 0))

    pdf.ln(2)
    pdf.body_text(
        'Summary: 5 Edited (AI partially correct but needed refinement), 1 Accepted (AI fully correct), '
        '1 Rejected (AI fundamentally wrong). This demonstrates that the human review process adds genuine '
        'value and catches errors that pure AI would propagate.'
    )

    pdf.section_title('12', 'Results and Evaluation')
    evals = [
        ('Case Coverage', '>= 30 cases, multiple fault types', '35 cases, 13+ categories', 'PASS'),
        ('Evidence Use', 'AI references show-command evidence', 'Evidence extraction implemented', 'PASS'),
        ('Human Oversight', 'Accepted/edited/rejected log', 'Full review workflow + 7 entries', 'PASS'),
        ('Deterministic Checks', 'Python checker catches config errors', '23 rules, 48.6% detection', 'PASS'),
        ('Responsible AI', '>= 5 corrected AI cases', '7 entries documented', 'PASS'),
        ('AI Accuracy', 'Reasonable agreement rate', '94.3% (33/35 match)', 'PASS'),
        ('Lab Files', 'Packet Tracer demonstrations', '10 .pkt files built', 'PASS'),
    ]
    widths_e = [35, 50, 55, 15]
    pdf.table_header(['Criteria', 'Requirement', 'Result', 'Status'], widths_e)
    for i, row in enumerate(evals):
        pdf.table_row(list(row), widths_e, fill=(i % 2 == 0))

    # ========== PAGE 9: DELIVERABLES + HOW TO RUN ==========
    pdf.add_page()

    pdf.section_title('13', 'Deliverables Checklist')
    deliverables = [
        ('Case Dataset (JSON + CSV)', 'data/cases.json, data/cases.csv', 'Complete'),
        ('AI Prompt Templates', 'prompts/diagnose_prompt.md, helper_prompts.md', 'Complete'),
        ('Python Rule Checker', 'python/rule_checker.py (23 rules)', 'Complete'),
        ('AI Diagnosis Engine', 'python/ai_diagnosis.py', 'Complete'),
        ('Web Dashboard', 'index.html, index.css, app.js', 'Complete'),
        ('Responsible AI Log', 'logs/responsible_ai_log.json (7 entries)', 'Complete'),
        ('Packet Tracer Labs', 'pkt-labs/*.pkt (10 files)', 'Complete'),
        ('Project Documentation', 'PROJECT_INFO.md + Summary PDF', 'Complete'),
    ]
    widths_d = [55, 85, 25]
    pdf.table_header(['Deliverable', 'File(s)', 'Status'], widths_d)
    for i, row in enumerate(deliverables):
        pdf.table_row(list(row), widths_d, fill=(i % 2 == 0))

    pdf.ln(4)
    pdf.section_title('14', 'How to Run')

    pdf.sub_title('Web Dashboard')
    pdf.body_text('Option 1: Open index.html directly in any modern web browser (Chrome, Firefox, Edge).')
    pdf.body_text('Option 2: Start a local HTTP server:')
    pdf.set_font('Courier', '', 9)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(15, 5, '')
    pdf.cell(0, 5, 'python -m http.server 8000', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(15, 5, '')
    pdf.cell(0, 5, 'Then navigate to http://localhost:8000', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.sub_title('Python Scripts')
    pdf.set_font('Courier', '', 9)
    pdf.set_text_color(30, 30, 30)
    cmds = [
        'python python/rule_checker.py --output summary     # Rule Checker',
        'python python/ai_diagnosis.py --compare            # AI Diagnosis',
        'python python/generate_csv.py                      # Generate CSV',
    ]
    for cmd in cmds:
        pdf.cell(15, 5, '')
        pdf.cell(0, 5, cmd, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(3)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(30, 30, 30)
    pdf.body_text('Requirements: Python 3.8+ (standard library only, no external packages needed).')

    pdf.ln(12)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)
    pdf.set_font('Helvetica', 'I', 9)
    pdf.set_text_color(130, 130, 130)
    pdf.cell(0, 5, 'NetSage AI -- AI-Assisted Network Troubleshooting Helper', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, 'Cisco Virtual Internship Program 2026', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, 'Darshan Bari | PRN: 202501040436 | Computer Engineering', align='C', new_x="LMARGIN", new_y="NEXT")

    # Save
    output_path = r'c:\Users\ASUS\OneDrive\Desktop\NetSage-AI-Cisco-VIP-2026\NetSage_AI_Summary_Document.pdf'
    pdf.output(output_path)
    print(f'PDF generated successfully: {output_path}')


if __name__ == '__main__':
    build_pdf()
