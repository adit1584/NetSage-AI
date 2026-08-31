# NetSage AI: Automated Network Diagnostic Platform

> **Applied AI + Network Troubleshooting with Mandatory Human-in-the-Loop (HITL) Review**

[![GitHub Repository](https://img.shields.io/badge/GitHub-Repository-181717?style=flat&logo=github)](https://github.com/adit1584/NetSage-AI)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=flat&logo=streamlit)](https://github.com/adit1584/NetSage-AI)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat&logo=python)](https://github.com/adit1584/NetSage-AI)

**Repository URL**: [https://github.com/adit1584/NetSage-AI](https://github.com/adit1584/NetSage-AI)

NetSage AI is an AI-assisted network troubleshooting and automated remediation assistant designed for Cisco Packet Tracer lab environments and enterprise campus networks. It analyzes user symptoms and captured Cisco IOS `show` command outputs, extracts evidence across OSI layers, suggests deterministic and LLM-assisted remediation scripts, and requires a human operator to approve, edit, or reject fixes before deployment.

---

## 🌟 Key Features

1. **Comprehensive 30-Case Lab Dataset (`data/cases.csv`)**:
   - Covers 8 major network domains: VLAN & Trunking, IP Addressing & Gateway, DHCP Services, Routing (OSPF / Static / RIP), Access Control Lists (ACL), Network Address Translation (NAT), DNS & Services, and Wireless / Port Security.
2. **Deterministic Regex Rule Engine (`src/checker.py`)**:
   - Instant deterministic pattern matching for administratively down sub-interfaces, CDP native VLAN mismatches, duplicate IPs, err-disabled ports, missing default routes, OSPF MTU/Area mismatches, DHCP snooping untrusted ports, inverted NAT interfaces, and bad wildcard masks.
3. **Structured Prompt Engineering (`prompts/diagnose_prompt.md`)**:
   - Enforces strict JSON output with `root_cause`, `osi_layer`, `confidence`, `evidence`, `next_command`, `fix_steps`, and `potential_side_effects`.
4. **Mandatory Human-in-the-Loop (HITL) Operations Dashboard (`src/app.py`)**:
   - Interactive Cisco CLI dark terminal viewer.
   - Real-time diagnostic visualization with OSI layer badges and confidence indicators.
   - Editable CLI remediation command block allowing network operators to override and refine fixes.
   - Three review actions: **Approve & Deploy**, **Edit & Deploy**, and **Reject (Flag False Positive)**.
5. **Responsible AI & Audit Analytics (`docs/model_audit_log.md`)**:
   - Full persistence to `data/audit_log.json`.
   - Visual analytics tracking AI-Human agreement rate (70-76%), override frequency, and 5 in-depth case studies of human corrections.
6. **Interactive Demo Mode (`docs/demo_walkthrough.md`)**:
   - 5-to-10 minute presentation walkthrough for Use Case UC-01 (Inter-VLAN Sub-Interface Shutdown).
   - Demo recording included in repository: [`demo_walkthrough.webp`](demo_walkthrough.webp) and screenshots in [`docs/media/`](docs/media/).

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph DATA_TIER["1. Data Tier"]
        CSV["data/cases.csv (30 Multi-Layer Cases)"]
        CFG["data/system_config.json (Config & Thresholds)"]
        AUDIT["data/audit_log.json (Live Decisions Trail)"]
    end

    subgraph ENGINE_TIER["2. Diagnostic Core Engine"]
        CHECKER["src/checker.py (Deterministic Regex Engine)"]
        PROMPT["prompts/diagnose_prompt.md (Few-Shot Prompts)"]
        ENGINE["src/engine.py (Hybrid Orchestrator & JSON Parser)"]
    end

    subgraph HITL_TIER["3. Human-in-the-Loop Operations Dashboard"]
        DASH["src/app.py (Streamlit Web Dashboard)"]
        CASE_VIEW["Case & Topology Context Viewer"]
        TERM_VIEW["Cisco IOS Terminal Output"]
        CLI_EDITOR["Editable CLI Remediation Script"]
        HITL_GATE["HITL Decision Gate (Approve / Edit / Reject)"]
    end

    subgraph DOCS_TIER["4. Audit & Documentation"]
        AUDIT_DOC["docs/model_audit_log.md (5 Human Override Studies)"]
        DEMO_DOC["docs/demo_walkthrough.md (UC-01 Demo Script)"]
    end

    CSV --> DASH
    DASH --> ENGINE
    ENGINE --> CHECKER
    ENGINE --> PROMPT
    ENGINE --> CLI_EDITOR
    CLI_EDITOR --> HITL_GATE
    HITL_GATE --> AUDIT
    AUDIT --> AUDIT_DOC
    AUDIT --> DASH
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10 or higher
- `pip`

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch the Operations Dashboard
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Running Automated Tests

Run the full pytest suite to verify deterministic rules, dataset integrity, and engine orchestration:
```bash
pytest tests/ -v
```

---

## 📂 Project Directory Structure

```
NetCad AI/
├── data/
│   ├── cases.csv                # 30 structured Cisco Packet Tracer test cases
│   ├── system_config.json       # System thresholds, OSI layers, severity definitions
│   └── audit_log.json           # Operational audit trail of all diagnoses and reviews
├── prompts/
│   ├── diagnose_prompt.md       # Primary system prompt enforcing JSON schema
│   └── helper_prompts.md        # Auxiliary prompts (verification, explanations)
├── src/
│   ├── __init__.py
│   ├── checker.py               # Deterministic regex rule engine
│   ├── engine.py                # Hybrid orchestrator combining rule checker & AI model
│   └── app.py                   # Streamlit interactive operations dashboard
├── docs/
│   ├── model_audit_log.md       # Responsible AI audit trail & 5 human correction case studies
│   └── demo_walkthrough.md      # UC-01 5-10 minute presentation guide
├── tests/
│   ├── __init__.py
│   ├── test_checker.py          # Unit tests for regex rules
│   └── test_engine.py           # Unit tests for dataset, schema validation, and engine
├── app.py                       # Root application entry point
├── requirements.txt             # Python dependencies
└── README.md                    # Project documentation
```

---

## 🛡️ Responsible AI & Safety Model

In mission-critical enterprise networking, automated unverified CLI execution can cause cascading broadcast storms, routing loops, or security boundary collapse. NetSage AI implements a strict **Human-in-the-Loop (HITL)** architecture:
- **No Direct Deployment**: CLI scripts must receive an explicit human digital sign-off (*Approve & Deploy* or *Edit & Deploy*).
- **Audit Logging**: All decisions, false positives, and operator notes are permanently recorded into `data/audit_log.json`.
- **Explainability**: Every diagnosis cites exact quoted lines of Cisco IOS show command outputs to justify the recommendation.
