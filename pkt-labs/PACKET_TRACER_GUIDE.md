# 🛠️ Cisco Packet Tracer — Step-by-Step Guide for NetSage AI Labs

> A complete beginner-friendly walkthrough for building the 15 NetSage AI troubleshooting labs in Cisco Packet Tracer.

---

## 📥 Step 1: Install Cisco Packet Tracer

1. Go to [Cisco Networking Academy](https://www.netacad.com/)
2. Create a free account (or sign in)
3. Search for **"Packet Tracer"** in the course catalog
4. Enroll in the **"Getting Started with Cisco Packet Tracer"** course
5. Download Packet Tracer for Windows from the **Resources** tab
6. Install it → launch it → sign in with your NetAcad credentials

---

## 🖥️ Step 2: Understanding the Packet Tracer Interface

When you open Packet Tracer, you'll see this layout:

```
┌──────────────────────────────────────────────────────────┐
│  File  Edit  Options  View  Tools  Extensions  Help      │  ← Menu Bar
├──────────────────────────────────────────────────────────┤
│  [Icons: New, Open, Save, Print, Undo, Redo...]         │  ← Toolbar
├──────────────────────────────────────────────────────────┤
│                                                          │
│                                                          │
│                   WORKSPACE AREA                         │  ← Drag devices here
│              (The big white canvas)                      │
│                                                          │
│                                                          │
├──────────────────────────────────────────────────────────┤
│  [Routers] [Switches] [Hubs] [PCs] [Servers] [Cables]   │  ← Device Category Bar
│                                                          │
│  [Device icons appear here based on category selected]   │  ← Device Selection Box
└──────────────────────────────────────────────────────────┘
```

### Key Areas:
| Area | Where | What It Does |
|------|-------|-------------|
| **Device Category Bar** | Bottom-left | Choose device type (Router, Switch, PC, etc.) |
| **Device Selection Box** | Bottom-right | Pick specific model after choosing category |
| **Workspace** | Center (white area) | Where you drag, connect, and configure devices |
| **Realtime / Simulation** | Bottom-right tabs | Toggle between live mode and step-by-step packet mode |

---

## 📦 Step 3: How to Place Devices

### Adding a Router

1. Click the **Routers** icon in the Device Category Bar (looks like a cylinder with arrows)
2. In the Device Selection Box, click **2911** (most commonly used)
3. Click anywhere on the **Workspace** to place it
4. To rename it: click the router → go to **Config** tab → change **Display Name**

### Adding a Switch

1. Click the **Switches** icon (looks like a box with arrows)
2. Choose **2960-24TT** (most common Layer 2 switch) or **3560-24PS** (Layer 3)
3. Click on the Workspace to place it

### Adding a PC

1. Click the **End Devices** icon (looks like a monitor)
2. Choose **PC-PT** (PC) or **Server-PT** (Server)
3. Click on the Workspace to place it

### Adding Serial Interface Modules (for WAN labs like CASE-013)

Some routers don't have serial ports by default. To add them:

1. Click the router on the workspace
2. A window opens → look at the **Physical** tab
3. **Power off** the router (click the power button)
4. In the **Modules** panel on the left, find **HWIC-2T**
5. **Drag** the HWIC-2T module into an empty slot on the router
6. **Power on** the router again
7. Now you have `Serial0/0/0` and `Serial0/0/1` interfaces

---

## 🔌 Step 4: How to Connect Devices with Cables

1. Click the **Connections** icon in the Device Category Bar (looks like a lightning bolt)
2. Choose the correct cable type:

| Cable Type | When to Use |
|-----------|-------------|
| **Copper Straight-Through** | PC → Switch, Switch → Router |
| **Copper Crossover** | Switch → Switch, Router → Router |
| **Serial DCE** | Router → Router (serial/WAN links) |
| **Console** | PC → Router/Switch console (for initial config) |
| **Automatic** | Let Packet Tracer pick (orange lightning bolt icon) |

### Connecting:
1. Select the cable type
2. Click the **first device** → choose the port (e.g., `FastEthernet0`)
3. Click the **second device** → choose the port (e.g., `Fa0/1`)
4. A cable line appears connecting them

### Cable Colors (Link Status):
| Color | Meaning |
|-------|---------|
| 🟢 Green (both ends) | Link is up and working |
| 🟠 Orange | Link is initializing (STP, booting) |
| 🔴 Red | Link is down (interface shutdown, error) |

---

## ⌨️ Step 5: How to Configure Devices via CLI

### Opening the CLI

1. **Click** on a Router or Switch in the workspace
2. A device window opens with tabs: **Physical, Config, CLI, Desktop**
3. Click the **CLI** tab
4. You'll see a terminal prompt like: `Router>`

### Basic CLI Navigation

```
Router>                          ← User EXEC mode (limited)
Router> enable                   ← Enter Privileged EXEC
Router#                          ← Privileged EXEC mode
Router# configure terminal       ← Enter Global Config
Router(config)#                  ← Global Configuration mode
Router(config)# interface Gi0/0  ← Enter Interface Config
Router(config-if)#               ← Interface Configuration mode
Router(config-if)# end           ← Return to Privileged EXEC
Router# write memory             ← SAVE your config!
```

### Pasting Configuration from Lab Guides

> **This is the fastest way to build labs!**

1. Open the lab guide `.md` file (e.g., CASE-001)
2. Copy the CLI commands from the **Device Configuration** section
3. Click the device → **CLI** tab
4. Type `enable` and press Enter
5. **Right-click → Paste** (or Ctrl+V) the commands
6. Packet Tracer will execute them line by line
7. At the end, type `write memory` to save

### ⚠️ Important Tips for Pasting:
- Sometimes commands paste too fast — if errors appear, paste in smaller blocks
- Always start from `enable` → `configure terminal` 
- If the device asks `Continue with configuration dialog? [yes/no]:` type **no** and press Enter
- After pasting, always run `write memory` or `copy running-config startup-config`

---

## 💻 Step 6: How to Configure PCs

1. **Click** on a PC in the workspace
2. Click the **Desktop** tab
3. Click **IP Configuration**

### For Static IP:
- Select **Static** (radio button)
- Enter:
  - **IP Address:** (from the lab guide)
  - **Subnet Mask:** (from the lab guide)  
  - **Default Gateway:** (from the lab guide)
  - **DNS Server:** (if specified)

### For DHCP:
- Select **DHCP** (radio button)
- Wait a few seconds — it should get an IP (or fail if the lab has a DHCP fault)

---

## 🧪 Step 7: How to Test / Verify the Fault

### Ping from a PC

1. Click a PC → **Desktop** tab → **Command Prompt**
2. Type:
   ```
   ping 192.168.30.100
   ```
3. Check the results:
   - `Reply from ...` = Working ✅
   - `Request timed out` = Failing ❌ (expected for fault labs)

### Show Commands on Router/Switch

1. Click a Router/Switch → **CLI** tab
2. Type commands like:
   ```
   show ip route
   show vlan brief
   show interfaces trunk
   show ip interface brief
   show running-config
   show ip ospf neighbor
   show port-security interface Fa0/1
   ```

### Using Simulation Mode (Packet Tracing)

1. Click the **Simulation** tab (bottom-right of Packet Tracer)
2. Click **Add Simple PDU** (envelope icon) 
3. Click the **source device** (e.g., PC1)
4. Click the **destination device** (e.g., Server1)
5. Click **Capture/Forward** to step through the packet's journey
6. Watch where the packet gets dropped — this helps visualize the fault!

---

## 💾 Step 8: How to Save as .pkt File

1. Go to **File → Save As**
2. Navigate to your project folder:
   ```
   Desktop\NetSage-AI-Cisco-VIP-2026\pkt-labs\
   ```
3. Set the filename as specified in the lab guide, e.g.:
   ```
   CASE-001_intervlan_routing.pkt
   ```
4. File type should be **Packet Tracer Activity (*.pkt)**
5. Click **Save**

---

## 🔄 Step 9: Complete Workflow for Each Lab

Here's the exact sequence to follow for **each of the 15 labs**:

```
1. Open Packet Tracer → File → New
       ↓
2. Open the lab guide .md file (e.g., CASE-001_intervlan_routing.md)
       ↓
3. PLACE DEVICES
   - Read "Devices to Place" table
   - Drag each device from the bottom panel to the workspace
   - Rename them (click device → Config → Display Name)
       ↓
4. CONNECT CABLES
   - Read "Cable Connections" table
   - Click Connections → choose cable type → click device → port → device → port
       ↓
5. CONFIGURE ROUTERS/SWITCHES
   - Click each device → CLI tab
   - Paste the CLI config from the guide
   - Run 'write memory' after each device
       ↓
6. CONFIGURE PCs/SERVERS
   - Click PC → Desktop → IP Configuration
   - Enter IP, Mask, Gateway, DNS from the guide
       ↓
7. WAIT 30 SECONDS
   - Let STP converge, interfaces come up
   - Watch cable lights turn green
       ↓
8. VERIFY THE FAULT
   - Run the "Verification Commands" from the guide
   - Confirm the expected failure behavior
       ↓
9. SAVE
   - File → Save As → use the filename from the guide
   - Save in pkt-labs/ folder
       ↓
10. REPEAT for the next lab (File → New)
```

---

## ⏱️ Time Estimates Per Lab

| Complexity | Labs | Time Each |
|-----------|------|-----------|
| Simple (2-3 devices) | CASE-002, CASE-003, CASE-013 | ~5-8 min |
| Medium (3-4 devices) | CASE-005, CASE-006, CASE-008, CASE-011, CASE-018, CASE-024, CASE-032 | ~8-12 min |
| Complex (5+ devices) | CASE-001, CASE-014, CASE-019, CASE-022, CASE-023 | ~12-18 min |

**Total estimated time: ~2.5 to 3 hours for all 15 labs**

---

## 🔧 Troubleshooting Common Packet Tracer Issues

| Problem | Solution |
|---------|----------|
| Cable stays red after connecting | Check if interface is `shutdown` → run `no shutdown` |
| Can't find Serial ports on router | Add HWIC-2T module (see Step 3) |
| Commands won't paste | Paste smaller blocks; make sure you're in the right mode |
| PC won't get DHCP address | Wait 30 sec; try clicking DHCP off then on again |
| "% Invalid input" error | You're in the wrong CLI mode — check your prompt |
| Switch trunk not forming | Both sides need `switchport mode trunk` |
| Device window won't open | Double-click (not single-click) on the device |
| Topology too cluttered | Right-click workspace → **Auto-arrange** or drag devices apart |
| "Overlapping commands" warning | Press Enter to clear, then continue |

---

## 📋 Quick Reference: Device Category Icons

```
🔵 Routers          → 2911, 1941, 4331
🟢 Switches         → 2960 (L2), 3560 (L3)  
🟡 Hubs             → (rarely used)
🔴 End Devices      → PC-PT, Laptop-PT, Server-PT
🟠 Wireless         → AP, WLC
⚡ Connections       → Cable types
🌐 WAN Emulation    → Cloud, DSL modem
```

---

## ✅ Checklist: All 15 Labs

Use this to track your progress:

- [ ] CASE-001 — Inter-VLAN Routing (Missing SVI)
- [ ] CASE-002 — Interface Shutdown
- [ ] CASE-003 — DHCP Exclusion Range
- [ ] CASE-005 — NAT Missing Inside
- [ ] CASE-006 — Router-on-a-Stick VLAN Mismatch
- [ ] CASE-008 — DHCP Helper Address
- [ ] CASE-011 — Native VLAN Mismatch
- [ ] CASE-013 — Serial Encapsulation Mismatch
- [ ] CASE-014 — OSPF Area Mismatch
- [ ] CASE-018 — Port Security Violation
- [ ] CASE-019 — EIGRP AS Mismatch
- [ ] CASE-022 — STP Root Bridge
- [ ] CASE-023 — EtherChannel Mode Mismatch
- [ ] CASE-024 — ACL Wrong Direction
- [ ] CASE-032 — DHCP Snooping Trust

---

*Once all 15 .pkt files are built and saved, they're ready for the NetSage AI demo!*
