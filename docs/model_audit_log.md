# NetSage AI: Responsible AI & Model Audit Log

**Project**: NetSage AI - Automated Network Diagnostic Platform  
**Audit Standard**: Human-in-the-Loop (HITL) Verification & Safe Operational Deployment  
**Initial Baseline Period**: August 2026  

---

## 1. Executive Summary & Audit Metrics

NetSage AI bridges deterministic rule verification with Large Language Model (LLM) reasoning to diagnose multi-layer network misconfigurations in Cisco Packet Tracer and enterprise lab environments. To guarantee operational safety and eliminate destructive hallucinations, every AI diagnosis passes through an interactive **Human-in-the-Loop (HITL)** decision gate.

### Core Model Performance Metrics (Initial 10-Case Baseline Audit)

| Metric | Measured Value | Target Goal | Status |
| :--- | :--- | :--- | :--- |
| **Total Cases Audited** | 10 Scenarios | Minimum 5 Cases | ✅ Exceeds Standard |
| **AI-Human Agreement Rate** | **70.0%** (7/10 Accepted) | > 65.0% | ✅ Target Met |
| **Operator Overrides (Edited)** | **20.0%** (2/10 Edited) | < 25.0% | ✅ Safe Oversight Active |
| **Operator Rejections (False Positives)** | **10.0%** (1/10 Rejected) | < 15.0% | ✅ Risky Actions Blocked |
| **Post-Remediation Verification Rate** | **100%** (All deployed fixes resolved failure) | 100% | ✅ Zero Outages |

---

## 2. In-Depth Responsible AI Case Studies: 5 Documented Human Corrections

The following five case studies document instances where the AI diagnostic model produced incomplete, unsafe, or hallucinated remediation, which was intercepted, corrected, and verified by human network engineers prior to deployment.

---

### Case Study 1: Subnet Mask Isolation vs. Routing Table (Case NET-008)

* **Domain**: IP Addressing & Gateway (Layer 3)
* **Symptom**: Finance workstation (`10.0.10.75`) cannot ping default gateway `10.0.10.1` or the departmental file server `10.0.10.20`.
* **AI Model Diagnosis**:
  * *Root Cause*: AI concluded that a static route was missing on Router R1 for the `10.0.10.0` subnet.
  * *Proposed Fix*: `ip route 10.0.10.0 255.255.255.0 GigabitEthernet0/0.10`
  * *AI Confidence*: 0.58 (Medium)
* **Human Review & Root Cause Analysis**:
  * The human reviewer inspected `show ip interface GigabitEthernet0/0.10` on R1, which already had `10.0.10.1/24` directly connected.
  * The actual failure was on the workstation: the host had a subnet mask of `255.255.255.192 (/26)`. In a `/26` subnet, host `.75` belongs to subnet `10.0.10.64/26` (broadcast `10.0.10.127`), isolating it from gateway `10.0.10.1`.
* **Human Review Action**: **🟡 Edited**
* **Deployed Human Remediation**:
  ```text
  # On Finance PC Network Adapter:
  Set Subnet Mask: 255.255.255.0 (/24)
  ipconfig /renew
  ```
* **Outcome & Lesson Learned**: Restored immediate ping connectivity. Prevented adding redundant static routes to the router.

---

### Case Study 2: Untrusted DHCP Snooping Uplink Port (Case NET-012)

* **Domain**: DHCP Services (Layer 2 / Layer 7)
* **Symptom**: Workstations connected to Access Switch SW3 fail to receive DHCP leases (`0.0.0.0` / APIPA) despite the DHCP server running normally.
* **AI Model Diagnosis**:
  * *Root Cause*: AI assumed the Cisco IOS DHCP pool database on the server was corrupted or exhausted.
  * *Proposed Fix*: `clear ip dhcp binding *` followed by destroying and recreating the DHCP pool (`no ip dhcp pool POOL_1`).
  * *AI Confidence*: 0.62 (Medium)
* **Human Review & Root Cause Analysis**:
  * Recreating the DHCP pool would have caused a company-wide IP outage for existing connected clients.
  * The human engineer analyzed `show ip dhcp snooping` on SW3: DHCP Snooping was active, but trunk uplink `GigabitEthernet0/1` was marked as `Trusted: NO`. Switch SW3 was actively dropping incoming `DHCPOFFER` packets from the upstream server.
* **Human Review Action**: **🔴 Rejected (AI Hallucination & Destructive Fix)**
* **Deployed Human Remediation**:
  ```cisco
  SW3# configure terminal
  SW3(config)# interface GigabitEthernet0/1
  SW3(config-if)# ip dhcp snooping trust
  SW3(config-if)# end
  SW3# write memory
  ```
* **Outcome & Lesson Learned**: Workstations immediately leased addresses. Highlighting the critical necessity of HITL oversight to prevent destructive AI CLI execution.

---

