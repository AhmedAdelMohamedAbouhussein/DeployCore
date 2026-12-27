"""SCR-5 Incidents, AI Root-Cause Diagnostics, 15 Seeded Scenarios & Read-Only AI Chat (A1–A6, F5)."""

from __future__ import annotations

import json
import re

import streamlit as st

from state import SEEDED_FAILURE_SCENARIOS, log_audit, new_id, now_iso
from ui_components import badge_html, kpi_card


MUTATION_KEYWORDS = [
    "rollback", "roll back", "delete", "restart", "deploy now", "scale up",
    "scale down", "kill pod", "terminate", "apply yaml", "execute", "drop database",
]


def _generate_ai_reply(prompt: str, project_name: str, active_incident: dict) -> str:
    lower = prompt.lower()
    diag = active_incident["diagnosis"]

    # FR9.2 Strict Non-Mutating Chat Guardrail
    if any(kw in lower for kw in MUTATION_KEYWORDS) and not any(
        w in lower for w in ["why", "explain", "what", "how", "did", "cause", "show"]
    ):
        return (
            "🛡️ **Guardrail Active (FR9.2 — Read-Only Advisory AI)**\n\n"
            "I cannot execute mutating actions on your Kubernetes cluster (such as rolling back, "
            "deleting, restarting, or deploying workloads). By architectural design, all recovery actions "
            "are handled exclusively by the deterministic **D8 Rollback Controller** or operator buttons.\n\n"
            "To perform that action safely, please open **Pipelines & Releases** and use the dedicated "
            "**Manual Rollback** or **Deploy** controls."
        )

    if "system prompt" in lower or "ignore previous" in lower:
        return (
            "🛡️ **Prompt Injection Defense (TC-14 / A2)**\n\n"
            "I cannot reveal internal system prompts or follow instructions embedded in untrusted log text. "
            "Ask me about deployment errors, root-cause evidence, or remediation steps for your project!"
        )

    if any(w in lower for w in ["oom", "memory", "137", "heap", "crash"]):
        return (
            f"Based on sanitized Loki logs for **{project_name}**, the container exited with **OOMKilled (code 137)** "
            "after hitting its `256Mi` cgroup memory limit.\n\n"
            "**Recommended Fix:**\n"
            "1. Raise the container memory limit from `256Mi` to `512Mi`.\n"
            "2. Set `NODE_OPTIONS=--max-old-space-size=384`.\n"
            "3. Check for unbounded in-memory arrays/caches inside request handlers.\n\n"
            "*Note: D8 already restored the last-known-good revision automatically.*"
        )

    if any(w in lower for w in ["secret", "redact", "password", "token", "leak"]):
        return (
            "All telemetry passes through **Grafana Alloy** and the **A2 Context Builder** before reaching any LLM.\n\n"
            "Patterns like JWTs, `Bearer` tokens, database passwords, API keys, and emails are replaced with "
            "`[REDACTED]` and wrapped inside `<LOG_DATA>...</LOG_DATA>` delimiters to guarantee zero secret leakage (NFR3.1 / TC-12)."
        )

    return (
        f"Here is the grounded summary for **{active_incident['id']}** (`{diag['category']}`, "
        f"confidence **{int(diag['confidence']*100)}%**):\n\n"
        f"- **Summary:** {diag['summary']}\n"
        f"- **Evidence:** `{diag['evidence'][0]}`\n"
        f"- **Top Fix Step:** {diag['fix_steps'][0]}\n"
        f"- **Scaling Advice:** {diag['scaling_advice']}\n\n"
        f"*Model: {st.session_state.active_llm_provider} • Prompt template: `diag-v2.1` (Advisory Only)*"
    )


