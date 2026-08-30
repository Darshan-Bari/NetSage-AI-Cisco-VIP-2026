/* ═══════════════════════════════════════════════════════════════
   NetSage AI — Core Application Logic
   AI-assisted network troubleshooting with human review
   ═══════════════════════════════════════════════════════════════ */

// ─── Global State ──────────────────────────────────────────────
let allCases = [];
let filteredCases = [];
let selectedCase = null;
let reviews = {};         // { caseId: { status, notes, date } }
let responsibleAILog = [];
let charts = {};

function getCaseFiles(caseId) {
  const fileMap = {
    "CASE-001": { md: "CASE-001_intervlan_routing.md", pkt: "CASE-001_intervlan_routing.pkt" },
    "CASE-002": { md: "CASE-002_interface_shutdown.md", pkt: "CASE-002_interface_shutdown.pkt" },
    "CASE-003": { md: "CASE-003_dhcp_exclusion.md", pkt: "CASE-003_dhcp_exclusion.pkt" },
    "CASE-005": { md: "CASE-005_nat_missing_inside.md", pkt: null },
    "CASE-006": { md: "CASE-006_ros_vlan_mismatch.md", pkt: "case-6.pkt" },
    "CASE-008": { md: "CASE-008_dhcp_helper.md", pkt: "case-8.pkt" },
    "CASE-011": { md: "CASE-011_native_vlan_mismatch.md", pkt: "case-11.pkt" },
    "CASE-013": { md: "CASE-013_encapsulation_mismatch.md", pkt: "case-13.pkt" },
    "CASE-014": { md: "CASE-014_ospf_area_mismatch.md", pkt: "case-14.pkt" },
    "CASE-018": { md: "CASE-018_port_security.md", pkt: "case-18.pkt" },
    "CASE-019": { md: "CASE-019_eigrp_as_mismatch.md", pkt: null },
    "CASE-022": { md: "CASE-022_stp_root_bridge.md", pkt: null },
    "CASE-023": { md: "CASE-023_etherchannel_mismatch.md", pkt: null },
    "CASE-024": { md: "CASE-024_acl_wrong_direction.md", pkt: "CASE-024_acl_wrong_direction.pkt" },
    "CASE-032": { md: "CASE-032_dhcp_snooping_trust.md", pkt: "CASE-032_dhcp_snooping_trust.pkt" }
  };
  return fileMap[caseId] || { md: null, pkt: null };
}



