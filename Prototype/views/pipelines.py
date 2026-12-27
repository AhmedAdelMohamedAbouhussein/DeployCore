"""SCR-2 Pipelines, Live State Machine, Release Ledger & Auto-Rollback (D1, D3, D4, D7, D8, F2)."""

from __future__ import annotations

import hashlib
import time

import pandas as pd
import streamlit as st

from state import (
    PIPELINE_STATES,
    SEEDED_FAILURE_SCENARIOS,
    can,
    log_audit,
    new_corr_id,
    new_id,
    now_iso,
)
from ui_components import badge_html, kpi_card, render_pipeline_stepper


def _get_selected_project():
    projects = st.session_state.projects
    if not projects:
        return None
    pid = st.session_state.get("selected_project_id")
    for p in projects:
        if p["id"] == pid:
            return p
    st.session_state.selected_project_id = projects[0]["id"]
    return projects[0]


def render_pipelines_page() -> None:
    st.markdown("## 🚀 Pipelines, Release Ledger & Self-Healing")
    st.caption(
        "Modules **D1 Orchestrator**, **D3 Build Provider**, **D4 Trivy Scan**, **D7 Release Ledger**, "
        "and **D8 Deterministic Rollback Controller** (no AI in the execution path)."
    )

    pr = _get_selected_project()
    if not pr:
        st.info("No projects available yet. Upload a system first!")
        return

    sel_idx = next((i for i, p in enumerate(st.session_state.projects) if p["id"] == pr["id"]), 0)
    chosen = st.selectbox(
        "Active Project",
        st.session_state.projects,
        index=sel_idx,
        format_func=lambda p: f"{p['name']}  ({p['status']} • {p['namespace']})",
    )
    st.session_state.selected_project_id = chosen["id"]
    pr = chosen

    proj_releases = [r for r in st.session_state.releases if r["project_id"] == pr["id"]]
    lkg = next((r for r in proj_releases if r.get("last_known_good")), None)
    cb_state = pr.get("circuit_breaker", "CLOSED")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(kpi_card("Project Status", pr["status"], f"Branch: {pr['branch']}"), unsafe_allow_html=True)
    with k2:
        lkg_txt = f"Rev v{lkg['revision']}" if lkg else "None"
        st.markdown(kpi_card("Last Known Good (D7)", lkg_txt, lkg["commit"] if lkg else "N/A"), unsafe_allow_html=True)
    with k3:
        st.markdown(kpi_card("Rollbacks (30m)", f"{pr.get('rollbacks_30m', 0)} / {st.session_state.autoheal_breaker_limit}", "Anti-loop guardrail"), unsafe_allow_html=True)
    with k4:
        st.markdown(kpi_card("Circuit Breaker (D8)", cb_state, "Auto-heal ON" if pr["auto_heal"] else "Auto-heal PAUSED"), unsafe_allow_html=True)

    pstate = st.session_state.pipeline_state
    st.markdown("### Live Delivery State Machine (D1 / FR4.1)")
    st.caption(
        f"Run ID: `{pstate['run_id']}` • Commit: `{pstate['commit']}` • "
        f"Correlation ID: `{pstate['correlation_id']}` • Status: **{pstate['status']}**"
    )
    render_pipeline_stepper(PIPELINE_STATES, pstate["step_index"], pstate["status"])
    st.info(pstate["message"])

    c1, c2, c3, c4 = st.columns(4)
    deploy_ok = can("deploy")
    rb_ok = can("rollback")

    with c1:
        if st.button("▶ Simulate Push-to-Deploy", type="primary", disabled=not deploy_ok, use_container_width=True):
            corr = new_corr_id()
            commit = hashlib.sha1(f"{pr['id']}{now_iso()}".encode()).hexdigest()[:7]
            run_id = new_id("run")
            placeholder = st.empty()
            for i, st_name in enumerate(PIPELINE_STATES):
                st.session_state.pipeline_state = {
                    "project_id": pr["id"],
                    "run_id": run_id,
                    "commit": commit,
                    "status": st_name,
                    "step_index": i,
                    "correlation_id": corr,
                    "message": f"Advancing pipeline to **{st_name}** (SSE event emitted in < 2.0s)...",
                }
                with placeholder.container():
                    render_pipeline_stepper(PIPELINE_STATES, i, st_name)
                time.sleep(0.28)
            placeholder.empty()

            next_rev = (max((r["revision"] for r in proj_releases), default=0)) + 1
            for r in st.session_state.releases:
                if r["project_id"] == pr["id"] and r.get("last_known_good"):
                    r["last_known_good"] = False
            st.session_state.releases.insert(
                0,
                {
                    "id": new_id("rel"),
                    "project_id": pr["id"],
                    "revision": next_rev,
                    "commit": commit,
                    "image_uri": f"ghcr.io/aastmt-cloud/{pr['name']}:{commit}",
                    "status": "HEALTHY",
                    "last_known_good": True,
                    "trigger": f"git push ({pr['branch']})",
                    "deployed_at": now_iso(),
                    "duration_s": 68,
                    "trivy": "0C / 0H / 1M",
                },
            )
            pr["status"] = "HEALTHY"
            pr["last_commit"] = commit
            pr["last_deploy"] = now_iso()
            pr["err_5xx_pct"] = 0.2
            pr["restarts"] = 0
            st.session_state.pipeline_state["message"] = (
                f"Release v{next_rev} ({commit}) passed 120s health verification (0 restarts, 5xx=0.2%)."
            )
            st.session_state.logs.insert(
                0,
                {
                    "ts": now_iso().split(" ")[1],
                    "project_id": pr["id"],
                    "level": "INFO",
                    "pod": f"{pr['name']}-v{next_rev}",
                    "msg": f"Rolling update complete (maxUnavailable=0). release.healthy emitted ({corr})",
                },
            )
            log_audit("DEPLOY_SUCCEEDED", pr["name"], f"Rev v{next_rev} ({commit}) healthy", corr_id=corr)
            st.success(f"Deployed rev v{next_rev} successfully!")
            st.rerun()

    with c2:
        if st.button("💥 Simulate Crash & Auto-Rollback", disabled=not rb_ok, use_container_width=True):
            corr = new_corr_id()
            bad_commit = hashlib.sha1(f"crash-{now_iso()}".encode()).hexdigest()[:7]
            if pr.get("rollbacks_30m", 0) >= st.session_state.autoheal_breaker_limit:
                pr["circuit_breaker"] = "OPEN"
                pr["auto_heal"] = False
                st.session_state.pipeline_state = {
                    "project_id": pr["id"],
                    "run_id": new_id("run"),
                    "commit": bad_commit,
                    "status": "CIRCUIT_BREAKER_TRIPPED",
                    "step_index": 5,
                    "correlation_id": corr,
                    "message": (
                        "CIRCUIT BREAKER TRIPPED (D8): Reached maximum rollbacks in 30-min window! "
                        "Auto-heal suspended to prevent oscillation. Manual intervention required."
                    ),
                }
                st.session_state.incidents.insert(
                    0,
                    {
                        "id": new_id("INC").upper(),
                        "project_id": pr["id"],
                        "scenario_id": "TC-11",
                        "title": f"Circuit breaker tripped on {pr['name']}",
                        "severity": "CRITICAL",
                        "status": "OPEN",
                        "detected_at": now_iso(),
                        "mttr_seconds": 0,
                        "model_used": st.session_state.active_llm_provider,
                        "feedback": None,
                        "timeline": [
                            (now_iso().split(" ")[1], "Repeated crash detected during verification window"),
                            (now_iso().split(" ")[1], "D8 anti-loop circuit breaker tripped (2/2 rollbacks in 30m)"),
                            (now_iso().split(" ")[1], "Auto-heal paused; alerted owner"),
                        ],
                        "diagnosis": SEEDED_FAILURE_SCENARIOS[10],
                    },
                )
                log_audit("CIRCUIT_BREAKER_TRIPPED", pr["name"], "2 rollbacks in 30m window; auto-heal paused", corr_id=corr)
                st.error("Circuit breaker tripped! Check Incidents & AI view.")
                st.rerun()
            else:
                next_rev = (max((r["revision"] for r in proj_releases), default=0)) + 1
                st.session_state.releases.insert(
                    0,
                    {
                        "id": new_id("rel"),
                        "project_id": pr["id"],
                        "revision": next_rev,
                        "commit": bad_commit,
                        "image_uri": f"ghcr.io/aastmt-cloud/{pr['name']}:{bad_commit}",
                        "status": "ROLLED_BACK",
                        "last_known_good": False,
                        "trigger": "Crashing Release (Simulated)",
                        "deployed_at": now_iso(),
                        "duration_s": 49,
                        "trivy": "0C / 1H / 2M",
                    },
                )
                pr["rollbacks_30m"] = pr.get("rollbacks_30m", 0) + 1
                pr["status"] = "ROLLED_BACK"
                pr["mttr_seconds"] = 49
                pr["restarts"] = 3
                pr["err_5xx_pct"] = 0.8
                st.session_state.pipeline_state = {
                    "project_id": pr["id"],
                    "run_id": new_id("run"),
                    "commit": bad_commit,
                    "status": "ROLLED_BACK",
                    "step_index": 5,
                    "correlation_id": corr,
                    "message": (
                        f"CrashLoopBackOff detected on rev v{next_rev} ({bad_commit}). "
                        f"D8 deterministically rolled back to last-known-good in 49s (MTTR ≤ 120s). "
                        f"AI Diagnostic Report generated asynchronously."
                    ),
                }
                st.session_state.logs.insert(
                    0,
                    {
                        "ts": now_iso().split(" ")[1],
                        "project_id": pr["id"],
                        "level": "CRITICAL",
                        "pod": f"{pr['name']}-v{next_rev}",
                        "msg": "FATAL ERROR: OOMKilled (exit 137) — D8 triggered deterministic rollback in 49s",
                    },
                )
                st.session_state.incidents.insert(
                    0,
                    {
                        "id": new_id("INC").upper(),
                        "project_id": pr["id"],
                        "scenario_id": "TC-03",
                        "title": f"Auto-rollback on {pr['name']} rev v{next_rev} (OOMKilled)",
                        "severity": "CRITICAL",
                        "status": "MITIGATED",
                        "detected_at": now_iso(),
                        "mttr_seconds": 49,
                        "model_used": st.session_state.active_llm_provider,
                        "feedback": None,
                        "timeline": [
                            (now_iso().split(" ")[1], f"Deployment rev v{next_rev} applied by cluster-agent (D6)"),
                            (now_iso().split(" ")[1], "Pod terminated: OOMKilled exit 137"),
                            (now_iso().split(" ")[1], "D8 rolled back to last-known-good in 49s"),
                            (now_iso().split(" ")[1], "A5 published advisory root-cause diagnosis"),
                        ],
                        "diagnosis": SEEDED_FAILURE_SCENARIOS[2],
                    },
                )
                log_audit("AUTO_ROLLBACK_COMPLETED", pr["name"], f"Rev v{next_rev} rolled back in 49s", corr_id=corr)
                st.warning("Crash detected! Auto-rollback completed in 49s. AI diagnosis created.")
                st.rerun()

    with c3:
        if st.button("🔄 Reset Circuit Breaker", disabled=not rb_ok, use_container_width=True):
            pr["rollbacks_30m"] = 0
            pr["circuit_breaker"] = "CLOSED"
            pr["auto_heal"] = True
            pr["status"] = "HEALTHY"
            log_audit("BREAKER_RESET", pr["name"], "Manual reset of D8 circuit breaker")
            st.success("Circuit breaker reset to CLOSED; auto-heal re-enabled.")
            st.rerun()

    with c4:
        if st.button("🛑 Cancel Active Run", disabled=not deploy_ok, use_container_width=True):
            st.session_state.pipeline_state["status"] = "FAILED"
            st.session_state.pipeline_state["message"] = "Active pipeline run cancelled by operator."
            log_audit("PIPELINE_CANCELLED", pr["name"], "Cancelled active run")
            st.rerun()

    st.markdown("### Release Ledger (D7) & Trivy Image Scans (D4)")
    if not proj_releases:
        st.caption("No releases recorded yet for this project.")
    else:
        rel_df = pd.DataFrame(
            [
                {
                    "Revision": f"v{r['revision']}",
                    "Commit": r["commit"],
                    "Status": r["status"],
                    "Last Known Good": "YES ★" if r.get("last_known_good") else "—",
                    "Trigger": r["trigger"],
                    "Image URI (GHCR)": r["image_uri"],
                    "Trivy Scan": r.get("trivy", "0C / 0H / 0M"),
                    "Duration": f"{r['duration_s']}s",
                    "Deployed At": r["deployed_at"],
                }
                for r in proj_releases
            ]
        )
        st.dataframe(rel_df, use_container_width=True, hide_index=True)

        # Manual rollback selector
        rc1, rc2 = st.columns([2.2, 1])
        with rc1:
            target_rev = st.selectbox(
                "Select revision for manual rollback",
                proj_releases,
                format_func=lambda r: f"v{r['revision']} ({r['commit']}) — {r['status']}",
            )
        with rc2:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if st.button("↩ Manual Rollback", disabled=not rb_ok, use_container_width=True):
                for r in st.session_state.releases:
                    if r["project_id"] == pr["id"]:
                        r["last_known_good"] = r["id"] == target_rev["id"]
                pr["last_commit"] = target_rev["commit"]
                pr["status"] = "HEALTHY"
                log_audit("MANUAL_ROLLBACK", pr["name"], f"Rolled back manually to v{target_rev['revision']}")
                st.success(f"Manually rolled back {pr['name']} to rev v{target_rev['revision']}!")
                st.rerun()

    st.markdown("### Auto-Synthesized Build & Cluster Config (Zero-YAML Preview)")
    with st.expander("View Generated Dockerfile (D2) & Kubernetes Manifests (D5)"):
        t1, t2 = st.tabs(["Dockerfile", "Kubernetes YAML Bundle"])
        with t1:
            st.code(pr.get("dockerfile", "# No Dockerfile synthesized"), language="dockerfile")
        with t2:
            st.code(pr.get("manifests", "# No manifests synthesized"), language="yaml")
