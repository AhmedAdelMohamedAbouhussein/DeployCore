"""SCR-3 Live Logs (Loki/Alloy) & SCR-4 Metrics Dashboards (Prometheus/Grafana/Alertmanager)."""

from __future__ import annotations

import html
import random
from datetime import datetime, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from state import log_audit, now_iso, redact_secrets
from ui_components import badge_html, kpi_card


def _get_project():
    projects = st.session_state.projects
    if not projects:
        return None
    pid = st.session_state.get("selected_project_id")
    for p in projects:
        if p["id"] == pid:
            return p
    return projects[0]


def _make_timeseries(project_id: str, points: int = 30, base_cpu: float = 25.0, base_mem: float = 140.0, base_5xx: float = 0.5):
    rng = random.Random(project_id + str(points))
    now = datetime.now()
    times = [now - timedelta(minutes=(points - i) * 2) for i in range(points)]
    cpu = [round(max(4.0, min(95.0, base_cpu + rng.uniform(-9, 14))), 1) for _ in range(points)]
    mem = [round(max(64.0, min(252.0, base_mem + rng.uniform(-18, 26))), 1) for _ in range(points)]
    rps = [round(max(2.0, 35.0 + rng.uniform(-12, 22)), 1) for _ in range(points)]
    err_5xx = [round(max(0.0, base_5xx + rng.uniform(-0.3, 1.4)), 2) for _ in range(points)]
    p95 = [round(max(35.0, 110.0 + rng.uniform(-35, 95)), 0) for _ in range(points)]
    return times, cpu, mem, rps, err_5xx, p95


