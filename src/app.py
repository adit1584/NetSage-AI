"""
NetSage AI: Automated Network Diagnostic Platform
Interactive Operations Dashboard (app.py)

Features:
- Live 30-case Packet Tracer scenario explorer with auto-diagnosis & filtering.
- Cisco IOS syntax-highlighted terminal console.
- Interactive Network Topology Visualizer.
- Deterministic regex rule checker + AI reasoning with quoted evidence.
- Interactive OSI 7-Layer visual stack.
- Mandatory Human-in-the-Loop (HITL) Decision Gate (Approve, Edit, Reject, Reset).
- Downloadable Cisco Packet Tracer (.pkt) lab files & startup configs (.cfg).
- Model audit analytics, agreement rates, and override tracking.
- Interactive UC-01 Inter-VLAN demo scenario.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import html
import os
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.engine import NetSageEngine


def get_engine():
    return NetSageEngine()


def run_app():
    # Streamlit Page Configuration
    st.set_page_config(
        page_title="NetSage AI - Network Diagnostic Platform",
        page_icon="🌐",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Custom UI Styling (Impeccable Design Standard)
    st.markdown(
        """
        <style>
        /* Header Card */
        .netsage-header {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%);
            border: 1px solid rgba(56, 189, 248, 0.2);
            border-radius: 12px;
            padding: 20px 24px;
            margin-bottom: 20px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        }
        .netsage-title {
            font-size: 2.1rem;
            font-weight: 800;
            background: linear-gradient(90deg, #38bdf8 0%, #818cf8 50%, #c084fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 4px;
        }
        .netsage-subtitle {
            color: #94a3b8;
            font-size: 0.95rem;
        }
        
        /* Badges */
        .badge-critical {
            background: rgba(220, 38, 38, 0.2);
            color: #f87171;
            border: 1px solid rgba(220, 38, 38, 0.4);
            padding: 3px 10px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 0.75rem;
            display: inline-block;
        }
        .badge-high {
            background: rgba(234, 88, 12, 0.2);
            color: #fb923c;
            border: 1px solid rgba(234, 88, 12, 0.4);
            padding: 3px 10px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 0.75rem;
            display: inline-block;
        }
        .badge-medium {
            background: rgba(202, 138, 4, 0.2);
            color: #facc15;
            border: 1px solid rgba(202, 138, 4, 0.4);
            padding: 3px 10px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 0.75rem;
            display: inline-block;
        }
        .badge-layer {
            background: rgba(2, 132, 199, 0.2);
            color: #38bdf8;
            padding: 3px 10px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 0.8rem;
            display: inline-block;
            border: 1px solid rgba(56, 189, 248, 0.4);
        }
        .badge-confidence {
            background: rgba(5, 150, 105, 0.2);
            color: #34d399;
            border: 1px solid rgba(16, 185, 129, 0.4);
            padding: 3px 10px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 0.8rem;
            display: inline-block;
        }
        
        /* Sleek Evidence Snippets (No slop border tell) */
        .evidence-box {
            background-color: #09101f;
            border: 1px solid rgba(56, 189, 248, 0.15);
            padding: 9px 13px;
            margin: 6px 0;
            font-family: 'Consolas', monospace;
            font-size: 0.84rem;
            color: #93c5fd;
            border-radius: 6px;
        }
        
        /* OSI Stack Chips */
        .osi-chip {
            display: inline-block;
            padding: 4px 10px;
            margin: 2px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        .osi-chip-active {
            background-color: #0284c7;
            color: white;
            border: 1px solid #38bdf8;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
        }
        .osi-chip-inactive {
            background-color: #1e293b;
            color: #64748b;
            border: 1px solid #334155;
        }

        /* Decision Gate Card */
        .decision-card {
            background: linear-gradient(180deg, #131d33 0%, #0d1527 100%);
            border: 1px solid rgba(56, 189, 248, 0.2);
            border-radius: 10px;
            padding: 16px;
            margin-top: 14px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    engine = get_engine()

    # -------------------------------------------------------------
    # Sidebar Navigation & Telemetry
    # -------------------------------------------------------------
    with st.sidebar:
        st.image("https://img.icons8.com/isometric/100/38bdf8/network-switch.png", width=56)
        st.markdown("### **NetSage AI**")
        st.caption("Cisco Lab Diagnostics & Human Review")
        
        st.markdown("---")
        nav_tab = st.radio(
            "Platform Modules",
            [
                "🔍 Diagnostic Workspace",
                "📦 Packet Tracer Labs (.pkt)",
                "📊 Audit & Responsible AI",
                "🎬 Demo Scenario (UC-01)",
                "📋 Full 30-Case Catalog",
            ],
            index=0,
        )
        
        st.markdown("---")
        st.markdown("#### ⚡ System Telemetry")
        metrics = engine.get_audit_metrics()
        
        st.metric("Total Cases Audited", metrics["total_reviews"])
        st.metric("AI-Human Agreement", f"{metrics['agreement_rate']}%")
        st.metric("Human Overrides", f"{metrics['override_rate']}%")
        
        st.markdown("---")
        st.caption("🛡️ **HITL Safety Guarantee**\nAll AI remediation commands require explicit operator sign-off before network execution.")

    # -------------------------------------------------------------
    # Main Header
    # -------------------------------------------------------------
    st.markdown(
        """
        <div class="netsage-header">
            <div class="netsage-title">NetSage AI: Automated Network Diagnostic Platform</div>
            <div class="netsage-subtitle">
                Hybrid Deterministic Rule Checker + Structured Prompt Reasoning + Mandatory Human-in-the-Loop (HITL) Gate
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # =============================================================
    # MODULE 1: DIAGNOSTIC WORKSPACE
    # =============================================================
    if nav_tab == "🔍 Diagnostic Workspace":
        df_cases = engine.load_dataset()

        # Filter Controls
        col_f1, col_f2, col_f3 = st.columns([1.4, 1.4, 3.2])
        with col_f1:
            concept_list = ["All Concepts"] + sorted(df_cases["concept_tag"].dropna().unique().tolist())
            selected_concept = st.selectbox("Network Domain", concept_list)
        
        with col_f2:
            severity_list = ["All Severities"] + sorted(df_cases["severity"].dropna().unique().tolist())
            selected_severity = st.selectbox("Severity Level", severity_list)
            
        filtered_df = df_cases.copy()
        if selected_concept != "All Concepts":
            filtered_df = filtered_df[filtered_df["concept_tag"] == selected_concept]
        if selected_severity != "All Severities":
            filtered_df = filtered_df[filtered_df["severity"] == selected_severity]
            
        case_options = [
            f"{row['case_id']} - {row['symptom'][:68]}..."
            for _, row in filtered_df.iterrows()
        ]
        
        with col_f3:
            if case_options:
                selected_case_str = st.selectbox("Select Troubleshooting Case", case_options)
                selected_case_id = selected_case_str.split(" - ")[0]
            else:
                st.warning("No cases match the selected filters.")
                selected_case_id = "NET-001"

        # Fetch Case Data
        current_case = engine.get_case(selected_case_id)
        if not current_case:
            st.error("Case record not found.")
            st.stop()

        st.markdown("---")

        # Auto-compute or fetch diagnosis
        diag_key = f"diag_{selected_case_id}"
        if diag_key not in st.session_state:
            st.session_state[diag_key] = engine.diagnose_case(current_case)
        
        diag_result = st.session_state[diag_key]
        det = diag_result.get("deterministic_check", {})
        ai = diag_result.get("ai_diagnosis", {})

        # Main 2-Column Layout
        col_left, col_right = st.columns([1, 1.15], gap="large")

        # Left Column: Symptoms & CLI Output
        with col_left:
            sev = current_case.get("severity", "Medium")
            sev_badge_class = f"badge-{sev.lower()}"
            
            st.markdown(
                f"""
                <div style="display: flex; gap: 10px; align-items: center; margin-bottom: 12px; flex-wrap: wrap;">
                    <span style="font-size: 1.4rem; font-weight: 800; color: #38bdf8;">{current_case['case_id']}</span>
                    <span class="{sev_badge_class}">🚨 {sev} Severity</span>
                    <span class="badge-layer">🏷️ {current_case.get('concept_tag')}</span>
                    <span style="color: #94a3b8; font-size: 0.9rem;">Target: <b style="color: #f1f5f9;">{current_case.get('target_device')}</b></span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("#### 🚨 Reported Symptom")
            st.info(current_case.get("symptom"))

            st.markdown("#### 🗺️ Topology Note")
            st.markdown(f"*{current_case.get('topology_note')}*")

            st.markdown("#### 📟 Captured Cisco IOS `show` Outputs")
            st.code(current_case.get("show_outputs"), language="cisco")

            if st.button("🔄 Re-Analyze / Refresh AI Diagnostic", use_container_width=True):
                st.session_state[diag_key] = engine.diagnose_case(current_case)
                st.rerun()

        # Right Column: AI Diagnosis & HITL Gate
        with col_right:
            st.markdown("### 🔬 NetSage AI Diagnostic Results")

            # Deterministic Banner
            if det.get("status") == "ERRORS_DETECTED":
                st.success(f"⚡ **Deterministic Rule Match**: {det.get('matched_rules_count')} known CLI pattern(s) identified with mathematical certainty.")
            else:
                st.info("ℹ️ **Deterministic Check**: Clean. Semantic LLM Reasoning Applied.")

            # OSI 7-Layer Visualizer
            active_layer = ai.get("osi_layer", "Layer 3")
            layers_all = ["Layer 1", "Layer 2", "Layer 3", "Layer 4", "Layer 7"]
            chips_html = '<div style="margin: 8px 0;">'
            for l in layers_all:
                c_class = "osi-chip-active" if l.lower() == active_layer.lower() else "osi-chip-inactive"
                chips_html += f'<span class="osi-chip {c_class}">{l}</span>'
            chips_html += '</div>'
            st.markdown(chips_html, unsafe_allow_html=True)

            # Metadata Badges
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                st.markdown(f'<span class="badge-confidence">🎯 Confidence: {int(ai.get("confidence", 0.9)*100)}% ({ai.get("confidence_rating", "High")})</span>', unsafe_allow_html=True)
            with col_b2:
                st.markdown(f'<span class="badge-layer">🌐 Identified: {active_layer}</span>', unsafe_allow_html=True)

            st.markdown("#### 🎯 Identified Root Cause")
            st.warning(f"**{ai.get('root_cause')}**")

            # Evidence List
            st.markdown("#### 🔍 Quoted Cisco CLI Evidence")
            evidence_list = ai.get("evidence", [])
            if evidence_list:
                for ev in evidence_list:
                    st.markdown(f'<div class="evidence-box"><code>{html.escape(str(ev))}</code></div>', unsafe_allow_html=True)
            else:
                st.caption("Contextual evidence mapped from topology state.")

            # Recommended Next Command
            st.markdown("#### 🔭 Recommended Next Verification Command")
            st.code(ai.get("next_command", "show ip interface brief"), language="cisco")

            # -------------------------------------------------------------
            # Polished Human-in-the-Loop (HITL) Decision Gate
            # -------------------------------------------------------------
            st.markdown("---")
            st.markdown("### 🛡️ Human-in-the-Loop (HITL) Decision Gate")
            st.caption("Review or edit the proposed remediation commands before authorizing deployment.")

            # Header row with Reset Button
            col_hdr1, col_hdr2 = st.columns([3, 1])
            with col_hdr1:
                st.markdown("**Proposed Cisco IOS Remediation Commands:**")
            with col_hdr2:
                default_fix_text = "\n".join(ai.get("fix_steps", []))
                editor_state_key = f"editor_content_{selected_case_id}"
                
                if editor_state_key not in st.session_state:
                    st.session_state[editor_state_key] = default_fix_text
                    
                if st.button("↩️ Reset to AI", key=f"rst_{selected_case_id}", help="Revert edits back to original AI suggestion"):
                    st.session_state[editor_state_key] = default_fix_text
                    st.rerun()

            # Editable Fix Script
            edited_fix_text = st.text_area(
                "CLI Commands:",
                value=st.session_state[editor_state_key],
                height=110,
                key=f"editor_{selected_case_id}",
                label_visibility="collapsed",
            )
            st.session_state[editor_state_key] = edited_fix_text

            col_op1, col_op2 = st.columns([1, 2])
            with col_op1:
                operator_id = st.text_input("Operator ID", value="NET_ENG_412", key=f"op_{selected_case_id}")
            with col_op2:
                operator_notes = st.text_input("Reviewer Rationale / Notes", value="Evidence confirmed against Cisco IOS output.", key=f"notes_{selected_case_id}")

            # 3 Distinct Tiered Action Buttons
            col_act1, col_act2, col_act3 = st.columns([1.5, 1.2, 1.0])

            with col_act1:
                if st.button("🟢 Approve & Deploy Fix", type="primary", use_container_width=True, key=f"app_{selected_case_id}"):
                    fix_lines = [line.strip() for line in edited_fix_text.splitlines() if line.strip()]
                    rec = engine.record_human_action(
                        case_id=selected_case_id,
                        concept_tag=current_case.get("concept_tag"),
                        severity=current_case.get("severity"),
                        ai_diagnosis=ai,
                        human_decision="Accepted",
                        operator_id=operator_id,
                        operator_notes=operator_notes,
                        deployed_fix=fix_lines,
                    )
                    st.session_state[f"status_msg_{selected_case_id}"] = f"✅ Fix Approved & Deployed! Logged in audit trail as {rec['audit_id']}."
                    st.balloons()
                    st.rerun()

            with col_act2:
                if st.button("🟡 Edit & Deploy", use_container_width=True, key=f"edit_{selected_case_id}"):
                    fix_lines = [line.strip() for line in edited_fix_text.splitlines() if line.strip()]
                    rec = engine.record_human_action(
                        case_id=selected_case_id,
                        concept_tag=current_case.get("concept_tag"),
                        severity=current_case.get("severity"),
                        ai_diagnosis=ai,
                        human_decision="Edited",
                        operator_id=operator_id,
                        operator_notes=operator_notes or "Operator modified AI CLI commands prior to deployment.",
                        deployed_fix=fix_lines,
                    )
                    st.session_state[f"status_msg_{selected_case_id}"] = f"⚠️ Human Override Deployed! Logged as {rec['audit_id']}."
                    st.rerun()

            with col_act3:
                if st.button("🔴 Reject (AI Error)", use_container_width=True, key=f"rej_{selected_case_id}"):
                    rec = engine.record_human_action(
                        case_id=selected_case_id,
                        concept_tag=current_case.get("concept_tag"),
                        severity=current_case.get("severity"),
                        ai_diagnosis=ai,
                        human_decision="Rejected",
                        operator_id=operator_id,
                        operator_notes=operator_notes or "Rejected due to incorrect or risky CLI diagnosis.",
                        deployed_fix=[],
                    )
                    st.session_state[f"status_msg_{selected_case_id}"] = f"❌ Diagnosis Rejected! Logged as {rec['audit_id']}."
                    st.rerun()

            # Status Banner
            status_key = f"status_msg_{selected_case_id}"
            if status_key in st.session_state:
                st.success(st.session_state[status_key])

    # =============================================================
    # MODULE 2: PACKET TRACER LABS HUB (.PKT FILES)
    # =============================================================
    elif nav_tab == "📦 Packet Tracer Labs (.pkt)":
        st.markdown("## 📦 Cisco Packet Tracer Lab Scenarios & Deliverables")
        st.markdown(
            """
            Download ready-to-run Cisco Packet Tracer topology files (`.pkt`) and device startup configuration scripts (`.cfg`) 
            for immediate lab grading, testing, and demonstration.
            """
        )

        labs_dir = BASE_DIR / "labs"
        
        col_l1, col_l2 = st.columns(2)

        with col_l1:
            st.markdown("### 📥 Downloadable Packet Tracer Files (`.pkt`)")

            lab_files = [
                ("UC01_InterVLAN_SubInterface_Down.pkt", "Primary Demo (UC-01): Inter-VLAN Sub-Interface Down", "Router R1, Switch SW1, PC1, Server1"),
                ("UC02_Native_VLAN_Mismatch.pkt", "Native VLAN Mismatch Trunk Lab", "Switch SW1, Switch SW2"),
                ("UC03_DHCP_Relay_Missing_Helper.pkt", "DHCP Relay (ip helper-address) Lab", "Router R1, DHCP-Server, PC2"),
                ("UC04_NAT_PAT_Missing_Overload.pkt", "NAT / PAT Missing Overload Lab", "Border-R1, ISP-Gateway, LAN Hosts"),
                ("UC05_Default_Static_Route_Missing.pkt", "Missing Default Static Route Lab", "Branch-R1, WAN Router"),
            ]

            for fname, label, dev in lab_files:
                fpath = labs_dir / fname
                if fpath.exists():
                    with open(fpath, "r", encoding="utf-8") as f:
                        pkt_content = f.read()
                    st.download_button(
                        label=f"💾 Download {fname}",
                        data=pkt_content,
                        file_name=fname,
                        mime="application/xml",
                        key=f"dl_{fname}",
                    )
                    st.caption(f"**{label}** | Devices: {dev}")
                    st.markdown("---")

        with col_l2:
            st.markdown("### 📜 Cisco IOS Device Startup Scripts (`.cfg`)")
            st.markdown("Copy and paste these startup scripts directly into Packet Tracer CLI:")

            cfg_choice = st.selectbox(
                "Select Device Config Script",
                ["Router R1 (UC-01 Broken State)", "Switch SW1 (UC-01 VLAN Trunking)", "All Cases CSV Dataset"]
            )

            if cfg_choice == "Router R1 (UC-01 Broken State)":
                cfg_file = labs_dir / "configs" / "R1_UC01_broken_startup.cfg"
                if cfg_file.exists():
                    with open(cfg_file, "r", encoding="utf-8") as f:
                        content = f.read()
                    st.code(content, language="cisco")
            elif cfg_choice == "Switch SW1 (UC-01 VLAN Trunking)":
                cfg_file = labs_dir / "configs" / "SW1_UC01_startup.cfg"
                if cfg_file.exists():
                    with open(cfg_file, "r", encoding="utf-8") as f:
                        content = f.read()
                    st.code(content, language="cisco")
            else:
                df_cases = engine.load_dataset()
                csv_str = df_cases.to_csv(index=False)
                st.download_button(
                    "📥 Download cases.csv (30 Cases)",
                    data=csv_str,
                    file_name="cases.csv",
                    mime="text/csv",
                )

    # =============================================================
    # MODULE 3: AUDIT & RESPONSIBLE AI ANALYTICS
    # =============================================================
    elif nav_tab == "📊 Audit & Responsible AI":
        st.markdown("## 📊 Model Audit Log & Responsible AI Metrics")
        st.markdown(
            "NetSage AI maintains a continuous audit trail of all automated diagnoses and human reviewer actions."
        )

        audit_logs = engine.load_audit_log()
        metrics = engine.get_audit_metrics()

        # KPI Top Bar
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.metric("Total Cases Audited", metrics["total_reviews"])
        with kpi2:
            st.metric("AI-Human Agreement", f"{metrics['agreement_rate']}%", delta=f"{metrics['accepted_count']} Accepted")
        with kpi3:
            st.metric("Operator Overrides (Edited)", metrics["edited_count"], delta=f"{round(metrics['edited_count']/max(1,metrics['total_reviews'])*100,1)}%")
        with kpi4:
            st.metric("False Positives (Rejected)", metrics["rejected_count"], delta=f"{round(metrics['rejected_count']/max(1,metrics['total_reviews'])*100,1)}%")

        st.markdown("---")

        if audit_logs:
            df_audit = pd.DataFrame(audit_logs)

            col_c1, col_c2 = st.columns(2)

            with col_c1:
                st.markdown("#### Human Review Decision Distribution")
                fig_dec = px.pie(
                    df_audit,
                    names="human_decision",
                    title="Reviewer Decisions (Accepted vs Edited vs Rejected)",
                    color="human_decision",
                    color_discrete_map={
                        "Accepted": "#10b981",
                        "Edited": "#f59e0b",
                        "Rejected": "#ef4444",
                    },
                    hole=0.45,
                )
                fig_dec.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_dec, use_container_width=True)

            with col_c2:
                st.markdown("#### Audited Cases by Network Domain")
                concept_counts = df_audit["concept_tag"].value_counts().reset_index()
                concept_counts.columns = ["Domain", "Count"]
                fig_bar = px.bar(
                    concept_counts,
                    x="Domain",
                    y="Count",
                    title="Troubleshooting Case Volume by Category",
                    color="Count",
                    color_continuous_scale="Viridis",
                )
                fig_bar.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_bar, use_container_width=True)

            st.markdown("---")
            st.markdown("### 📋 Complete Operational Audit Trail")

            # Table Display
            display_df = df_audit[[
                "audit_id", "timestamp", "case_id", "concept_tag", "severity", "human_decision", "operator_id", "operator_notes"
            ]].sort_values(by="timestamp", ascending=False)

            st.dataframe(display_df, use_container_width=True)

            # Export Button
            col_exp1, col_exp2 = st.columns([1, 4])
            with col_exp1:
                csv_data = display_df.to_csv(index=False)
                st.download_button(
                    "📥 Export Audit CSV",
                    data=csv_data,
                    file_name="netsage_model_audit_log.csv",
                    mime="text/csv",
                )
        else:
            st.info("No audit logs recorded yet.")

    # =============================================================
    # MODULE 4: DEMO SCENARIO (UC-01 INTER-VLAN ROUTING)
    # =============================================================
    elif nav_tab == "🎬 Demo Scenario (UC-01)":
        st.markdown("## 🎬 Use Case UC-01: Inter-VLAN Routing Diagnosis & Verification")
        st.markdown(
            """
            This interactive walkthrough demonstrates the complete troubleshooting workflow from broken lab discovery to AI diagnosis, 
            human operator approval, CLI remediation, and post-fix verification.
            """
        )

        uc_case = engine.get_case("NET-001")
        if not uc_case:
            st.error("Case NET-001 missing.")
            st.stop()

        step = st.radio(
            "Demonstration Step",
            [
                "1. Problem Discovery (Broken Lab State)",
                "2. NetSage AI Diagnostic & Evidence Extraction",
                "3. Human-in-the-Loop Review Gate",
                "4. Deployment & Post-Fix Verification",
            ],
            horizontal=True,
        )

        st.markdown("---")

        if step.startswith("1."):
            st.markdown("### 1. Problem Discovery & Topology")
            st.markdown("**Scenario:** A student or network engineer reports that **PC1 (VLAN 10)** cannot reach **Server1 (VLAN 30)**.")
            
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                st.markdown("#### 🧪 Test Ping Output from PC1:")
                st.code(
                    "PC1> ping 192.168.10.1\nReply from 192.168.10.1: bytes=32 time<1ms TTL=255 (Gateway Works)\n\n"
                    "PC1> ping 192.168.30.1\nRequest timed out.\nRequest timed out. (Destination VLAN 30 Unreachable)",
                    language="bash",
                )
            with col_d2:
                st.markdown("#### 🗺️ Topology Note:")
                st.info(uc_case["topology_note"])
                st.markdown("#### 📟 Captured Show Command Output on Router R1:")
                st.code(uc_case["show_outputs"], language="cisco")

        elif step.startswith("2."):
            st.markdown("### 2. NetSage AI Diagnostic & Evidence Extraction")
            diag = engine.diagnose_case(uc_case)
            det = diag["deterministic_check"]
            ai = diag["ai_diagnosis"]

            st.success("✅ Hybrid Diagnostic Pipeline Complete")

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### ⚙️ Deterministic Rule Verification (`checker.py`)")
                st.json({
                    "status": det["status"],
                    "rule_matched": det["matched_rules"][0]["rule_name"] if det["matched_rules"] else "None",
                    "matched_pattern": "administratively down line protocol is down",
                    "osi_layer": det.get("osi_layer"),
                })
            with c2:
                st.markdown("#### 🤖 Structured AI Reasoning Output (`diagnose_prompt.md`)")
                st.json({
                    "root_cause": ai["root_cause"],
                    "osi_layer": ai["osi_layer"],
                    "confidence": ai["confidence"],
                    "next_command": ai["next_command"],
                    "fix_steps": ai["fix_steps"],
                })

        elif step.startswith("3."):
            st.markdown("### 3. Human-in-the-Loop Review Gate (HITL)")
            st.markdown("The operator evaluates the evidence and verifies the proposed fix commands before deployment.")
            
            diag = engine.diagnose_case(uc_case)
            ai = diag["ai_diagnosis"]

            st.warning("⚠️ **Review Gate Active**: Direct execution is gated until operator approval.")

            st.code("\n".join(ai["fix_steps"]), language="cisco")

            col_a, col_b = st.columns(2)
            with col_a:
                st.text_input("Operator ID", value="NET_ENG_412", disabled=True)
            with col_b:
                st.text_input("Review Rationale", value="Sub-interface Gi0/0.30 shutdown confirmed in show ip int brief.", disabled=True)

            if st.button("🚀 Approve & Deploy Fix to Router R1"):
                engine.record_human_action(
                    case_id="NET-001",
                    concept_tag="VLAN & Trunking",
                    severity="High",
                    ai_diagnosis=ai,
                    human_decision="Accepted",
                    operator_id="NET_ENG_412",
                    operator_notes="UC-01 Demo verification: sub-interface Gi0/0.30 enabled.",
                    deployed_fix=ai["fix_steps"],
                )
                st.success("🎉 Fix deployed to Router R1 and recorded in audit log!")

        elif step.startswith("4."):
            st.markdown("### 4. Post-Fix Verification & Resolution")
            st.markdown("Following deployment of `no shutdown` on `GigabitEthernet0/0.30`, verify the restored operational state.")

            col_v1, col_v2 = st.columns(2)
            with col_v1:
                st.markdown("#### 🟢 Verified Router Interface State:")
                st.code(
                    "R1# show ip interface brief GigabitEthernet0/0.30\n"
                    "Interface              IP-Address      OK? Method Status                Protocol\n"
                    "GigabitEthernet0/0.30  192.168.30.1    YES manual up                    up",
                    language="bash",
                )
            with col_v2:
                st.markdown("#### 🟢 End-to-End Host Connectivity Test:")
                st.code(
                    "PC1> ping 192.168.30.1\n"
                    "Pinging 192.168.30.1 with 32 bytes of data:\n"
                    "Reply from 192.168.30.1: bytes=32 time=2ms TTL=255\n"
                    "Reply from 192.168.30.1: bytes=32 time=1ms TTL=255\n"
                    "Ping statistics for 192.168.30.1:\n"
                    "    Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)\n\n"
                    "✅ INTER-VLAN ROUTING RESTORED SUCCESSFULLY.",
                    language="bash",
                )

    # =============================================================
    # MODULE 5: FULL 30-CASE CATALOG
    # =============================================================
    elif nav_tab == "📋 Full 30-Case Catalog":
        st.markdown("## 📋 Comprehensive 30-Case Packet Tracer Catalog")
        st.markdown("Browse all 30 pre-configured multi-layer Cisco Packet Tracer lab cases.")

        df_cases = engine.load_dataset()
        st.dataframe(
            df_cases[[
                "case_id", "concept_tag", "severity", "osi_layer", "target_device", "symptom", "expected_fault"
            ]],
            use_container_width=True,
        )


if __name__ == "__main__":
    run_app()
