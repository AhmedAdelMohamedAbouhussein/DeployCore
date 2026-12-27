"""SCR-6 Settings, Envelope Secrets (C6), Auto-Heal (D8), LLM Gateway (A4), Audit (C7) & Architecture."""

from __future__ import annotations

import os
import pandas as pd
import streamlit as st

from state import (
    LLM_PROVIDERS,
    can,
    fake_encrypt_secret,
    get_current_user,
    log_audit,
)
from ui_components import badge_html, kpi_card


def render_settings_page() -> None:
    st.markdown("## ⚙️ Settings, Security & Architecture")
    st.caption(
        "Modules **C3 RBAC**, **C6 AES-256-GCM Secrets**, **C7 Immutable Audit Log**, "
        "**D8 Auto-Heal Guardrails**, and **A4 Pluggable LLM Gateway**."
    )

    tab_secrets, tab_policy, tab_audit, tab_arch = st.tabs(
        ["🔐 Secrets Vault (C6)", "🤖 Auto-Heal & LLM Config (D8 / A4)", "🧾 Immutable Audit Log (C7)", "🏗️ Architecture & SRS"]
    )

    with tab_secrets:
        st.markdown("#### Write-Only Environment Secrets (AES-256-GCM Envelope Encryption)")
        st.caption(
            "Plaintext values are **never displayed or stored** after submission (NFR3.1 / FR2.3). "
            "Each secret uses a simulated unique Data Encryption Key (DEK) wrapped by the master KEK."
        )
        proj = st.selectbox(
            "Project Scope",
            st.session_state.projects,
            format_func=lambda p: f"{p['name']} ({p['namespace']})",
            key="secrets_proj_sel",
        )

        if can("manage_secrets"):
            with st.form("add_secret_form", clear_on_submit=True):
                c1, c2 = st.columns([1.2, 2])
                with c1:
                    s_key = st.text_input("Secret Name *", placeholder="e.g., DB_PASS")
                with c2:
                    s_val = st.text_input("Secret Value (Write-Only) *", type="password", placeholder="••••••••••••")
                add_btn = st.form_submit_button("🔒 Encrypt & Save Secret", type="primary")
            if add_btn:
                if not s_key.strip() or not s_val:
                    st.error("Both secret name and value are required.")
                else:
                    enc = fake_encrypt_secret(s_key, s_val)
                    enc["project_id"] = proj["id"]
                    st.session_state.secrets = [
                        s for s in st.session_state.secrets
                        if not (s["project_id"] == proj["id"] and s["key"] == enc["key"])
                    ]
                    st.session_state.secrets.insert(0, enc)
                    log_audit("SECRET_UPDATED", proj["name"], f"Stored {enc['key']} encrypted via AES-256-GCM ({enc['wrapped_dek_id']})")
                    st.success(f"Secret `{enc['key']}` encrypted and stored! Plaintext discarded from UI memory.")
                    st.rerun()
        else:
            st.warning(f"Role **{get_current_user()['role']}** cannot create or delete secrets (C3 RBAC).")

        proj_secrets = [s for s in st.session_state.secrets if s["project_id"] == proj["id"]]
        if proj_secrets:
            df = pd.DataFrame(
                [
                    {
                        "Key Name": s["key"],
                        "Algorithm": s["algorithm"],
                        "Wrapped DEK": s["wrapped_dek_id"],
                        "IV (Hex)": s["iv_hex"][:12] + "...",
                        "Ciphertext": s["ciphertext_preview"],
                        "Value": "•••••••• (Write-Only)",
                        "Updated At": s["updated_at"],
                    }
                    for s in proj_secrets
                ]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)
            if can("manage_secrets"):
                del_key = st.selectbox("Delete Secret", [s["key"] for s in proj_secrets])
                if st.button("🗑️ Delete Selected Secret"):
                    st.session_state.secrets = [
                        s for s in st.session_state.secrets
                        if not (s["project_id"] == proj["id"] and s["key"] == del_key)
                    ]
                    log_audit("SECRET_DELETED", proj["name"], f"Deleted secret {del_key}")
                    st.rerun()
        else:
            st.info("No secrets configured for this project yet.")

    with tab_policy:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Pluggable LLM Provider (A4 / NFR5.1)")
            st.caption("Switch between offline local Ollama and cloud APIs with zero code changes.")
            if can("manage_llm"):
                chosen_llm = st.selectbox(
                    "Active Inference Provider",
                    LLM_PROVIDERS,
                    index=LLM_PROVIDERS.index(st.session_state.active_llm_provider)
                    if st.session_state.active_llm_provider in LLM_PROVIDERS else 0,
                )
                fallback = st.toggle("Enable Local-to-Cloud Fallback", value=st.session_state.llm_fallback_enabled)
                budget = st.slider("Context Token Budget (A2)", 1000, 6000, st.session_state.llm_token_budget, 250)
                if st.button("💾 Save AI Provider Config", type="primary"):
                    st.session_state.active_llm_provider = chosen_llm
                    st.session_state.llm_fallback_enabled = fallback
                    st.session_state.llm_token_budget = budget
                    log_audit("LLM_CONFIG_UPDATED", "ai-service", f"Switched provider to {chosen_llm} (budget={budget})")
                    st.success(f"Active LLM switched to **{chosen_llm}** with zero code changes!")
            else:
                st.info(f"Current Provider: **{st.session_state.active_llm_provider}** (Only `Owner` can modify).")

        with c2:
            st.markdown("#### Deterministic Auto-Heal Guardrails (D8)")
            st.caption("Safety rules protecting production workloads from rollback oscillation.")
            if can("manage_autoheal"):
                win = st.slider("Health Verification Window (s)", 30, 300, st.session_state.autoheal_window_s, 10)
                err_th = st.slider("HTTP 5xx Error Threshold (%)", 1.0, 20.0, float(st.session_state.autoheal_err_thresh), 0.5)
                brk = st.slider("Circuit Breaker Limit (rollbacks / 30 min)", 1, 5, st.session_state.autoheal_breaker_limit)
                if st.button("💾 Save Guardrails", type="primary"):
                    st.session_state.autoheal_window_s = win
                    st.session_state.autoheal_err_thresh = err_th
                    st.session_state.autoheal_breaker_limit = brk
                    log_audit("AUTOHEAL_POLICY_UPDATED", "cluster-agent-d8", f"window={win}s, 5xx={err_th}%, breaker={brk}/30m")
                    st.success("Auto-heal guardrails updated!")
            else:
                st.info(
                    f"Window: **{st.session_state.autoheal_window_s}s** • "
                    f"5xx Threshold: **{st.session_state.autoheal_err_thresh}%** • "
                    f"Breaker: **{st.session_state.autoheal_breaker_limit} / 30m**"
                )

    with tab_audit:
        st.markdown("#### Append-Only Immutable Audit Log (C7 / FR1.3)")
        st.caption("Every upload, login, profile creation, secret change, and rollback is logged with a W3C correlation ID.")
        if not can("view_audit"):
            st.warning("Only organization **Owner**s may inspect the full immutable audit log (FR1.3).")
        else:
            filter_act = st.text_input("Filter by action, actor, or resource", placeholder="e.g., UPLOAD, ROLLBACK, SECRET...")
            rows = [
                a for a in st.session_state.audit_log
                if not filter_act.strip()
                or filter_act.lower() in a["action"].lower()
                or filter_act.lower() in a["actor"].lower()
                or filter_act.lower() in a["resource"].lower()
            ]
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with tab_arch:
        st.markdown("#### Platform Architecture — 6 Deployable Units & 36 Modules")
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(kpi_card("Deployable Units", "6", "web, api, worker, agent, ai, telemetry"), unsafe_allow_html=True)
        with k2:
            st.markdown(kpi_card("Logical Modules", "36", "C1–C8, D1–D8, O1–O5, P1–P2, A1–A6, F0–F6"), unsafe_allow_html=True)
        with k3:
            st.markdown(kpi_card("Standards", "IEEE 830/12207", "OAuth 2.0, RS256 JWT, AES-256-GCM"), unsafe_allow_html=True)
        with k4:
            st.markdown(kpi_card("Supervision", "Dr. Ahmed Abd Elalim", "AASTMT CCIT Smart Village"), unsafe_allow_html=True)

        units_df = pd.DataFrame(
            [
                {"Unit": "web", "Modules": "F0–F6", "Tech": "React + TS / Nginx (Prototype: Streamlit)", "Role": "Single-pane web dashboard"},
                {"Unit": "control-api", "Modules": "C2–C8, D7, A1, O3 receiver", "Tech": "Node.js / Spring Boot", "Role": "Identity, RBAC, projects, secrets, ledger"},
                {"Unit": "pipeline-worker", "Modules": "D1–D5", "Tech": "Async worker + NATS JetStream", "Role": "State machine, stack detect, manifest render"},
                {"Unit": "cluster-agent", "Modules": "D6, D8", "Tech": "Go/TS K8s Client (Outbound NATS)", "Role": "Sole holder of K3s credentials; auto-rollback"},
                {"Unit": "ai-service", "Modules": "A2–A6", "Tech": "Python FastAPI + Ollama/OpenAI/Gemini", "Role": "Redacted context, diagnosis JSON, chat"},
                {"Unit": "telemetry-gateway", "Modules": "O4, O5", "Tech": "Prometheus, Loki, Grafana Alloy", "Role": "Tenant-scoped metrics, logs & dashboards"},
            ]
        )
        st.dataframe(units_df, use_container_width=True, hide_index=True)

        parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        pic0 = os.path.join(parent_dir, "Flow Pic level 0.jpg")
        pic1 = os.path.join(parent_dir, "Flow Pic Level 1.jpg")
        if os.path.exists(pic0) or os.path.exists(pic1):
            st.markdown("#### Project Architecture Diagrams")
            d1, d2 = st.columns(2)
            with d1:
                if os.path.exists(pic0):
                    st.image(pic0, caption="Level 0 — High-Level Self-Healing Loop", use_container_width=True)
            with d2:
                if os.path.exists(pic1):
                    st.image(pic1, caption="Level 1 — 6 Deployable Units & Event Bus", use_container_width=True)