// ─── Fault Pattern Knowledge Base (JS port of Python AI engine) ──
const FAULT_PATTERNS = {
  interface_down: {
    keywords: ["administratively down", "line protocol is down", "err-disabled", "is down"],
    weight: 0.9,
    root_cause: "Interface is down or administratively shut down.",
    osi_layer: "Layer 1",
    concept: "Interface Configuration",
    next_command: "show interfaces status",
    fix_steps: [
      "Enter interface configuration mode",
      "Run 'no shutdown' to bring the interface up",
      "Verify with 'show ip interface brief'"
    ]
  },
  vlan_trunk_missing: {
    keywords: ["allowed vlans", "trunk"],
    weight: 0.85,
    root_cause: "VLAN not allowed on trunk link, preventing inter-VLAN communication.",
    osi_layer: "Layer 2",
    concept: "Trunk Configuration",
    next_command: "show interfaces trunk",
    fix_steps: [
      "Add missing VLAN to trunk: 'switchport trunk allowed vlan add <VLAN-ID>'",
      "Verify with 'show interfaces trunk'"
    ]
  },
  vlan_mismatch: {
    keywords: ["access vlan", "wrong vlan", "different vlan"],
    weight: 0.8,
    root_cause: "Port assigned to wrong VLAN — traffic is segmented incorrectly.",
    osi_layer: "Layer 2",
    concept: "VLAN",
    next_command: "show vlan brief",
    fix_steps: [
      "Correct VLAN assignment: 'switchport access vlan <correct-VLAN>'",
      "Verify with 'show vlan brief'"
    ]
  },
  dhcp_exclusion: {
    keywords: ["excluded-address", "dhcp pool", "leased addresses: 0"],
    weight: 0.9,
    root_cause: "DHCP excluded-address range covers entire subnet — no addresses available.",
    osi_layer: "Layer 7",
    concept: "DHCP",
    next_command: "show ip dhcp pool",
    fix_steps: [
      "Remove overly broad exclusion range",
      "Add narrower exclusion (e.g., gateway and servers only)",
      "Verify clients can obtain addresses"
    ]
  },
  dhcp_helper_missing: {
    keywords: ["169.254", "apipa", "helper-address"],
    weight: 0.85,
    root_cause: "Missing 'ip helper-address' — DHCP broadcasts not relayed across subnets.",
    osi_layer: "Layer 7",
    concept: "DHCP",
    next_command: "show ip helper-address",
    fix_steps: [
      "Add 'ip helper-address <DHCP-server-IP>' on gateway interface",
      "Verify DHCP lease with 'show ip dhcp binding'"
    ]
  },
  dns_missing: {
    keywords: ["dns", "nslookup", "resolve", "dns server: (blank)", "dns request timed out"],
    weight: 0.8,
    root_cause: "DNS server not configured — host cannot resolve domain names.",
    osi_layer: "Layer 7",
    concept: "DNS",
    next_command: "ipconfig /all",
    fix_steps: [
      "Configure DNS server on client or in DHCP pool: 'dns-server <IP>'",
      "Verify with 'nslookup <hostname>'"
    ]
  },
  nat_misconfiguration: {
    keywords: ["ip nat", "nat inside", "nat outside", "nat translations"],
    weight: 0.85,
    root_cause: "NAT misconfiguration — inside interface not defined or direction reversed.",
    osi_layer: "Layer 3",
    concept: "NAT",
    next_command: "show ip nat statistics",
    fix_steps: [
      "Mark internal interface: 'ip nat inside'",
      "Fix NAT rule direction if needed",
      "Verify with 'show ip nat translations'"
    ]
  },
  acl_blocking: {
    keywords: ["access-list", "deny", "access-group"],
    weight: 0.75,
    root_cause: "ACL blocking legitimate traffic between subnets.",
    osi_layer: "Layer 4",
    concept: "ACL",
    next_command: "show access-lists",
    fix_steps: [
      "Review ACL rules for deny entries",
      "Add permit entries or remove unnecessary deny rules",
      "Verify ACL direction (in/out) on interface"
    ]
  },
  acl_direction_wrong: {
    keywords: ["access-group", "out", "wrong direction"],
    weight: 0.8,
    root_cause: "ACL applied in wrong direction on interface.",
    osi_layer: "Layer 4",
    concept: "ACL",
    next_command: "show run interface",
    fix_steps: [
      "Remove ACL from wrong direction",
      "Re-apply in correct direction (in/out)",
      "Verify with 'show ip interface'"
    ]
  },
  ospf_area_mismatch: {
    keywords: ["ospf", "area", "init"],
    weight: 0.85,
    root_cause: "OSPF area mismatch preventing neighbor adjacency.",
    osi_layer: "Layer 3",
    concept: "Routing (OSPF)",
    next_command: "show ip ospf interface",
    fix_steps: [
      "Set same OSPF area on both routers' shared interface",
      "Verify with 'show ip ospf neighbor'"
    ]
  },
  eigrp_as_mismatch: {
    keywords: ["eigrp", "autonomous", "neighbors"],
    weight: 0.85,
    root_cause: "EIGRP AS number mismatch — routers cannot form neighbors.",
    osi_layer: "Layer 3",
    concept: "Routing (EIGRP)",
    next_command: "show ip eigrp neighbors",
    fix_steps: [
      "Set same EIGRP AS number on both routers",
      "Verify with 'show ip eigrp neighbors'"
    ]
  },
  static_route_wrong: {
    keywords: ["ip route", "static", "via"],
    weight: 0.8,
    root_cause: "Static route points to incorrect next-hop address.",
    osi_layer: "Layer 3",
    concept: "Static Routing",
    next_command: "show ip route",
    fix_steps: [
      "Remove incorrect static route",
      "Add correct route: 'ip route <net> <mask> <correct-next-hop>'",
      "Verify with 'show ip route' and ping test"
    ]
  },
  encapsulation_mismatch: {
    keywords: ["encapsulation", "hdlc", "ppp"],
    weight: 0.85,
    root_cause: "WAN link encapsulation mismatch — both sides must use same protocol.",
    osi_layer: "Layer 2",
    concept: "WAN Configuration",
    next_command: "show interfaces serial",
    fix_steps: [
      "Set same encapsulation on both ends",
      "Verify link comes up"
    ]
  },
  native_vlan_mismatch: {
    keywords: ["native vlan", "native"],
    weight: 0.85,
    root_cause: "Native VLAN mismatch on trunk link causing traffic issues.",
    osi_layer: "Layer 2",
    concept: "Trunk Configuration",
    next_command: "show interfaces trunk",
    fix_steps: [
      "Set same native VLAN on both ends: 'switchport trunk native vlan <ID>'",
      "Verify with 'show interfaces trunk'"
    ]
  },
  port_security: {
    keywords: ["port-security", "secure-shutdown", "err-disabled", "psecure-violation", "sticky"],
    weight: 0.85,
    root_cause: "Port security violation — port shut down due to unauthorized MAC.",
    osi_layer: "Layer 2",
    concept: "Port Security",
    next_command: "show port-security interface",
    fix_steps: [
      "Clear sticky MAC if needed",
      "Shutdown then 'no shutdown' the port",
      "Adjust max MAC addresses or violation mode"
    ]
  },
  stp_root: {
    keywords: ["spanning-tree", "root", "blocking", "this bridge is the root"],
    weight: 0.7,
    root_cause: "Wrong STP root bridge elected — suboptimal path.",
    osi_layer: "Layer 2",
    concept: "STP",
    next_command: "show spanning-tree",
    fix_steps: [
      "Set preferred switch as root: 'spanning-tree vlan <ID> priority 4096'",
      "Verify with 'show spanning-tree'"
    ]
  },
  hsrp_mismatch: {
    keywords: ["standby", "hsrp", "virtual ip"],
    weight: 0.8,
    root_cause: "HSRP virtual IP mismatch — failover cannot work correctly.",
    osi_layer: "Layer 3",
    concept: "FHRP (HSRP)",
    next_command: "show standby brief",
    fix_steps: [
      "Set same virtual IP on both HSRP group members",
      "Verify with 'show standby'"
    ]
  },
  duplex_mismatch: {
    keywords: ["half-duplex", "collisions", "late collisions", "duplex"],
    weight: 0.75,
    root_cause: "Duplex mismatch causing collisions and degraded performance.",
    osi_layer: "Layer 1",
    concept: "Interface Configuration",
    next_command: "show interfaces",
    fix_steps: [
      "Set both ends to 'duplex full'",
      "Clear counters and verify improvement"
    ]
  },
  etherchannel_mismatch: {
    keywords: ["channel-group", "etherchannel", "pagp", "lacp", "mode on", "mode desirable"],
    weight: 0.8,
    root_cause: "EtherChannel mode mismatch — incompatible negotiation modes.",
    osi_layer: "Layer 2",
    concept: "EtherChannel",
    next_command: "show etherchannel summary",
    fix_steps: [
      "Set compatible modes on both sides",
      "Verify with 'show etherchannel summary'"
    ]
  },
  dhcp_snooping: {
    keywords: ["dhcp snooping", "untrusted", "dhcp offer dropped"],
    weight: 0.85,
    root_cause: "DHCP snooping dropping offers on untrusted DHCP server port.",
    osi_layer: "Layer 2",
    concept: "DHCP Snooping",
    next_command: "show ip dhcp snooping",
    fix_steps: [
      "Trust DHCP server port: 'ip dhcp snooping trust'",
      "Verify with 'show ip dhcp snooping'"
    ]
  },
  wireless_vlan: {
    keywords: ["wireless", "wi-fi", "access point", "ssid"],
    weight: 0.7,
    root_cause: "Wireless AP port in wrong VLAN — clients can't reach correct DHCP.",
    osi_layer: "Layer 2",
    concept: "Wireless",
    next_command: "show vlan brief",
    fix_steps: [
      "Assign AP port to correct VLAN",
      "Verify DHCP and connectivity for wireless clients"
    ]
  },
  guest_isolation: {
    keywords: ["guest", "isolation", "internal server", "security"],
    weight: 0.8,
    root_cause: "Guest network not isolated — no ACL preventing access to internal resources.",
    osi_layer: "Layer 3",
    concept: "Wireless Security",
    next_command: "show access-lists",
    fix_steps: [
      "Create ACL to deny guest VLAN → internal VLAN traffic",
      "Apply ACL inbound on guest VLAN interface",
      "Verify isolation"
    ]
  },
  bgp_update_source: {
    keywords: ["bgp", "update-source", "loopback", "active"],
    weight: 0.8,
    root_cause: "BGP session failing due to update-source misconfiguration.",
    osi_layer: "Layer 3",
    concept: "Routing (BGP)",
    next_command: "show ip bgp summary",
    fix_steps: [
      "Remove 'update-source Loopback0' for eBGP",
      "Or configure ISP to peer with loopback address",
      "Verify with 'show ip bgp summary'"
    ]
  },
  vtp_password: {
    keywords: ["vtp", "password", "revision"],
    weight: 0.8,
    root_cause: "VTP password mismatch preventing VLAN propagation.",
    osi_layer: "Layer 2",
    concept: "VTP",
    next_command: "show vtp status",
    fix_steps: [
      "Set same VTP password on all domain switches",
      "Verify with 'show vtp status'"
    ]
  },
  duplicate_ip: {
    keywords: ["duplicate", "conflict", "gratuitous arp"],
    weight: 0.85,
    root_cause: "IP address conflict — two devices with the same IP.",
    osi_layer: "Layer 3",
    concept: "DHCP",
    next_command: "show ip dhcp conflict",
    fix_steps: [
      "Identify conflicting device and change its IP",
      "Exclude static IPs from DHCP pool",
      "Verify with 'show ip dhcp conflict'"
    ]
  },
  tunnel_mismatch: {
    keywords: ["tunnel", "gre", "tunnel destination", "tunnel source"],
    weight: 0.8,
    root_cause: "GRE tunnel destination mismatch — remote IP incorrect.",
    osi_layer: "Layer 3",
    concept: "VPN/Tunneling",
    next_command: "show interfaces tunnel",
    fix_steps: [
      "Correct tunnel destination to remote router's IP",
      "Verify reachability to tunnel destination",
      "Check 'show interfaces tunnel 0'"
    ]
  },
  acl_log_abuse: {
    keywords: ["permit ip any any log", "cpu utilization", "98%", "99%"],
    weight: 0.9,
    root_cause: "'permit ip any any log' causing extreme CPU usage by logging every packet.",
    osi_layer: "Layer 3",
    concept: "ACL",
    next_command: "show processes cpu sorted",
    fix_steps: [
      "Remove 'log' keyword from high-traffic ACL rules",
      "Or remove the 'permit any any' rule entirely",
      "Monitor CPU with 'show processes cpu'"
    ]
  },
  ssh_not_enabled: {
    keywords: ["ssh disabled", "transport input telnet", "crypto key"],
    weight: 0.8,
    root_cause: "SSH not enabled — missing hostname, domain, crypto keys, or transport config.",
    osi_layer: "Layer 7",
    concept: "Remote Access",
    next_command: "show ip ssh",
    fix_steps: [
      "Set hostname and domain name",
      "Generate crypto keys: 'crypto key generate rsa modulus 2048'",
      "Set VTY transport: 'transport input ssh'",
      "Verify with 'show ip ssh'"
    ]
  },
  snmp_acl: {
    keywords: ["snmp", "community", "acl"],
    weight: 0.75,
    root_cause: "SNMP ACL blocking the monitoring server or community string mismatch.",
    osi_layer: "Layer 7",
    concept: "Network Management",
    next_command: "show snmp community",
    fix_steps: [
      "Update SNMP ACL to permit monitoring server IP",
      "Update community string on trap host",
      "Verify with 'show snmp'"
    ]
  },
  ntp_acl: {
    keywords: ["ntp", "unsynchronized", "stratum 16"],
    weight: 0.75,
    root_cause: "NTP synchronization blocked by access-group ACL.",
    osi_layer: "Layer 7",
    concept: "Network Management",
    next_command: "show ntp associations",
    fix_steps: [
      "Fix NTP access-group ACL to permit NTP server",
      "Verify with 'show ntp status'"
    ]
  },
  dns_wrong_server: {
    keywords: ["dns-server", "dns server:", "not running dns"],
    weight: 0.78,
    root_cause: "DHCP pool provides wrong DNS server IP — points to device not running DNS.",
    osi_layer: "Layer 7",
    concept: "DNS",
    next_command: "show ip dhcp pool",
    fix_steps: [
      "Update DHCP pool dns-server to correct DNS server IP",
      "Force clients to renew DHCP",
      "Verify DNS resolution"
    ]
  },
  nat_static_missing: {
    keywords: ["static nat", "inbound", "web server", "nat translations"],
    weight: 0.8,
    root_cause: "Missing static NAT entry for inbound server access.",
    osi_layer: "Layer 3",
    concept: "NAT",
    next_command: "show ip nat translations",
    fix_steps: [
      "Add static NAT: 'ip nat inside source static <local-IP> <global-IP>'",
      "Verify with 'show ip nat translations'"
    ]
  }
};