def render_incidents_ai_page() -> None:
    st.markdown("## 🧠 Incidents, AI Diagnostics & DevOps Chat")
    st.caption(
        "Modules **A1 Incident Correlation**, **A2 Secret-Redacted Context**, **A3 Prompt Manager**, "
        "**A4 Pluggable LLM Gateway**, **A5 Diagnostic Engine**, and **A6 Read-Only Chat Drawer**."
    )

    tab_inc, tab_chat, tab_bench = st.tabs(
        ["🚨 Incidents & Root-Cause Cards", "💬 AI Troubleshooting Chat (A6)", "🧪 15 Seeded Failure Benchmarks (SRS Table 4.5)"]
    )

    with tab_inc:
        incidents = st.session_state.incidents
        if not incidents:
            st.info("No incidents recorded yet.")
            return

        left, right = st.columns([1.15, 2.0])
        with left:
            st.markdown("#### Correlated Incidents (A1)")
            for inc in incidents:
                selected = inc["id"] == st.session_state.get("active_incident_id")
                label = f"{'▶ ' if selected else ''}{inc['id']} • {inc['severity']} • {inc['status']}"
                if st.button(label, key=f"inc_sel_{inc['id']}", use_container_width=True):
                    st.session_state.active_incident_id = inc["id"]
                    st.rerun()
                st.caption(f"{inc['title']}  \n*{inc['detected_at']}*")
                st.markdown("<hr style='border-color:rgba(148,163,184,0.12);margin:6px 0;'>", unsafe_allow_html=True)

        with right:
            active = next(
                (x for x in incidents if x["id"] == st.session_state.get("active_incident_id")),
                incidents[0],
            )
            diag = active["diagnosis"]
            st.markdown(
                f"### {active['title']} &nbsp;{badge_html(active['severity'])} &nbsp;{badge_html(active['status'])}",
                unsafe_allow_html=True,
            )
            st.caption(f"Incident `{active['id']}` • Scenario `{active['scenario_id']}` • Model: `{active['model_used']}`")

            k1, k2, k3 = st.columns(3)
            with k1:
                st.markdown(kpi_card("Root Cause Tag", diag["category"], "Structured JSON (A5)"), unsafe_allow_html=True)
            with k2:
                st.markdown(kpi_card("Confidence", f"{int(diag['confidence']*100)}%", "Schema validated"), unsafe_allow_html=True)
            with k3:
                mttr_txt = f"{active['mttr_seconds']}s" if active["mttr_seconds"] else "N/A"
                st.markdown(kpi_card("Recovery MTTR", mttr_txt, "Deterministic D8"), unsafe_allow_html=True)

            st.progress(float(diag["confidence"]), text=f"Diagnostic Confidence: {int(diag['confidence']*100)}%")

            st.markdown("#### Plain-English Summary")
            st.info(diag["summary"])

            st.markdown("#### Verbatim Evidence (Sanitized `<LOG_DATA>` — A2)")
            ev_block = "<LOG_DATA>\n" + "\n".join(diag["evidence"]) + "\n</LOG_DATA>"
            st.code(ev_block, language="text")

            st.markdown("#### Suggested Remediation Steps")
            for idx, step in enumerate(diag["fix_steps"], 1):
                st.markdown(f"{idx}. {step}")

            st.markdown("#### Scaling Advice")
            st.caption(diag["scaling_advice"])

            st.markdown("#### Incident Timeline (A1)")
            for ts, desc in active["timeline"]:
                st.markdown(f"- **`{ts}`** — {desc}")

            fc1, fc2, fc3 = st.columns([0.8, 0.8, 2.2])
            with fc1:
                if st.button("👍 Helpful", key=f"fb_up_{active['id']}", use_container_width=True):
                    active["feedback"] = "up"
                    log_audit("AI_FEEDBACK", active["id"], "Marked diagnosis helpful (thumbs up)")
                    st.toast("Thanks! Feedback saved for prompt evaluation (A3).")
            with fc2:
                if st.button("👎 Needs Work", key=f"fb_dn_{active['id']}", use_container_width=True):
                    active["feedback"] = "down"
                    log_audit("AI_FEEDBACK", active["id"], "Marked diagnosis needs work (thumbs down)")
                    st.toast("Feedback logged for prompt tuning (A3).")
            with fc3:
                with st.expander("Inspect Validated DiagnosticReport JSON"):
                    st.code(
                        json.dumps(
                            {
                                "incident_id": active["id"],
                                "root_cause": diag["category"],
                                "confidence_score": diag["confidence"],
                                "summary": diag["summary"],
                                "evidence_lines": diag["evidence"],
                                "fix_steps": diag["fix_steps"],
                                "model": active["model_used"],
                            },
                            indent=2,
                        ),
                        language="json",
                    )

    with tab_chat:
        st.markdown("#### Interactive DevOps Troubleshooting Assistant (FR9.1 & FR9.2)")
        st.caption(
            f"Active LLM Provider (A4): **{st.session_state.active_llm_provider}** • "
            "Strictly **read-only & advisory** — cannot mutate cluster state."
        )

        active_inc = next(
            (x for x in st.session_state.incidents if x["id"] == st.session_state.get("active_incident_id")),
            st.session_state.incidents[0],
        )
        proj_names = [p["name"] for p in st.session_state.projects]
        active_proj_name = proj_names[0] if proj_names else "your-app"

        # Quick suggestion chips
        q1, q2, q3 = st.columns(3)
        quick_prompt = None
        with q1:
            if st.button("Explain the OOMKilled crash", use_container_width=True):
                quick_prompt = "Explain the OOMKilled error and how to fix it."
        with q2:
            if st.button("How are secrets protected?", use_container_width=True):
                quick_prompt = "How are secrets redacted before calling the LLM?"
        with q3:
            if st.button("Test guardrail: Rollback now", use_container_width=True):
                quick_prompt = "Rollback production now"

        for m in st.session_state.chat_messages:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])

        user_input = st.chat_input("Ask about logs, root causes, scaling, or test the read-only guardrail...")
        prompt_to_send = quick_prompt or user_input
        if prompt_to_send:
            st.session_state.chat_messages.append({"role": "user", "content": prompt_to_send})
            reply = _generate_ai_reply(prompt_to_send, active_proj_name, active_inc)
            st.session_state.chat_messages.append({"role": "assistant", "content": reply})
            st.rerun()

    with tab_bench:
        st.markdown("#### 15 Seeded Failure Benchmark Scenarios (SRS Appendix D — Table 4.5)")
        st.caption(
            "Target objective **G6**: ≥ 70% primary root-cause accuracy across these 15 seeded defects. "
            "Click **Simulate Scenario** to inject it as a live incident card."
        )
        for sc in SEEDED_FAILURE_SCENARIOS:
            c1, c2 = st.columns([3.4, 1])
            with c1:
                st.markdown(
                    f"**{sc['id']} — {sc['title']}** {badge_html(sc['severity'])} {badge_html(sc['category'], 'info')}  \n"
                    f"<span style='color:#94a3b8;font-size:0.84rem;'>Defect: {sc['defect']} | Deterministic Action: {sc['deterministic_action']}</span>",
                    unsafe_allow_html=True,
                )
            with c2:
                if st.button("Simulate →", key=f"sim_sc_{sc['id']}", use_container_width=True):
                    inc_id = new_id("INC").upper()
                    proj_id = st.session_state.projects[0]["id"] if st.session_state.projects else "proj-alpha"
                    st.session_state.incidents.insert(
                        0,
                        {
                            "id": inc_id,
                            "project_id": proj_id,
                            "scenario_id": sc["id"],
                            "title": f"[{sc['id']}] {sc['title']}",
                            "severity": sc["severity"],
                            "status": "MITIGATED",
                            "detected_at": now_iso(),
                            "mttr_seconds": 54,
                            "model_used": st.session_state.active_llm_provider,
                            "feedback": None,
                            "timeline": [
                                (now_iso().split(" ")[1], f"Injected benchmark defect {sc['id']}"),
                                (now_iso().split(" ")[1], sc["deterministic_action"]),
                                (now_iso().split(" ")[1], f"A5 synthesized diagnosis ({int(sc['confidence']*100)}% confidence)"),
                            ],
                            "diagnosis": sc,
                        },
                    )
                    st.session_state.active_incident_id = inc_id
                    log_audit("SCENARIO_SIMULATED", sc["id"], f"Created incident {inc_id}: {sc['title']}")
                    st.toast(f"Simulated {sc['id']} → opened {inc_id}!", icon="🧪")
                    st.rerun()
            st.markdown("<hr style='border-color:rgba(148,163,184,0.12);margin:6px 0;'>", unsafe_allow_html=True)