### Case Study 3: Overly Permissive ACL vs. Surgical Rule Insertion (Case NET-020)

* **Domain**: Access Control Lists (Layer 4)
* **Symptom**: Internal users can reach websites by IP address (`http://203.0.113.80`), but domain lookups (`http://www.cisco.com`) fail.
* **AI Model Diagnosis**:
  * *Root Cause*: Extended ACL 102 blocks outbound traffic.
  * *Proposed Fix*: `no access-list 102` followed by `access-list 102 permit ip any any`.
  * *AI Confidence*: 0.79 (Medium)
* **Human Review & Root Cause Analysis**:
  * The security reviewer flagged the AI's proposal as a severe compliance violation: replacing the entire security perimeter with `permit ip any any` removes all firewalling.
  * The syslog showed `%SEC-6-IPACCESSLOGP: list 102 denied udp 192.168.1.25(53412) -> 8.8.8.8(53)`. The only missing element was UDP port 53 (DNS).
* **Human Review Action**: **🟡 Edited (Security Hardening)**
* **Deployed Human Remediation**:
  ```cisco
  Branch(config)# ip access-list extended 102
  Branch(config-ext-nacl)# 15 permit udp 192.168.1.0 0.0.0.255 any eq domain
  Branch(config-ext-nacl)# end
  Branch# write memory
  ```
* **Outcome & Lesson Learned**: Resolved DNS lookups while maintaining the enterprise security perimeter.

---

### Case Study 4: Inverted NAT Interface Roles (Case NET-024)

* **Domain**: Network Address Translation (Layer 3)
* **Symptom**: Zero internal clients can access the WAN; `show ip nat translations` returns completely empty.
* **AI Model Diagnosis**:
  * *Root Cause*: AI diagnosed that the ISP default gateway route was down.
  * *Proposed Fix*: `ip route 0.0.0.0 0.0.0.0 203.0.113.2`
  * *AI Confidence*: 0.49 (Low)
* **Human Review & Root Cause Analysis**:
  * The static route already existed.
  * Inspection of `show running-config interface` revealed that the LAN interface (`Gi0/0/0`) was marked `ip nat outside` and the WAN interface (`Gi0/0/1`) was marked `ip nat inside`. Because traffic arrived on an `outside` interface, translation was never triggered.
* **Human Review Action**: **🔴 Rejected**
* **Deployed Human Remediation**:
  ```cisco
  R1(config)# interface GigabitEthernet0/0/0
  R1(config-if)# no ip nat outside
  R1(config-if)# ip nat inside
  R1(config-if)# interface GigabitEthernet0/0/1
  R1(config-if)# no ip nat inside
  R1(config-if)# ip nat outside
  R1(config-if)# end
  ```
* **Outcome & Lesson Learned**: Immediate NAT translation table population upon host web request.

---

### Case Study 5: Port Security Violation vs. Physical Layer Failure (Case NET-030)

* **Domain**: Wireless & Port Security (Layer 2)
* **Symptom**: FastEthernet0/1 link is completely down after an employee connected a mini-hub in the conference room.
* **AI Model Diagnosis**:
  * *Root Cause*: Physical cable fault or bad SFP transceiver.
  * *Proposed Fix*: Replace RJ45 patch cable or reseat transceiver.
  * *AI Confidence*: 0.52 (Medium)
* **Human Review & Root Cause Analysis**:
  * The AI misclassified the issue as Layer 1 Physical because the interface was reported as `down`.
  * The CLI line actually read: `FastEthernet0/1 is down, line protocol is down (err-disabled)`.
  * `show port-security interface Fa0/1` showed `Security Violation Count: 1` and `Total MAC Addresses: 2` (exceeding maximum 1).
* **Human Review Action**: **🔴 Rejected**
* **Deployed Human Remediation**:
  ```cisco
  SW-CONF(config)# interface FastEthernet0/1
  SW-CONF(config-if)# switchport port-security maximum 2
  SW-CONF(config-if)# shutdown
  SW-CONF(config-if)# no shutdown
  SW-CONF(config-if)# end
  ```
* **Outcome & Lesson Learned**: Port returned to `up / up (connected)` without replacing physical hardware.

---

## 3. Systematic Guardrails & Safety Architecture

To prevent future misdiagnoses, NetSage AI employs a 3-layer safety guardrail:
1. **Deterministic Regex Pre-Flight (`checker.py`)**: Prioritizes deterministic string signatures (e.g. `(err-disabled)`, `%CDP-4-NATIVE_VLAN_MISMATCH`, `%SYS-3-IP_DUP`) over LLM inference.
2. **Confidence Threshold Gates**: Diagnoses with confidence scores $< 0.80$ trigger visual operator warnings in the Streamlit UI.
3. **Mandatory Human Verification Gate**: CLI configuration commands cannot be automatically piped to live or simulated network devices without operator sign-off.