// ─── Rule Checker (JS port) ───────────────────────────────────
const RULE_CHECKS = [
  {
    name: "Interface Down",
    check: (show) => /is (administratively )?down,?\s*line protocol is down|is down \(err-disabled\)/i.test(show),
    severity: "High",
    description: "Interface in down state detected",
    fix: "Check cable or run 'no shutdown'"
  },
  {
    name: "Admin Shutdown",
    check: (show) => /administratively down/i.test(show),
    severity: "High",
    description: "Interface administratively shut down",
    fix: "Run 'no shutdown' on the interface"
  },
  {
    name: "Missing VLAN on Trunk",
    check: (show, symptom) => {
      const trunkMatch = show.match(/allowed vlans?:\s*([\d,\-\s]+)/i);
      if (!trunkMatch) return false;
      const allowed = trunkMatch[1].split(',').map(v => parseInt(v.trim())).filter(v => !isNaN(v));
      const vlanIds = [];
      const vlanRegex = /^(\d+)\s+\w+\s+active/gim;
      let m;
      while ((m = vlanRegex.exec(show)) !== null) {
        const vid = parseInt(m[1]);
        if (vid !== 1) vlanIds.push(vid);
      }
      return vlanIds.some(v => !allowed.includes(v));
    },
    severity: "High",
    description: "Active VLAN not allowed on trunk link",
    fix: "Add VLAN to trunk: switchport trunk allowed vlan add <ID>"
  },
  {
    name: "DHCP Exclusion Range",
    check: (show) => {
      const m = show.match(/excluded-address\s+(\d+\.\d+\.\d+\.)(\d+)\s+(\d+\.\d+\.\d+\.)(\d+)/i);
      if (!m) return false;
      return (parseInt(m[4]) - parseInt(m[2]) + 1) >= 250;
    },
    severity: "High",
    description: "DHCP exclusion range covers nearly entire subnet",
    fix: "Narrow exclusion to gateway/server addresses only"
  },
  {
    name: "Missing DHCP Helper",
    check: (show) => /169\.254/i.test(show) && !/helper-address/i.test(show),
    severity: "High",
    description: "APIPA address detected; no DHCP helper configured",
    fix: "Add 'ip helper-address <DHCP-server>' on gateway"
  },
  {
    name: "NAT Inside Missing",
    check: (show) => /inside interfaces:\s*$/im.test(show),
    severity: "High",
    description: "NAT inside interface not defined",
    fix: "Add 'ip nat inside' to internal interface"
  },
  {
    name: "ACL Log Abuse",
    check: (show) => /permit\s+ip\s+any\s+any\s+log/i.test(show),
    severity: "Critical",
    description: "'permit ip any any log' causes extreme CPU usage",
    fix: "Remove 'log' keyword from high-traffic ACL rules"
  },
  {
    name: "Duplex Mismatch",
    check: (show) => /half-duplex/i.test(show) && /full-duplex/i.test(show),
    severity: "Medium",
    description: "Mixed duplex settings detected",
    fix: "Set both ends to full-duplex"
  },
  {
    name: "Encapsulation Mismatch",
    check: (show) => /encapsulation hdlc/i.test(show) && /encapsulation ppp/i.test(show),
    severity: "High",
    description: "Serial link encapsulation mismatch (HDLC vs PPP)",
    fix: "Set same encapsulation on both ends"
  },
  {
    name: "Native VLAN Mismatch",
    check: (show) => {
      const natives = show.match(/native(?:\s+vlan)?\s*[:\s]+(\d+)/gi);
      if (!natives || natives.length < 2) return false;
      const vals = natives.map(n => n.match(/(\d+)/)[1]);
      return new Set(vals).size > 1;
    },
    severity: "High",
    description: "Native VLAN mismatch on trunk link",
    fix: "Set same native VLAN on both ends"
  },
  {
    name: "Port Security Violation",
    check: (show) => /secure-shutdown|psecure-violation/i.test(show),
    severity: "Medium",
    description: "Port in err-disabled due to security violation",
    fix: "Clear sticky MAC; shutdown/no shutdown the port"
  },
  {
    name: "OSPF Area Mismatch",
    check: (show) => {
      const areas = show.match(/area\s+(\d+)/gi);
      if (!areas || areas.length < 2) return false;
      const vals = areas.map(a => a.match(/(\d+)/)[1]);
      return new Set(vals).size > 1 && /ospf/i.test(show);
    },
    severity: "High",
    description: "OSPF area mismatch on shared segment",
    fix: "Set same OSPF area on both routers"
  },
  {
    name: "EIGRP AS Mismatch",
    check: (show) => {
      const asNums = show.match(/eigrp\s+(\d+)/gi);
      if (!asNums || asNums.length < 2) return false;
      const vals = asNums.map(a => a.match(/(\d+)/)[1]);
      return new Set(vals).size > 1;
    },
    severity: "High",
    description: "EIGRP autonomous system number mismatch",
    fix: "Set same EIGRP AS on both routers"
  },
  {
    name: "HSRP VIP Mismatch",
    check: (show) => {
      const vips = show.match(/virtual ip address is\s+(\d+\.\d+\.\d+\.\d+)/gi);
      if (!vips || vips.length < 2) return false;
      const vals = vips.map(v => v.match(/(\d+\.\d+\.\d+\.\d+)/)[1]);
      return new Set(vals).size > 1;
    },
    severity: "High",
    description: "HSRP routers have different virtual IPs",
    fix: "Set same virtual IP on both HSRP members"
  },
  {
    name: "High Collision Count",
    check: (show) => {
      const m = show.match(/collisions:\s*(\d+)/i);
      return m && parseInt(m[1]) > 100;
    },
    severity: "Medium",
    description: "High collision count — possible duplex issue",
    fix: "Check duplex settings; run 'clear counters'"
  },
  {
    name: "DNS Not Configured",
    check: (show) => /dns server:\s*\(blank\)/i.test(show) || (/nslookup/i.test(show) && /timed out/i.test(show)),
    severity: "Medium",
    description: "DNS server not configured on client",
    fix: "Set DNS server on client or in DHCP pool"
  },
  {
    name: "DHCP Snooping Trust",
    check: (show) => /dhcp.?snooping/i.test(show) && /untrusted/i.test(show) && /dhcp offer dropped/i.test(show),
    severity: "High",
    description: "DHCP snooping dropping offers on untrusted port",
    fix: "Trust the DHCP server port: 'ip dhcp snooping trust'"
  }
];


