"""AI-Assisted Autonomous DevOps Platform — Python Frontend-Only Prototype.

Run via:
    ./run.sh
or:
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from state import get_current_user, init_state, log_audit
from ui_components import avatar_html, badge_html, inject_css
from views.auth_profile import render_login_page, render_profile_page
from views.incidents_ai import render_incidents_ai_page
from views.observability import render_observability_page
from views.pipelines import render_pipelines_page
from views.projects import render_overview_page, render_upload_page
from views.settings_admin import render_settings_page

st.set_page_config(
    page_title="AI-Assisted Autonomous DevOps Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()
init_state()

NAV_ITEMS = [
    ("Overview", "📊 Overview"),
    ("Upload System", "📤 Upload System"),
    ("Pipelines & Releases", "🚀 Pipelines & Releases"),
    ("Logs & Observability", "📈 Logs & Observability"),
    ("Incidents & AI", "🧠 Incidents & AI"),
    ("My Profile", "👤 My Profile"),
    ("Settings & Admin", "⚙️ Settings & Admin"),
]


def render_sidebar() -> None:
    user = get_current_user()
    with st.sidebar:
        st.markdown(
            """
            <div style="padding:4px 0 12px 0;border-bottom:1px solid rgba(148,163,184,0.16);margin-bottom:14px;">
                <div style="font-size:1.08rem;font-weight:800;color:#f8fafc;">🚀 AutoDevOps AI</div>
                <div style="font-size:0.74rem;color:#64748b;margin-top:2px;">Frontend Prototype • AASTMT CCIT</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if user:
            c1, c2 = st.columns([0.5, 2.0])
            with c1:
                if user.get("avatar_bytes"):
                    st.image(user["avatar_bytes"], width=40)
                else:
                    st.markdown(avatar_html(user["full_name"], user["avatar_color"], 40), unsafe_allow_html=True)
            with c2:
                st.markdown(
                    f"<div style='font-size:0.86rem;font-weight:700;color:#f1f5f9;'>{user['full_name']}</div>"
                    f"<div style='font-size:0.74rem;color:#94a3b8;'>@{user['username']} • {badge_html(user['role'], 'info')}</div>",
                    unsafe_allow_html=True,
                )
            st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

            st.markdown("<div style='font-size:0.7rem;color:#64748b;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;'>Navigation</div>", unsafe_allow_html=True)
            for key, label in NAV_ITEMS:
                btn_type = "primary" if st.session_state.active_page == key else "secondary"
                if st.button(label, key=f"nav_{key}", type=btn_type, use_container_width=True):
                    st.session_state.active_page = key
                    st.rerun()

            st.markdown("<hr style='border-color:rgba(148,163,184,0.14);margin:14px 0;'>", unsafe_allow_html=True)
            st.caption(
                f"Projects: **{len(st.session_state.projects)}**  \n"
                f"Profiles: **{len(st.session_state.profiles)}**  \n"
                f"LLM: **{st.session_state.active_llm_provider.split(' (')[0]}**"
            )
            if st.button("🚪 Sign Out / Switch Account", use_container_width=True):
                log_audit("USER_LOGOUT", user["username"], "Session ended")
                st.session_state.authenticated = False
                st.session_state.current_user_id = None
                st.rerun()
        else:
            st.info("Sign in or create a new profile to explore all platform modules.")


def main() -> None:
    render_sidebar()

    if not st.session_state.authenticated or not get_current_user():
        render_login_page()
        return

    page = st.session_state.active_page
    if page == "Overview":
        render_overview_page()
    elif page == "Upload System":
        render_upload_page()
    elif page == "Pipelines & Releases":
        render_pipelines_page()
    elif page == "Logs & Observability":
        render_observability_page()
    elif page == "Incidents & AI":
        render_incidents_ai_page()
    elif page == "My Profile":
        render_profile_page()
    elif page == "Settings & Admin":
        render_settings_page()
    else:
        render_overview_page()


if __name__ == "__main__":
    main()
