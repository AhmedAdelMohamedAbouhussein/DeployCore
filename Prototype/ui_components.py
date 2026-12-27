"""Reusable CSS styling and visual components (F0 App Shell & Design System)."""

from __future__ import annotations

from typing import List, Optional

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background: linear-gradient(160deg, #0b1120 0%, #0f172a 55%, #111827 100%);
    color: #e2e8f0;
}

section[data-testid="stSidebar"] {
    background: #080d1a;
    border-right: 1px solid rgba(148, 163, 184, 0.14);
}

/* Header & Cards */
.hero-card {
    background: linear-gradient(135deg, rgba(30, 58, 138, 0.55) 0%, rgba(76, 29, 149, 0.45) 100%);
    border: 1px solid rgba(96, 165, 250, 0.28);
    border-radius: 16px;
    padding: 22px 26px;
    margin-bottom: 18px;
}

.kpi-card {
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 10px;
}

.kpi-label {
    font-size: 0.76rem;
    font-weight: 600;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6px;
}

.kpi-value {
    font-size: 1.55rem;
    font-weight: 800;
    color: #f8fafc;
    line-height: 1.15;
}

.kpi-sub {
    font-size: 0.78rem;
    color: #64748b;
    margin-top: 4px;
}

.project-card {
    background: rgba(15, 23, 42, 0.88);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 12px;
    transition: border-color 0.2s ease;
}

.project-card:hover {
    border-color: rgba(59, 130, 246, 0.55);
}

.upload-success-banner {
    background: linear-gradient(135deg, rgba(6, 78, 59, 0.85) 0%, rgba(16, 185, 129, 0.25) 100%);
    border: 1.5px solid #10b981;
    border-radius: 14px;
    padding: 18px 22px;
    margin: 14px 0;
}

.upload-success-banner h3 {
    color: #6ee7b7;
    margin: 0 0 6px 0;
    font-size: 1.25rem;
}

.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

.badge-healthy, .badge-succeeded, .badge-ok, .badge-resolved, .badge-closed {
    background: rgba(16, 185, 129, 0.18);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.4);
}

.badge-warn, .badge-medium, .badge-mitigated, .badge-rolled_back, .badge-deploying, .badge-verifying {
    background: rgba(245, 158, 11, 0.18);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.4);
}

.badge-critical, .badge-failed, .badge-unhealthy, .badge-high, .badge-open {
    background: rgba(239, 68, 68, 0.18);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.4);
}

.badge-info, .badge-superseded, .badge-low {
    background: rgba(59, 130, 246, 0.18);
    color: #60a5fa;
    border: 1px solid rgba(59, 130, 246, 0.4);
}

.badge-purple {
    background: rgba(139, 92, 246, 0.2);
    color: #c4b5fd;
    border: 1px solid rgba(139, 92, 246, 0.4);
}

/* Terminal log viewer */
.log-terminal {
    background: #020617;
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 12px;
    padding: 14px 16px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.65;
    max-height: 460px;
    overflow-y: auto;
}

.log-line {
    border-bottom: 1px solid rgba(30, 41, 59, 0.6);
    padding: 3px 0;
    word-break: break-word;
}

/* Avatar Circle */
.avatar-circle {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    color: #ffffff;
    font-weight: 800;
    letter-spacing: 0.03em;
    flex-shrink: 0;
}

/* Pipeline Stepper */
.stepper-wrap {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    margin: 12px 0 18px 0;
}

.step-pill {
    flex: 1;
    min-width: 105px;
    text-align: center;
    padding: 9px 10px;
    border-radius: 10px;
    font-size: 0.73rem;
    font-weight: 700;
    border: 1px solid rgba(148, 163, 184, 0.18);
    background: rgba(15, 23, 42, 0.7);
    color: #64748b;
}

.step-done {
    background: rgba(16, 185, 129, 0.18);
    border-color: rgba(16, 185, 129, 0.55);
    color: #34d399;
}

.step-active {
    background: rgba(59, 130, 246, 0.24);
    border-color: #3b82f6;
    color: #93c5fd;
    box-shadow: 0 0 12px rgba(59, 130, 246, 0.35);
}

.step-fail {
    background: rgba(239, 68, 68, 0.2);
    border-color: #ef4444;
    color: #fca5a5;
}

.step-rollback {
    background: rgba(245, 158, 11, 0.22);
    border-color: #f59e0b;
    color: #fcd34d;
}

/* Small metadata tag */
.meta-mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    color: #93c5fd;
    background: rgba(30, 41, 59, 0.8);
    padding: 2px 7px;
    border-radius: 6px;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #2563eb 0%, #7c3aed 100%);
    border: none;
    color: white;
    font-weight: 600;
    border-radius: 10px;
}
div.stButton > button[kind="primary"]:hover {
    opacity: 0.92;
}
</style>
"""


def inject_css() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def badge_html(text: str, variant: Optional[str] = None) -> str:
    cls = (variant or text).lower().replace(" ", "_").replace("-", "_")
    return f'<span class="badge badge-{cls}">{text}</span>'


def kpi_card(label: str, value: str, sub: str = "") -> str:
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'{sub_html}'
        f'</div>'
    )


def initials_from_name(name: str) -> str:
    parts = [p for p in name.strip().split() if p]
    if not parts:
        return "U"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def avatar_html(name: str, color: str, size: int = 48) -> str:
    init = initials_from_name(name)
    fs = max(12, int(size * 0.38))
    return (
        f'<div class="avatar-circle" '
        f'style="width:{size}px;height:{size}px;background:{color};font-size:{fs}px;">'
        f'{init}</div>'
    )


def render_pipeline_stepper(states: List[str], active_index: int, final_status: str) -> None:
    pills = []
    for idx, state in enumerate(states):
        cls = "step-pill"
        icon = "○"
        if final_status == "ROLLED_BACK" and idx == active_index:
            cls += " step-rollback"
            icon = "↩"
        elif final_status in ("FAILED", "CIRCUIT_BREAKER_TRIPPED") and idx == active_index:
            cls += " step-fail"
            icon = "✖"
        elif final_status == "SUCCEEDED" and idx <= active_index:
            cls += " step-done"
            icon = "✔"
        elif idx < active_index:
            cls += " step-done"
            icon = "✔"
        elif idx == active_index:
            cls += " step-active"
            icon = "●"
        pills.append(f'<div class="{cls}">{icon} {state}</div>')
    st.markdown(f'<div class="stepper-wrap">{"".join(pills)}</div>', unsafe_allow_html=True)