// ═══════════════════════════════════════════════════════════════
//  INITIALIZATION
// ═══════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', async () => {
  // Load data
  await loadCases();
  await loadResponsibleAILog();
  loadReviews();

  // Setup UI
  setupTabs();
  setupSearch();
  populateConceptFilter();
  renderCases();
  updateStats();
  renderAILog();

  // Render analytics with slight delay for chart initialization
  setTimeout(() => renderAnalytics(), 300);
});


// ─── Data Loading ──────────────────────────────────────────────

async function loadCases() {
  try {
    const resp = await fetch('data/cases.json');
    allCases = await resp.json();
    filteredCases = [...allCases];
  } catch (err) {
    console.error('Failed to load cases:', err);
    showToast('Failed to load case data. Check data/cases.json', 'error');
  }
}

async function loadResponsibleAILog() {
  try {
    const resp = await fetch('logs/responsible_ai_log.json');
    responsibleAILog = await resp.json();
  } catch (err) {
    console.error('Failed to load AI log:', err);
  }
}

function loadReviews() {
  try {
    const saved = localStorage.getItem('netsage_reviews');
    if (saved) reviews = JSON.parse(saved);
  } catch (err) {
    reviews = {};
  }
}

function saveReviews() {
  localStorage.setItem('netsage_reviews', JSON.stringify(reviews));
}


// ═══════════════════════════════════════════════════════════════
//  TAB NAVIGATION
// ═══════════════════════════════════════════════════════════════

function setupTabs() {
  const tabs = document.querySelectorAll('.nav-tab');
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const tabId = tab.dataset.tab;
      
      // Update active tab
      tabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');

      // Update content
      document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
      
      const contentMap = {
        'cases': 'tabContentCases',
        'diagnosis': 'tabContentDiagnosis',
        'analytics': 'tabContentAnalytics',
        'ai-log': 'tabContentAiLog'
      };
      
      const contentEl = document.getElementById(contentMap[tabId]);
      if (contentEl) contentEl.classList.add('active');

      // Re-render analytics charts when switching to that tab
      if (tabId === 'analytics') {
        setTimeout(() => renderAnalytics(), 100);
      }
    });
  });
}


