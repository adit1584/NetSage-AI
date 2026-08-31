# Industry Problem Statement - Summary Document
## NetSage AI: Automated Network Diagnostic Platform with Human Review

**Project Title**: Project 2 | Applied AI + Network Troubleshooting  
**System Name**: NetSage AI  
**Domain**: Cisco Lab Networks (Cisco Packet Tracer / Cisco IOS)  
**Safety Principle**: Mandatory Human-in-the-Loop (HITL) Verification  
**GitHub Repository**: [https://github.com/adit1584/NetSage-AI](https://github.com/adit1584/NetSage-AI)  
**Deliverable Type**: Industry Problem Statement Summary Documentation  
**Primary Solution File**: `Industry_Problem_Statement_Solution_NetSageAI.pkt`  

---

## 1. Executive Summary & Problem Statement

### 1.1 The Industry Challenge
In modern enterprise networks and lab environments (such as Cisco Packet Tracer), diagnosing multi-layer network failures is time-consuming and prone to human error. Junior network engineers frequently understand individual CLI commands (`ping`, `traceroute`, `show ip route`) but struggle to connect symptoms to root causes across the OSI model:
- When a host acquires an IP address but cannot reach a server, is the fault in VLAN trunking, routing, DHCP relay, DNS, ACL filtering, or NAT translation?
- Direct automated execution of Large Language Model (LLM) commands introduces severe catastrophic risks if the model hallucinates or provides unsafe parameters (such as wiping access lists or clearing production routing tables).
- Traditional rule engines lack semantic reasoning capabilities, while pure LLM solutions lack deterministic guarantees.

### 1.2 The NetSage AI Solution
NetSage AI bridges this gap through a 4-tier hybrid architecture:
1. **Deterministic Regex Engine (`checker.py`)**: Mathematically detects known configuration errors (administratively down interfaces, native VLAN mismatches, duplicate IPs, err-disabled ports).
2. **Structured Prompt Reasoning (`diagnose_prompt.md`)**: Forces strict JSON output standardizing `root_cause`, `osi_layer`, `confidence`, `evidence`, `next_command`, and `fix_steps`.
3. **Mandatory Human-in-the-Loop (HITL) Verification Gate (`app.py`)**: An interactive operations dashboard where operators inspect evidence, edit proposed CLI scripts, and explicitly approve, edit, or reject fixes before deployment.
4. **Responsible AI Audit Logging (`audit_log.json` / `model_audit_log.md`)**: Tracks AI-human agreement rates (70-76%), false positives, and engineer overrides.

---

## 2. System Architecture & 4-Tier Design

```
+-----------------------------------------------------------------------------------+
|                                  1. DATA TIER                                     |
|  - data/cases.csv (30 Multi-Layer Cisco Packet Tracer Lab Scenarios)               |
|  - data/system_config.json (Thresholds, OSI Definitions, Severity Mappings)       |
|  - data/audit_log.json (Operational Trail of Human Reviews & Overrides)            |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|                            2. DIAGNOSTIC CORE ENGINE                              |
|  - src/checker.py (Deterministic Regex Pattern Matcher - 20+ Rule Checks)         |
|  - prompts/diagnose_prompt.md (Few-Shot System Prompt with JSON Schema)          |
|  - src/engine.py (Hybrid Orchestrator & Multi-Model Inference Pipeline)           |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|                        3. HUMAN-IN-THE-LOOP (HITL) GATE                           |
|  - src/app.py (Streamlit Web Dashboard with Terminal Console & OSI Stack)         |
|  - Editable CLI Remediation Script Editor with "Reset to AI" Control              |
|  - Tiered Action Gate: [Approve & Deploy] | [Edit & Deploy] | [Reject AI Error]   |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|                           4. AUDIT & RESPONSIBLE AI                               |
|  - docs/model_audit_log.md (Metrics, Agreement Rates, 5 Human Case Studies)        |
|  - docs/demo_walkthrough.md (UC-01 Step-by-Step Presentation Script)              |
+-----------------------------------------------------------------------------------+
```

---

## 3. Dataset Summary: 30 Multi-Layer Troubleshooting Cases

NetSage AI includes a dataset of 30 distinct Packet Tracer troubleshooting cases covering 8 major domains:

| Category | Cases Count | Covered Failure Modes & Misconfigurations |
| :--- | :---: | :--- |
| **VLAN & Trunking** | 5 | Sub-interface administratively down (UC-01), Native VLAN mismatch on 802.1Q trunk, VLAN missing from trunk allowed list, Access port assigned to inactive VLAN, DTP dynamic auto failure. |
| **IP Addressing & Gateway** | 4 | Default gateway IP mismatch on host, Duplicate IP address conflict (%SYS-3-IP_DUP), Subnet mask isolation (/26 vs /24), Missing switch management default gateway. |
| **DHCP Services** | 4 | Missing `ip helper-address` on router sub-interface, DHCP pool scope exhaustion, DHCP snooping untrusted uplink port, Missing `ip dhcp excluded-address` range. |
| **Routing (OSPF/Static/RIP)** | 5 | Missing default static route (0.0.0.0/0), OSPF Area ID mismatch, OSPF MTU mismatch in EXSTART state, OSPF passive-interface on router link, Inaccessible next-hop IP in static route. |
| **Access Control Lists (ACL)** | 4 | Standard ACL applied in wrong direction (inbound on LAN), Extended ACL implicit deny blocking UDP 53 (DNS), Inverted wildcard mask (255.255.255.0), Missing established TCP keyword. |
| **NAT / PAT** | 4 | Missing `overload` keyword on PAT, Inverted NAT inside/outside interface roles, NAT ACL subnet mismatch, Dynamic NAT pool exhaustion. |
| **DNS & Services** | 2 | Incorrect DNS server IP address, DNS service toggled OFF on Packet Tracer server appliance. |
| **Wireless & Port Security** | 2 | Guest Wi-Fi SSID mapped to internal management VLAN, Port security violation placing port into `err-disabled` state. |

---

## 4. Deterministic Rule Checker (`src/checker.py`)

The deterministic engine scans captured Cisco IOS `show` command outputs for critical error signatures:
- **`RULE-INT-001`**: Detects interfaces/sub-interfaces in `administratively down` state.
- **`RULE-VLAN-001`**: Detects `%CDP-4-NATIVE_VLAN_MISMATCH` syslog alerts.
- **`RULE-IP-001`**: Flags `%SYS-3-IP_DUP` duplicate ARP IP conflicts.
- **`RULE-ROUTE-001`**: Identifies `Gateway of last resort is not set` when WAN ping fails.
- **`RULE-NAT-001`**: Identifies `ip nat inside source` missing `overload`.
- **`RULE-SEC-001`**: Detects `(err-disabled)` ports caused by MAC violations.
- **`RULE-DHCP-001`**: Flags DHCP snooping enabled with untrusted uplink ports.

---

## 5. Responsible AI Audit Log: 5 Human Correction Case Studies

NetSage AI enforces transparency and safety through continuous audit logging. Below are 5 documented instances where human operators intercepted and corrected AI proposals:

### Case Study 1: Subnet Mask Isolation (Case NET-008 - Layer 3)
- **Symptom**: Finance workstation (`10.0.10.75`) cannot ping gateway `10.0.10.1`.
- **AI Proposal**: Add redundant static route to Router R1.
- **Human Correction**: Router already has connected `/24` route. Workstation had mask `/26` (`255.255.255.192`), isolating it in subnet 64-127. Corrected host mask to `/24`.

### Case Study 2: Untrusted DHCP Snooping Port (Case NET-012 - Layer 2)
- **Symptom**: Clients fail to obtain DHCP lease; server is active.
- **AI Proposal**: Clear and destroy the DHCP pool (`no ip dhcp pool POOL_1`).
- **Human Correction**: Destroying pools causes widespread outage. Switch SW3 had DHCP Snooping active with uplink Gi0/1 untrusted. Applied `ip dhcp snooping trust` on Gi0/1.

### Case Study 3: Overly Permissive ACL Fix (Case NET-020 - Layer 4)
- **Symptom**: Web browsing works by IP but fails by domain name (`www.cisco.com`).
- **AI Proposal**: Wipe ACL 102 and replace with `permit ip any any`.
- **Human Correction**: Removing security policy violates compliance. Syslog showed UDP 53 denied. Surgically added `15 permit udp 192.168.1.0 0.0.0.255 any eq domain`.

### Case Study 4: Inverted NAT Interface Roles (Case NET-024 - Layer 3)
- **Symptom**: Zero internal clients can reach the Internet; NAT table is empty.
- **AI Proposal**: Add new default static route to ISP.
- **Human Correction**: Route was present. Interface roles were inverted (`Gi0/0/0` LAN was `ip nat outside`, `Gi0/0/1` WAN was `ip nat inside`). Fixed interface assignments.

### Case Study 5: Port Security Violation (Case NET-030 - Layer 2)
- **Symptom**: Conference room port Fa0/1 is disabled after unauthorized switch connection.
- **AI Proposal**: Replace physical RJ45 patch cable or transceiver.
- **Human Correction**: Status was `err-disabled` with `Security Violation Count: 1`. Re-enabled port with `switchport port-security maximum 2`, `shutdown`, `no shutdown`.

---

## 6. Primary Use Case Walkthrough (UC-01 Inter-VLAN Routing)

* **Lab File**: `Industry_Problem_Statement_Solution_NetSageAI.pkt`
* **Scenario**: PC1 in VLAN 10 (`192.168.10.50`) cannot reach Server1 in VLAN 30 (`192.168.30.10`). Gateway ping to `192.168.10.1` succeeds.
* **Captured Show Output**:
  ```text
  R1# show ip interface brief
  GigabitEthernet0/0.10  192.168.10.1    YES manual up                    up
  GigabitEthernet0/0.30  192.168.30.1    YES manual administratively down line protocol is down
  ```
* **NetSage AI Diagnosis**:
  - Root Cause: Sub-interface `GigabitEthernet0/0.30` is administratively shutdown.
  - OSI Layer: Layer 3 (Network Layer) | Confidence: 96% (High)
  - Quoted Evidence: `GigabitEthernet0/0.30 is administratively down`
* **Human Operator Approval**: Reviewer signs off on CLI remediation:
  ```cisco
  configure terminal
  interface GigabitEthernet0/0.30
  no shutdown
  end
  write memory
  ```
* **Post-Fix Verification**:
  - `show ip interface brief GigabitEthernet0/0.30` -> Status: `up`, Protocol: `up`.
  - `PC1> ping 192.168.30.10` -> 100% Success (4/4 packets received, 0% loss).

---

## 7. Submission Checklist

| Item | Deliverable File Name | Format | Status |
| :--- | :--- | :--- | :---: |
| **Solution File** | `Industry_Problem_Statement_Solution_NetSageAI.pkt` | `.PKT` (Packet Tracer) | ✅ Complete |
| **Summary Document** | `Industry_Problem_Statement_Summary_Doc.pdf` | `.PDF` Document | ✅ Complete |
| **Word Summary** | `Industry_Problem_Statement_Summary_Doc.docx` | `.DOCX` Document | ✅ Complete |
| **Markdown Summary** | `Industry_Problem_Statement_Summary_Doc.md` | `.MD` Markdown | ✅ Complete |
| **Case Dataset** | `data/cases.csv` | `.CSV` (30 Cases) | ✅ Complete |
| **Deterministic Checker** | `src/checker.py` | Python Script | ✅ Complete |
| **Operations Dashboard** | `src/app.py` / `app.py` | Streamlit Web App | ✅ Verified (Port 8501) |
| **Responsible AI Log** | `docs/model_audit_log.md` | Markdown Documentation | ✅ 5 Case Studies |
| **Unit Test Suite** | `tests/test_checker.py`, `tests/test_engine.py` | Pytest (10/10 Passed) | ✅ Verified |
