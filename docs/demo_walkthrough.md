# NetSage AI: Demo Scenario Walkthrough & Presentation Script

**Project**: NetSage AI - Automated Network Diagnostic Platform  
**GitHub Repository**: [https://github.com/adit1584/NetSage-AI](https://github.com/adit1584/NetSage-AI)  
**Demo Video**: `demo_walkthrough.webp` (Project Root) & `docs/demo_walkthrough.webp`  
**Target Scenario**: Use Case UC-01 - Inter-VLAN Routing Failure & Verification  
**Duration**: 5 - 10 Minutes  
**Target Audience**: Lab Instructors, Network Engineers, Evaluators  

---

## 1. Demo Overview & Lab Setup

* **Network Topology**: Router-on-a-Stick (Cisco 2901 Router `R1` connected via 802.1Q trunk on `Gi0/0` to Catalyst 2960 Switch `SW1`).
* **Subnets**:
  * VLAN 10 (Sales): `192.168.10.0/24` (Gateway: `192.168.10.1` on `Gi0/0.10`)
  * VLAN 30 (Servers): `192.168.30.0/24` (Gateway: `192.168.30.1` on `Gi0/0.30`)
* **Problem**: Host `PC1` in VLAN 10 (`192.168.10.50`) can ping its local default gateway (`192.168.10.1`) but cannot communicate with `Server1` in VLAN 30 (`192.168.30.10`).

---

## 2. Step-by-Step 5-to-10 Minute Demonstration Script

### Minute 0:00 - 1:30: Problem Statement & Broken Lab State
1. **Launch Dashboard**:
   ```bash
   streamlit run app.py
   ```
2. **Navigate to "🔍 Diagnostic Workspace"**:
   * Select Case ID **`NET-001`**.
   * Show the symptom card: *"PC1 in VLAN 10 cannot reach Server1 in VLAN 30. Gateway ping to 192.168.10.1 works from PC1."*
   * Point out the captured terminal output on Router `R1`:
     ```text
     GigabitEthernet0/0.10  192.168.10.1    YES manual up                    up
     GigabitEthernet0/0.30  192.168.30.1    YES manual administratively down line protocol is down
     ```
   * Explain: Junior engineers often waste time testing cables or switch VLANs when the issue is on the router sub-interface.

---

### Minute 1:30 - 3:30: Running NetSage AI Diagnostic & Analyzing Evidence
1. **Click "🚀 Run NetSage AI Diagnostic"**:
2. **Walk through the structured results**:
   * **Deterministic Rule Checker Match**: Shows `⚡ Deterministic Rule Match` banner identifying `RULE-INT-001 (Interface Administratively Down)`.
   * **OSI Layer Badge**: Highlighted as `Layer 3 (Network Layer)`.
   * **Confidence Score**: `96% (High)`.
   * **Quoted Cisco CLI Evidence**: Quotes exact line: `GigabitEthernet0/0.30 is administratively down`.
   * **Recommended Next Command**: `show ip interface brief GigabitEthernet0/0.30`.

---

### Minute 3:30 - 5:30: The Human-in-the-Loop (HITL) Decision Gate
1. **Highlight the Safety Principle**: Explain that NetSage AI enforces mandatory human review to prevent automated network outages.
2. **Review Proposed CLI Remediation**:
   ```cisco
   configure terminal
   interface GigabitEthernet0/0.30
   no shutdown
   end
   write memory
   ```
3. **Simulate Operator Decision**:
   * Enter Operator ID: `NET_ENG_412`
   * Enter Reviewer Notes: *"Evidence verified against show ip interface brief. Gi0/0.30 was shutdown. Fix approved."*
   * Click **🟢 Approve & Deploy**.
   * Celebrate the deployment confirmation balloon animation and audit ID (`AUDIT-1001`).

---

### Minute 5:30 - 7:30: Verification & Responsible AI Audit Log
1. **Navigate to "📊 Audit & Responsible AI" Tab**:
   * Review the real-time KPIs: Agreement Rate (70-76%), Human Overrides (20%), and False Positive Rejections (10%).
   * Show the interactive Pie Chart (`Accepted`, `Edited`, `Rejected`) and the Domain Breakdown Bar Chart.
   * Highlight the freshly recorded `AUDIT-1001` entry in the live audit table.
2. **Demonstrate Case Studies of Human Interventions**:
   * Point out **NET-012 (DHCP Snooping)** where the human operator **Rejected** a destructive AI proposal to clear DHCP pools, and fixed the untrusted uplink port instead.
   * Point out **NET-020 (ACL)** where the human operator **Edited** the fix to prevent an insecure `permit ip any any` override.

---

### Minute 7:30 - 9:00: Interactive UC-01 Guided Demo Tab
1. **Navigate to "🎬 Demo Scenario (UC-01)" Tab**:
   * Step through the 4 interactive demo phases:
     * *Step 1*: Broken Lab Ping Failure
     * *Step 2*: AI Evidence Extraction
     * *Step 3*: Operator Approval
     * *Step 4*: Restored 100% Ping Reply & Verified Sub-Interface State
2. **Conclusion**:
   * Summary: NetSage AI empowers junior engineers with instant root-cause clarity while keeping senior network engineers in total control of production safety.

---

## 3. Verification Checklist for Presenters

| Verification Step | Expected Visual | Check |
| :--- | :--- | :--- |
| Case NET-001 Loaded | Show outputs visible in dark green terminal | [x] |
| Diagnostic Execution | JSON schema parsed with OSI Layer 3 and 96% confidence | [x] |
| HITL Action | Approve / Edit / Reject buttons record to `data/audit_log.json` | [x] |
| Audit Analytics | Charts render smoothly and update dynamically | [x] |