// ═══════════════════════════════════════════════════════════════
//  SEARCH & FILTER
// ═══════════════════════════════════════════════════════════════

function setupSearch() {
  document.getElementById('searchInput').addEventListener('input', filterCases);
  document.getElementById('filterLayer').addEventListener('change', filterCases);
  document.getElementById('filterSeverity').addEventListener('change', filterCases);
  document.getElementById('filterConcept').addEventListener('change', filterCases);
  document.getElementById('filterReview').addEventListener('change', filterCases);
}

function populateConceptFilter() {
  const concepts = [...new Set(allCases.map(c => c.concept_tag))].sort();
  const select = document.getElementById('filterConcept');
  concepts.forEach(concept => {
    const opt = document.createElement('option');
    opt.value = concept;
    opt.textContent = concept;
    select.appendChild(opt);
  });
}

function filterCases() {
  const search = document.getElementById('searchInput').value.toLowerCase();
  const layer = document.getElementById('filterLayer').value;
  const severity = document.getElementById('filterSeverity').value;
  const concept = document.getElementById('filterConcept').value;
  const reviewFilter = document.getElementById('filterReview').value;

  filteredCases = allCases.filter(c => {
    // Search
    if (search && !`${c.case_id} ${c.symptom} ${c.concept_tag} ${c.expected_fault}`.toLowerCase().includes(search)) {
      return false;
    }
    // Layer filter
    if (layer && c.osi_layer !== layer) return false;
    // Severity filter
    if (severity && c.severity !== severity) return false;
    // Concept filter
    if (concept && c.concept_tag !== concept) return false;
    // Review filter
    if (reviewFilter) {
      const review = reviews[c.case_id];
      const status = review ? review.status : 'Pending';
      if (status !== reviewFilter) return false;
    }
    return true;
  });

  renderCases();
}


// ═══════════════════════════════════════════════════════════════
//  CASE RENDERING
// ═══════════════════════════════════════════════════════════════

function renderCases() {
  const grid = document.getElementById('casesGrid');
  
  if (filteredCases.length === 0) {
    grid.innerHTML = `
      <div class="empty-state" style="grid-column: 1 / -1;">
        <div class="empty-icon">🔍</div>
        <h3>No Cases Found</h3>
        <p>Try adjusting your search or filters.</p>
      </div>
    `;
    return;
  }

  grid.innerHTML = filteredCases.map(c => {
    const review = reviews[c.case_id];
    const reviewStatus = review ? review.status : 'Pending';
    const severityClass = `severity-${c.severity.toLowerCase()}`;
    const isActive = selectedCase && selectedCase.case_id === c.case_id;

    return `
      <div class="case-card ${isActive ? 'active' : ''}" onclick="selectCase('${c.case_id}')">
        <div class="case-card-header">
          <span class="case-id">${c.case_id}</span>
          <div style="display:flex;gap:6px;align-items:center;">
            <span class="review-status ${reviewStatus.toLowerCase()}">${reviewStatus}</span>
            <span class="case-severity ${severityClass}">${c.severity}</span>
          </div>
        </div>
        <p class="case-symptom">${c.symptom}</p>
        <div class="case-tags" style="display:flex; justify-content:space-between; align-items:center;">
          <div>
            <span class="case-tag layer-tag">${c.osi_layer}</span>
            <span class="case-tag concept-tag">${c.concept_tag}</span>
          </div>
          <div style="display:flex; gap: 4px;">
            ${getCaseFiles(c.case_id).md ? `<a href="pkt-labs/${getCaseFiles(c.case_id).md}" target="_blank" title="View Markdown" onclick="event.stopPropagation()" style="text-decoration:none; font-size:1.1rem;">📄</a>` : ''}
            ${getCaseFiles(c.case_id).pkt ? `<a href="pkt-labs/${getCaseFiles(c.case_id).pkt}" download="${getCaseFiles(c.case_id).pkt}" title="Download Packet Tracer file" onclick="event.stopPropagation()" style="text-decoration:none; font-size:1.1rem;">💾</a>` : ''}
          </div>
        </div>
      </div>
    `;
  }).join('');

  // Update badge
  document.getElementById('casesBadge').textContent = filteredCases.length;
}


// ═══════════════════════════════════════════════════════════════
//  CASE SELECTION & DIAGNOSIS
// ═══════════════════════════════════════════════════════════════

function selectCase(caseId) {
  selectedCase = allCases.find(c => c.case_id === caseId);
  if (!selectedCase) return;

  // Switch to diagnosis tab
  document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
  document.getElementById('tabDiagnosis').classList.add('active');
  document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
  document.getElementById('tabContentDiagnosis').classList.add('active');

  // Show diagnosis view
  document.getElementById('noCaseSelected').style.display = 'none';
  document.getElementById('diagnosisActive').style.display = 'block';

  // Populate case details
  document.getElementById('diagCaseId').textContent = selectedCase.case_id;
  document.getElementById('diagSymptom').textContent = selectedCase.symptom;
  document.getElementById('diagTopology').textContent = selectedCase.topology_note;
  document.getElementById('diagShowOutput').textContent = selectedCase.show_output;
  document.getElementById('diagLayerTag').textContent = selectedCase.osi_layer;
  document.getElementById('diagConceptTag').textContent = selectedCase.concept_tag;
  document.getElementById('diagExpectedFault').textContent = selectedCase.expected_fault;

  // File links
  const filesEl = document.getElementById('diagFiles');
  filesEl.innerHTML = '';
  if (getCaseFiles(selectedCase.case_id).md) {
    const mdLink = document.createElement('a');
    mdLink.href = `pkt-labs/${getCaseFiles(selectedCase.case_id).md}`;
    mdLink.target = '_blank';
    mdLink.className = 'file-btn';
    mdLink.textContent = '📄 View .md';
    mdLink.style.cssText = 'padding: 4px 8px; border-radius: 4px; background: rgba(59, 130, 246, 0.1); color: #3b82f6; text-decoration: none; font-size: 0.8rem; font-weight: 500; border: 1px solid rgba(59, 130, 246, 0.2);';
    filesEl.appendChild(mdLink);
  }
  if (getCaseFiles(selectedCase.case_id).pkt) {
    const pktLink = document.createElement('a');
    pktLink.href = `pkt-labs/${getCaseFiles(selectedCase.case_id).pkt}`;
    pktLink.target = '_blank';
    pktLink.download = getCaseFiles(selectedCase.case_id).pkt;
    pktLink.className = 'file-btn';
    pktLink.textContent = '💾 Download .pkt';
    pktLink.style.cssText = 'padding: 4px 8px; border-radius: 4px; background: rgba(16, 185, 129, 0.1); color: #10b981; text-decoration: none; font-size: 0.8rem; font-weight: 500; border: 1px solid rgba(16, 185, 129, 0.2); margin-left: 8px;';
    filesEl.appendChild(pktLink);
  }

  // Severity
  const sevEl = document.getElementById('diagSeverity');
  sevEl.textContent = selectedCase.severity;
  sevEl.className = `case-severity severity-${selectedCase.severity.toLowerCase()}`;

  // Review status
  const review = reviews[caseId];
  const statusEl = document.getElementById('diagReviewStatus');
  if (review) {
    statusEl.textContent = review.status;
    statusEl.className = `review-status ${review.status.toLowerCase()}`;
  } else {
    statusEl.textContent = 'Pending';
    statusEl.className = 'review-status pending';
  }

  // Run AI diagnosis
  const diagnosis = runAIDiagnosis(selectedCase);
  renderAIDiagnosis(diagnosis);

  // Run rule checker
  const ruleResults = runRuleChecker(selectedCase);
  renderRuleResults(ruleResults);

  // Restore review state
  restoreReviewState(caseId);

  // Update cases grid active state
  renderCases();
}