def _dark_plotly_layout(fig: go.Figure, title: str, y_title: str) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(color="#f1f5f9", size=14)),
        paper_bgcolor="rgba(15, 23, 42, 0.85)",
        plot_bgcolor="rgba(2, 6, 23, 0.65)",
        font=dict(color="#94a3b8", size=11),
        margin=dict(l=45, r=18, t=42, b=32),
        height=265,
        yaxis=dict(title=y_title, gridcolor="rgba(148,163,184,0.12)"),
        xaxis=dict(gridcolor="rgba(148,163,184,0.10)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def render_observability_page() -> None:
    st.markdown("## 📈 Logs, Metrics & Turnkey Observability")
    st.caption(
        "Modules **O1 Prometheus**, **O2 Grafana Alloy + Loki**, **O3 Alertmanager**, "
        "**O4 Auto-Provisioned Dashboards**, and **O5 Tenant-Safe Telemetry Query**."
    )

    pr = _get_project()
    if not pr:
        st.info("No projects available yet.")
        return

    sel_idx = next((i for i, p in enumerate(st.session_state.projects) if p["id"] == pr["id"]), 0)
    pr = st.selectbox(
        "Tenant-Scoped Project (O5 enforces project label isolation)",
        st.session_state.projects,
        index=sel_idx,
        format_func=lambda p: f"{p['name']}  ({p['namespace']})",
    )
    st.session_state.selected_project_id = pr["id"]

    tab_metrics, tab_logs, tab_alerts = st.tabs(
        ["📊 Metrics Dashboards (SCR-4 / Grafana)", "📜 Live Logs & Streams (SCR-3 / Loki)", "🚨 Alert Rules (O3)"]
    )

    with tab_metrics:
        tf_col, info_col = st.columns([1.2, 2.5])
        with tf_col:
            time_range = st.selectbox("Time Range", ["Last 15m", "Last 1h", "Last 6h", "Last 24h"], index=1)
        with info_col:
            st.caption(
                f"Auto-provisioned dashboard UID: `graf-{pr['id']}` • "
                f"Enforced label filter: `{{project=\"{pr['name']}\", namespace=\"{pr['namespace']}\"}}`"
            )

        points = {"Last 15m": 15, "Last 1h": 30, "Last 6h": 45, "Last 24h": 60}[time_range]
        times, cpu, mem, rps, err_5xx, p95 = _make_timeseries(
            pr["id"] + time_range, points, pr["cpu_pct"], pr["mem_mb"], pr["err_5xx_pct"]
        )

        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            st.markdown(kpi_card("CPU Usage", f"{pr['cpu_pct']}%", "Limit: 500m"), unsafe_allow_html=True)
        with k2:
            st.markdown(kpi_card("Memory", f"{pr['mem_mb']} Mi", f"Limit: {pr['mem_limit_mb']} Mi"), unsafe_allow_html=True)
        with k3:
            st.markdown(kpi_card("Throughput", f"{pr['rps']} rps", "Ingress metrics"), unsafe_allow_html=True)
        with k4:
            st.markdown(kpi_card("5xx Rate", f"{pr['err_5xx_pct']}%", f"Alert > {st.session_state.autoheal_err_thresh}%"), unsafe_allow_html=True)
        with k5:
            st.markdown(kpi_card("p95 Latency", f"{pr['p95_ms']} ms", f"Restarts: {pr['restarts']}"), unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            fig_cpu = go.Figure()
            fig_cpu.add_trace(go.Scatter(x=times, y=cpu, name="CPU %", line=dict(color="#3b82f6", width=2.4), fill="tozeroy", fillcolor="rgba(59,130,246,0.16)"))
            fig_cpu.add_hline(y=80, line_dash="dash", line_color="#f59e0b", annotation_text="Scale Threshold 80%")
            st.plotly_chart(_dark_plotly_layout(fig_cpu, "CPU Utilization (%)", "%"), use_container_width=True)
        with c2:
            fig_mem = go.Figure()
            fig_mem.add_trace(go.Scatter(x=times, y=mem, name="Memory MiB", line=dict(color="#8b5cf6", width=2.4), fill="tozeroy", fillcolor="rgba(139,92,246,0.16)"))
            fig_mem.add_hline(y=pr["mem_limit_mb"], line_dash="dash", line_color="#ef4444", annotation_text=f"Limit {pr['mem_limit_mb']}Mi")
            st.plotly_chart(_dark_plotly_layout(fig_mem, "Container Memory Usage (MiB)", "MiB"), use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            fig_err = go.Figure()
            fig_err.add_trace(go.Scatter(x=times, y=err_5xx, name="5xx Rate %", line=dict(color="#ef4444", width=2.2)))
            fig_err.add_hline(y=st.session_state.autoheal_err_thresh, line_dash="dash", line_color="#fbbf24", annotation_text=f"Rollback > {st.session_state.autoheal_err_thresh}%")
            st.plotly_chart(_dark_plotly_layout(fig_err, "HTTP 5xx Error Rate (%)", "%"), use_container_width=True)
        with c4:
            fig_lat = go.Figure()
            fig_lat.add_trace(go.Scatter(x=times, y=p95, name="p95 Latency (ms)", line=dict(color="#10b981", width=2.2)))
            fig_lat.add_trace(go.Bar(x=times, y=rps, name="Req/sec", marker_color="rgba(6,182,212,0.28)", yaxis="y2"))
            fig_lat = _dark_plotly_layout(fig_lat, "p95 Latency & Request Throughput", "ms")
            fig_lat.update_layout(yaxis2=dict(title="rps", overlaying="y", side="right", showgrid=False))
            st.plotly_chart(fig_lat, use_container_width=True)

    with tab_logs:
        f1, f2, f3, f4 = st.columns([1.2, 1.8, 1.3, 1.2])
        with f1:
            level_filter = st.selectbox("Log Level", ["ALL", "INFO", "WARN", "ERROR", "CRITICAL"])
        with f2:
            query_text = st.text_input("Keyword Filter", placeholder="e.g., OOMKilled, 200 OK, postgres...")
        with f3:
            redact_on = st.toggle("Alloy Secret Redaction", value=st.session_state.redaction_enabled)
            st.session_state.redaction_enabled = redact_on
        with f4:
            if st.button("⚡ Emit Sample Log", use_container_width=True):
                st.session_state.logs.insert(
                    0,
                    {
                        "ts": now_iso().split(" ")[1],
                        "project_id": pr["id"],
                        "level": random.choice(["INFO", "INFO", "WARN"]),
                        "pod": f"{pr['name']}-live-pod",
                        "msg": "GET /healthz 200 OK 11ms token=Bearer eyJhbGciOiJIUzI1NiJ9.eyJ1c3IiOiJkZW1vIn0.xyz987",
                    },
                )
                st.rerun()

        matching = [
            l for l in st.session_state.logs
            if l["project_id"] == pr["id"]
            and (level_filter == "ALL" or l["level"] == level_filter)
            and (not query_text.strip() or query_text.lower() in l["msg"].lower())
        ]

        total_redactions = 0
        lines_html = []
        color_map = {"INFO": "#34d399", "WARN": "#fbbf24", "ERROR": "#f87171", "CRITICAL": "#ff4d6d"}
        for l in matching:
            msg = l["msg"]
            if redact_on:
                msg, n = redact_secrets(msg)
                total_redactions += n
            safe_msg = html.escape(msg)
            c = color_map.get(l["level"], "#94a3b8")
            lines_html.append(
                f'<div class="log-line">'
                f'<span style="color:#64748b;">[{l["ts"]}]</span> '
                f'<span style="color:{c};font-weight:700;">{l["level"]:8s}</span> '
                f'<span style="color:#60a5fa;">{html.escape(l["pod"])}</span> | '
                f'<span style="color:#e2e8f0;">{safe_msg}</span>'
                f'</div>'
            )

        if redact_on and total_redactions > 0:
            st.success(f"🛡️ Grafana Alloy / A2 scrubbed **{total_redactions}** sensitive token(s) before display / LLM ingestion.")

        if lines_html:
            st.markdown(f'<div class="log-terminal">{"".join(lines_html)}</div>', unsafe_allow_html=True)
        else:
            st.info("No log lines match your current filter.")

        st.markdown("")
        if st.button("🧠 Explain These Errors with AI Assistant →", type="primary"):
            st.session_state.active_page = "Incidents & AI"
            st.rerun()

    with tab_alerts:
        st.markdown("#### PrometheusRule Alert Templates (O3 Alerting)")
        df = pd.DataFrame(st.session_state.alerts)
        st.dataframe(df, use_container_width=True, hide_index=True)

        if st.button("🔔 Simulate High5xxRate Alert Firing", type="primary"):
            st.session_state.alerts.insert(
                0,
                {
                    "name": "High5xxRate",
                    "project_id": pr["id"],
                    "expr": "http_5xx / http_total > 0.05",
                    "severity": "CRITICAL",
                    "state": "FIRING",
                    "threshold": "> 5.0%",
                },
            )
            log_audit("ALERT_FIRED", pr["name"], "Simulated High5xxRate alert (>5%)")
            st.warning(f"Alert `High5xxRate` fired for **{pr['name']}**! Dispatched to `control-api` receiver.")
            st.rerun()