// ─── AI Diagnosis Engine ───────────────────────────────────────

function runAIDiagnosis(caseData) {
  const showOutput = caseData.show_output.toLowerCase();
  const symptom = caseData.symptom.toLowerCase();
  const topology = (caseData.topology_note || '').toLowerCase();
  const allText = `${symptom} ${topology} ${showOutput}`;

  // Score patterns
  const scores = [];
  for (const [name, pattern] of Object.entries(FAULT_PATTERNS)) {
    let score = 0;
    let hits = 0;

    for (const kw of pattern.keywords) {
      if (allText.includes(kw)) {
        hits++;
        if (showOutput.includes(kw)) score += 0.15;
        else if (symptom.includes(kw)) score += 0.10;
      }
    }

    if (hits > 0) {
      score *= pattern.weight;
      score += Math.min(hits * 0.05, 0.2);
      scores.push({ name, score, pattern });
    }
  }

  scores.sort((a, b) => b.score - a.score);

  if (scores.length === 0) {
    return {
      root_cause: "Unable to determine root cause from available evidence.",
      confidence: "low",
      osi_layer: "Unknown",
      concept: "Unknown",
      evidence: ["Insufficient pattern matches"],
      next_command: "show running-config",
      fix_steps: ["Collect more show outputs", "Escalate to senior engineer"],
      score: 0
    };
  }

  const best = scores[0];
  const confidence = best.score >= 0.7 ? "high" : best.score >= 0.4 ? "medium" : "low";

  // Extract evidence
  const evidence = [];
  const lines = showOutput.split('\n');
  for (const kw of best.pattern.keywords) {
    for (const line of lines) {
      const trimmed = line.trim();
      if (trimmed.includes(kw) && trimmed.length > 5 && !evidence.includes(trimmed)) {
        evidence.push(trimmed);
        if (evidence.length >= 3) break;
      }
    }
    if (evidence.length >= 3) break;
  }
  if (evidence.length === 0) {
    evidence.push("Pattern matched based on symptom and topology analysis");
  }

  return {
    root_cause: best.pattern.root_cause,
    confidence,
    osi_layer: best.pattern.osi_layer,
    concept: best.pattern.concept,
    evidence,
    next_command: best.pattern.next_command,
    fix_steps: best.pattern.fix_steps,
    score: best.score.toFixed(3)
  };
}

function renderAIDiagnosis(diag) {
  document.getElementById('aiRootCause').textContent = diag.root_cause;

  // Confidence
  const confEl = document.getElementById('aiConfidence');
  confEl.className = `confidence-bar confidence-${diag.confidence}`;
  confEl.querySelector('.confidence-label').textContent = `${diag.confidence} (${diag.score})`;

  // Evidence
  const evList = document.getElementById('aiEvidence');
  evList.innerHTML = diag.evidence.map(e => `<li>${escapeHtml(e)}</li>`).join('');

  // Next command
  document.getElementById('aiNextCommand').textContent = diag.next_command;

  // Fix steps
  const fixList = document.getElementById('aiFixSteps');
  fixList.innerHTML = diag.fix_steps.map(s => `<li>${escapeHtml(s)}</li>`).join('');
}


// ─── Rule Checker ──────────────────────────────────────────────

function runRuleChecker(caseData) {
  const show = caseData.show_output;
  const symptom = caseData.symptom;
  const results = [];

  for (const rule of RULE_CHECKS) {
    try {
      const failed = rule.check(show, symptom);
      results.push({
        name: rule.name,
        passed: !failed,
        severity: rule.severity,
        description: rule.description,
        fix: rule.fix
      });
    } catch (e) {
      // Rule check error — skip
    }
  }

  return results;
}

function renderRuleResults(results) {
  const container = document.getElementById('diagRuleResults');
  const failedFirst = results.sort((a, b) => (a.passed === b.passed) ? 0 : a.passed ? 1 : -1);

  container.innerHTML = failedFirst.map(r => `
    <div class="rule-result ${r.passed ? 'pass' : 'fail'}">
      <span class="rule-icon">${r.passed ? '✅' : '❌'}</span>
      <span class="rule-name">${r.name}</span>
      <span class="rule-desc">${r.passed ? 'Passed' : r.description}</span>
      ${!r.passed ? `<span style="color: var(--cisco-blue-light); font-size: 0.75rem; font-family: var(--font-mono);">${r.fix}</span>` : ''}
    </div>
  `).join('');
}


// ═══════════════════════════════════════════════════════════════
//  HUMAN REVIEW
// ═══════════════════════════════════════════════════════════════

let currentReviewAction = null;

function setReviewAction(action) {
  currentReviewAction = action;

  // Update button active states
  document.getElementById('btnAccept').classList.toggle('active', action === 'Accepted');
  document.getElementById('btnEdit').classList.toggle('active', action === 'Edited');
  document.getElementById('btnReject').classList.toggle('active', action === 'Rejected');
}

function submitReview() {
  if (!selectedCase) return;
  if (!currentReviewAction) {
    showToast('Please select Accept, Edit, or Reject first.', 'error');
    return;
  }

  const notes = document.getElementById('reviewNotes').value;

  reviews[selectedCase.case_id] = {
    status: currentReviewAction,
    notes: notes,
    date: new Date().toISOString().split('T')[0],
    reviewer: 'Network Engineer'
  };

  saveReviews();
  updateStats();
  renderCases();

  // Update status badge
  const statusEl = document.getElementById('diagReviewStatus');
  statusEl.textContent = currentReviewAction;
  statusEl.className = `review-status ${currentReviewAction.toLowerCase()}`;

  showToast(`Case ${selectedCase.case_id} marked as ${currentReviewAction}`, 'success');

  // Re-render analytics if on that tab
  if (document.getElementById('tabContentAnalytics').classList.contains('active')) {
    renderAnalytics();
  }
}

function restoreReviewState(caseId) {
  const review = reviews[caseId];
  currentReviewAction = null;

  document.getElementById('btnAccept').classList.remove('active');
  document.getElementById('btnEdit').classList.remove('active');
  document.getElementById('btnReject').classList.remove('active');
  document.getElementById('reviewNotes').value = '';

  if (review) {
    setReviewAction(review.status);
    document.getElementById('reviewNotes').value = review.notes || '';
  }
}


// ═══════════════════════════════════════════════════════════════
//  ANALYTICS
// ═══════════════════════════════════════════════════════════════

function renderAnalytics() {
  // Update metrics
  const total = allCases.length;
  const accepted = Object.values(reviews).filter(r => r.status === 'Accepted').length;
  const edited = Object.values(reviews).filter(r => r.status === 'Edited').length;
  const rejected = Object.values(reviews).filter(r => r.status === 'Rejected').length;

  animateNumber('metricTotal', total);
  animateNumber('metricAccepted', accepted);
  animateNumber('metricEdited', edited);
  animateNumber('metricRejected', rejected);

  // Chart: Issue Types
  renderIssueTypesChart();
  renderSeverityChart();
  renderLayersChart();
  renderAgreementChart();
}

function animateNumber(elementId, target) {
  const el = document.getElementById(elementId);
  const current = parseInt(el.textContent) || 0;
  const duration = 800;
  const start = performance.now();

  function update(now) {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
    el.textContent = Math.round(current + (target - current) * eased);
    if (progress < 1) requestAnimationFrame(update);
  }
  requestAnimationFrame(update);
}

function renderIssueTypesChart() {
  const ctx = document.getElementById('chartIssueTypes');
  if (charts.issueTypes) charts.issueTypes.destroy();

  const concepts = {};
  allCases.forEach(c => {
    concepts[c.concept_tag] = (concepts[c.concept_tag] || 0) + 1;
  });

  const sorted = Object.entries(concepts).sort((a, b) => b[1] - a[1]);
  const colors = [
    '#049fd9', '#6cc04a', '#ff7300', '#cf2030', '#ffbf00',
    '#8b5cf6', '#14b8a6', '#f59e0b', '#ec4899', '#3b82f6',
    '#10b981', '#ef4444', '#6366f1', '#84cc16', '#f97316'
  ];

  charts.issueTypes = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: sorted.map(s => s[0]),
      datasets: [{
        label: 'Cases',
        data: sorted.map(s => s[1]),
        backgroundColor: sorted.map((_, i) => colors[i % colors.length] + '80'),
        borderColor: sorted.map((_, i) => colors[i % colors.length]),
        borderWidth: 1,
        borderRadius: 6,
        maxBarThickness: 40
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        x: {
          ticks: { color: '#94a3b8', font: { size: 10 }, maxRotation: 45 },
          grid: { color: 'rgba(148,163,184,0.06)' }
        },
        y: {
          beginAtZero: true,
          ticks: { color: '#94a3b8', stepSize: 1 },
          grid: { color: 'rgba(148,163,184,0.06)' }
        }
      }
    }
  });
}

function renderSeverityChart() {
  const ctx = document.getElementById('chartSeverity');
  if (charts.severity) charts.severity.destroy();

  const sevCounts = { Critical: 0, High: 0, Medium: 0, Low: 0 };
  allCases.forEach(c => { sevCounts[c.severity] = (sevCounts[c.severity] || 0) + 1; });

  charts.severity = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: Object.keys(sevCounts),
      datasets: [{
        data: Object.values(sevCounts),
        backgroundColor: [
          'rgba(207, 32, 48, 0.8)',
          'rgba(255, 115, 0, 0.8)',
          'rgba(255, 191, 0, 0.8)',
          'rgba(108, 192, 74, 0.8)'
        ],
        borderColor: [
          '#cf2030', '#ff7300', '#ffbf00', '#6cc04a'
        ],
        borderWidth: 2,
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '60%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', padding: 16, usePointStyle: true, pointStyleWidth: 10 }
        }
      }
    }
  });
}

function renderLayersChart() {
  const ctx = document.getElementById('chartLayers');
  if (charts.layers) charts.layers.destroy();

  const layerCounts = {};
  allCases.forEach(c => {
    layerCounts[c.osi_layer] = (layerCounts[c.osi_layer] || 0) + 1;
  });

  const sortedLayers = Object.entries(layerCounts).sort((a, b) => {
    const la = parseInt(a[0].replace('Layer ', ''));
    const lb = parseInt(b[0].replace('Layer ', ''));
    return la - lb;
  });

  charts.layers = new Chart(ctx, {
    type: 'polarArea',
    data: {
      labels: sortedLayers.map(s => s[0]),
      datasets: [{
        data: sortedLayers.map(s => s[1]),
        backgroundColor: [
          'rgba(4, 159, 217, 0.6)',
          'rgba(139, 92, 246, 0.6)',
          'rgba(108, 192, 74, 0.6)',
          'rgba(255, 115, 0, 0.6)',
          'rgba(20, 184, 166, 0.6)'
        ],
        borderColor: [
          '#049fd9', '#8b5cf6', '#6cc04a', '#ff7300', '#14b8a6'
        ],
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', padding: 16, usePointStyle: true, pointStyleWidth: 10 }
        }
      },
      scales: {
        r: {
          ticks: { color: '#64748b', backdropColor: 'transparent' },
          grid: { color: 'rgba(148,163,184,0.1)' }
        }
      }
    }
  });
}

function renderAgreementChart() {
  const ctx = document.getElementById('chartAgreement');
  if (charts.agreement) charts.agreement.destroy();

  const accepted = Object.values(reviews).filter(r => r.status === 'Accepted').length;
  const edited = Object.values(reviews).filter(r => r.status === 'Edited').length;
  const rejected = Object.values(reviews).filter(r => r.status === 'Rejected').length;
  const pending = allCases.length - accepted - edited - rejected;

  charts.agreement = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Accepted', 'Edited', 'Rejected', 'Pending'],
      datasets: [{
        data: [accepted, edited, rejected, pending],
        backgroundColor: [
          'rgba(108, 192, 74, 0.8)',
          'rgba(255, 191, 0, 0.8)',
          'rgba(207, 32, 48, 0.8)',
          'rgba(148, 163, 184, 0.3)'
        ],
        borderColor: [
          '#6cc04a', '#ffbf00', '#cf2030', '#64748b'
        ],
        borderWidth: 2,
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '60%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', padding: 16, usePointStyle: true, pointStyleWidth: 10 }
        }
      }
    }
  });
}


// ═══════════════════════════════════════════════════════════════
//  RESPONSIBLE AI LOG
// ═══════════════════════════════════════════════════════════════

function renderAILog() {
  const container = document.getElementById('aiLogList');

  // Combine pre-loaded log with any new rejected/edited reviews
  const logEntries = [...responsibleAILog];

  // Add user reviews that are Edited or Rejected
  for (const [caseId, review] of Object.entries(reviews)) {
    if (review.status === 'Edited' || review.status === 'Rejected') {
      // Check if this case is already in the log
      if (!logEntries.find(e => e.case_id === caseId)) {
        const caseData = allCases.find(c => c.case_id === caseId);
        if (caseData) {
          const aiDiag = runAIDiagnosis(caseData);
          logEntries.push({
            case_id: caseId,
            ai_diagnosis: {
              root_cause: aiDiag.root_cause,
              confidence: aiDiag.confidence,
              osi_layer: aiDiag.osi_layer,
              concept_tag: aiDiag.concept
            },
            human_correction: {
              root_cause: review.notes || 'See reviewer notes.',
              confidence: 'high',
              osi_layer: caseData.osi_layer,
              concept_tag: caseData.concept_tag
            },
            reason: review.notes || 'Reviewer corrected the AI diagnosis.',
            reviewer: review.reviewer || 'Network Engineer',
            review_date: review.date,
            status: review.status
          });
        }
      }
    }
  }

  // Update badge
  document.getElementById('aiLogBadge').textContent = logEntries.length;

  if (logEntries.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">🛡️</div>
        <h3>No AI Corrections Yet</h3>
        <p>Review cases and edit or reject AI diagnoses to build the responsible AI log.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = logEntries.map(entry => {
    const statusClass = (entry.status || 'Edited').toLowerCase();
    return `
      <div class="ai-log-entry">
        <div class="ai-log-header">
          <span class="ai-log-case-id">${entry.case_id}</span>
          <div style="display:flex;gap:8px;align-items:center;">
            <span class="review-status ${statusClass}">${entry.status || 'Edited'}</span>
            <span style="font-size:0.75rem;color:var(--text-tertiary);">${entry.review_date || ''}</span>
          </div>
        </div>
        <div class="ai-log-comparison">
          <div class="ai-log-col ai-col">
            <h4>🤖 AI Diagnosis</h4>
            <p>${escapeHtml(entry.ai_diagnosis.root_cause)}</p>
            <div style="margin-top:8px;">
              <span class="case-tag layer-tag" style="font-size:0.65rem;">${entry.ai_diagnosis.osi_layer}</span>
              <span class="case-tag concept-tag" style="font-size:0.65rem;margin-left:4px;">${entry.ai_diagnosis.concept_tag}</span>
            </div>
          </div>
          <div class="ai-log-col human-col">
            <h4>👤 Human Correction</h4>
            <p>${escapeHtml(entry.human_correction.root_cause)}</p>
            <div style="margin-top:8px;">
              <span class="case-tag layer-tag" style="font-size:0.65rem;">${entry.human_correction.osi_layer}</span>
              <span class="case-tag concept-tag" style="font-size:0.65rem;margin-left:4px;">${entry.human_correction.concept_tag}</span>
            </div>
          </div>
        </div>
        <div class="ai-log-reason">
          <strong>Reason for correction:</strong> ${escapeHtml(entry.reason)}
        </div>
      </div>
    `;
  }).join('');
}


// ─── Export AI Log ─────────────────────────────────────────────

function exportAILog() {
  const logData = [];
  
  // Collect all log entries
  responsibleAILog.forEach(e => logData.push(e));
  
  for (const [caseId, review] of Object.entries(reviews)) {
    if (review.status === 'Edited' || review.status === 'Rejected') {
      if (!logData.find(e => e.case_id === caseId)) {
        const caseData = allCases.find(c => c.case_id === caseId);
        if (caseData) {
          const aiDiag = runAIDiagnosis(caseData);
          logData.push({
            case_id: caseId,
            ai_diagnosis: { root_cause: aiDiag.root_cause, confidence: aiDiag.confidence },
            human_correction: { root_cause: review.notes || '', confidence: 'high' },
            reason: review.notes || '',
            reviewer: 'Network Engineer',
            review_date: review.date,
            status: review.status
          });
        }
      }
    }
  }

  const blob = new Blob([JSON.stringify(logData, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'responsible_ai_log_export.json';
  a.click();
  URL.revokeObjectURL(url);

  showToast('Responsible AI log exported successfully!', 'success');
}


// ═══════════════════════════════════════════════════════════════
//  STATS UPDATE
// ═══════════════════════════════════════════════════════════════

function updateStats() {
  document.getElementById('totalCasesCount').textContent = allCases.length;

  const reviewed = Object.keys(reviews).length;
  document.getElementById('reviewedCount').textContent = reviewed;

  const accepted = Object.values(reviews).filter(r => r.status === 'Accepted').length;
  const rate = reviewed > 0 ? Math.round((accepted / reviewed) * 100) : 0;
  document.getElementById('agreementRate').textContent = `${rate}%`;
}


// ═══════════════════════════════════════════════════════════════
//  TOAST NOTIFICATIONS
// ═══════════════════════════════════════════════════════════════

function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;

  const icons = { success: '✅', error: '❌', info: 'ℹ️' };
  toast.innerHTML = `<span>${icons[type] || 'ℹ️'}</span> ${escapeHtml(message)}`;

  container.appendChild(toast);

  setTimeout(() => {
    toast.classList.add('fade-out');
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}


// ═══════════════════════════════════════════════════════════════
//  UTILITIES
// ═══════════════════════════════════════════════════════════════

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text || '';
  return div.innerHTML;
}
