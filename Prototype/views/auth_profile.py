"""SCR-0 Auth / Login & User Profile Management (C2 Identity & Session, C3 RBAC)."""

from __future__ import annotations

import json
import re
from typing import Any, Dict

import pandas as pd
import streamlit as st

from state import (
    AVATAR_COLORS,
    LLM_PROVIDERS,
    ROLE_PERMISSIONS,
    get_current_user,
    log_audit,
    make_fake_jwt,
    new_id,
    now_iso,
)
from ui_components import avatar_html, badge_html, kpi_card


def _validate_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))


def _create_profile_form(key_prefix: str = "create", auto_login: bool = True) -> None:
    st.markdown("#### Create New User Profile")
    st.caption(
        "Creates a local frontend-only profile with tenant organization membership, RBAC role, "
        "and preferred AI provider (simulated C2 Identity & C3 Tenancy)."
    )
    with st.form(f"{key_prefix}_profile_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        with c1:
            full_name = st.text_input("Full Name *", placeholder="e.g., Karim Mohamed")
            username = st.text_input("Username *", placeholder="e.g., karim-dev")
            email = st.text_input("Email *", placeholder="e.g., karim@aast.edu")
            github_handle = st.text_input("GitHub Handle", placeholder="e.g., @karim-gh")
        with c2:
            org = st.text_input("Organization *", value="AASTMT Smart Village Lab")
            role = st.selectbox("RBAC Role (C3) *", ["Owner", "Maintainer", "Viewer"], index=0)
            persona = st.selectbox(
                "User Persona (SRS Table 4.1)",
                [
                    "Novice Developer / Student",
                    "Startup Full-Stack Engineer",
                    "Platform Administrator / DevOps Lead",
                ],
            )
            preferred_llm = st.selectbox("Preferred LLM Engine (A4)", LLM_PROVIDERS)

        bio = st.text_area("Short Bio", placeholder="Tell us about your team or graduation project...", height=80)
        c3, c4 = st.columns([1, 2])
        with c3:
            avatar_color = st.selectbox("Avatar Color", AVATAR_COLORS, format_func=lambda c: f"Color {c}")
        with c4:
            avatar_upload = st.file_uploader(
                "Upload Avatar Image (optional)",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"{key_prefix}_avatar_upload",
            )

        submitted = st.form_submit_button("✨ Create Profile", type="primary", use_container_width=True)

    if submitted:
        errs = []
        if not full_name.strip():
            errs.append("Full Name is required.")
        clean_user = username.strip().lower().replace(" ", "-")
        if not clean_user:
            errs.append("Username is required.")
        elif any(p["username"].lower() == clean_user for p in st.session_state.profiles):
            errs.append(f"Username `{clean_user}` already exists.")
        if not _validate_email(email):
            errs.append("Please enter a valid email address.")
        if not org.strip():
            errs.append("Organization is required.")

        if errs:
            for e in errs:
                st.error(e)
            return

        new_profile: Dict[str, Any] = {
            "id": new_id("usr"),
            "full_name": full_name.strip(),
            "username": clean_user,
            "github_handle": github_handle.strip() or f"@{clean_user}",
            "email": email.strip(),
            "org": org.strip(),
            "role": role,
            "persona": persona,
            "bio": bio.strip() or "No bio provided yet.",
            "avatar_color": avatar_color,
            "avatar_bytes": avatar_upload.getvalue() if avatar_upload else None,
            "preferred_llm": preferred_llm,
            "created_at": now_iso(),
            "last_login": now_iso(),
            "uploads_count": 0,
        }
        st.session_state.profiles.append(new_profile)
        log_audit("PROFILE_CREATED", clean_user, f"Role={role}, Org={org.strip()}")
        st.success(f"Profile created successfully for **{new_profile['full_name']}** (`@{clean_user}`)!")

        if auto_login:
            st.session_state.authenticated = True
            st.session_state.current_user_id = new_profile["id"]
            st.session_state.active_llm_provider = preferred_llm
            st.session_state.active_page = "My Profile"
            log_audit("USER_LOGIN", clean_user, "Signed in automatically after profile creation")
            st.rerun()


def render_login_page() -> None:
    """SCR-0: Branded Welcome, GitHub OAuth 2.0 mock sign-in, and Create Profile."""
    st.markdown(
        """
        <div class="hero-card">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
                <div>
                    <div style="font-size:0.78rem;font-weight:700;color:#93c5fd;letter-spacing:0.08em;text-transform:uppercase;">
                        AASTMT • CCIT Smart Village • Graduation Project Prototype
                    </div>
                    <h1 style="margin:6px 0 8px 0;color:#ffffff;font-size:2.05rem;">
                        🚀 AI-Assisted Autonomous DevOps Platform
                    </h1>
                    <p style="margin:0;color:#cbd5e1;font-size:0.98rem;max-width:740px;">
                        Upload your system or connect a repository — zero Dockerfiles, zero Kubernetes YAML,
                        live Prometheus &amp; Loki observability, deterministic sub-120s auto-rollback, and
                        plain-English AI root-cause diagnostics.
                    </p>
                </div>
                <div>
                    <span class="badge badge-healthy">Frontend Prototype</span>
                    <span class="badge badge-purple" style="margin-left:6px;">36 Modules Modeled</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(kpi_card("Deployment Experience", "Zero YAML", "Auto Dockerfile & K8s synthesis"), unsafe_allow_html=True)
    with k2:
        st.markdown(kpi_card("Self-Healing Target", "≤ 120s", "Deterministic rollback + breaker"), unsafe_allow_html=True)
    with k3:
        st.markdown(kpi_card("AI Safety Guardrail", "Advisory", "Secret-redacted, read-only chat"), unsafe_allow_html=True)
    with k4:
        st.markdown(kpi_card("Tool Licensing Cost", "$0 FOSS", "K3s, NATS, Prometheus, Loki, Ollama"), unsafe_allow_html=True)

    tab_login, tab_create = st.tabs(["🔐 Sign In (GitHub OAuth / Demo Personas)", "✨ Create New Profile"])

    with tab_login:
        left, right = st.columns([1.2, 1])
        with left:
            st.markdown("#### Quick Sign In with Demo Persona")
            st.caption("Choose a pre-seeded profile matching SRS Table 4.1 personas (Owner, Maintainer, Viewer).")
            for p in st.session_state.profiles:
                with st.container():
                    cols = st.columns([0.55, 2.8, 1.1])
                    with cols[0]:
                        if p.get("avatar_bytes"):
                            st.image(p["avatar_bytes"], width=48)
                        else:
                            st.markdown(avatar_html(p["full_name"], p["avatar_color"], 48), unsafe_allow_html=True)
                    with cols[1]:
                        st.markdown(
                            f"**{p['full_name']}** {badge_html(p['role'], 'info' if p['role']=='Maintainer' else ('healthy' if p['role']=='Owner' else 'purple'))}  \n"
                            f"<span style='color:#94a3b8;font-size:0.84rem;'>@{p['username']} • {p['persona']} • {p['email']}</span>",
                            unsafe_allow_html=True,
                        )
                    with cols[2]:
                        if st.button("Sign In →", key=f"login_{p['id']}", type="primary", use_container_width=True):
                            p["last_login"] = now_iso()
                            st.session_state.authenticated = True
                            st.session_state.current_user_id = p["id"]
                            st.session_state.active_llm_provider = p["preferred_llm"]
                            st.session_state.active_page = "Overview"
                            log_audit("USER_LOGIN", p["username"], f"Simulated GitHub OAuth 2.0 login ({p['role']})")
                            st.rerun()
                    st.markdown("<hr style='border-color:rgba(148,163,184,0.12);margin:8px 0;'>", unsafe_allow_html=True)

        with right:
            st.markdown("#### GitHub OAuth 2.0 (Simulated — C2)")
            st.info(
                "In production, clicking below redirects to GitHub's Authorization Code Grant flow "
                "and issues a 15-min RS256 JWT + httpOnly refresh cookie (FR1.1). "
                "This prototype runs **100% frontend-only** with no external backend."
            )
            if st.button("🐙 Sign in with GitHub (Demo Account)", type="primary", use_container_width=True):
                first = st.session_state.profiles[0]
                first["last_login"] = now_iso()
                st.session_state.authenticated = True
                st.session_state.current_user_id = first["id"]
                st.session_state.active_page = "Overview"
                log_audit("GITHUB_OAUTH_LOGIN", first["username"], "OAuth 2.0 state verified; RS256 JWT issued")
                st.rerun()
            st.caption("Want your own profile? Switch to the **Create New Profile** tab above.")

    with tab_create:
        _create_profile_form(key_prefix="onboarding", auto_login=True)


def render_profile_page() -> None:
    """View Profile, Edit Profile, Create New Profile, and Switch Users."""
    user = get_current_user()
    if not user:
        render_login_page()
        return

    st.markdown("## 👤 User Profile & Identity")
    st.caption("Module **C2 Identity & Session** and **C3 Multi-Tenant RBAC** — create, view, edit, and switch profiles.")

    tab_view, tab_edit, tab_create, tab_directory = st.tabs(
        ["🪪 View My Profile", "✏️ Edit Profile", "➕ Create New Profile", "👥 All Profiles & Switcher"]
    )

    with tab_view:
        owned_projects = [pr for pr in st.session_state.projects if pr.get("owner_username") == user["username"]]
        jwt_info = make_fake_jwt(user)

        top_l, top_r = st.columns([2.2, 1])
        with top_l:
            av_col, info_col = st.columns([0.55, 2.6])
            with av_col:
                if user.get("avatar_bytes"):
                    st.image(user["avatar_bytes"], width=86)
                else:
                    st.markdown(avatar_html(user["full_name"], user["avatar_color"], 84), unsafe_allow_html=True)
            with info_col:
                role_var = "healthy" if user["role"] == "Owner" else ("info" if user["role"] == "Maintainer" else "purple")
                st.markdown(
                    f"<h3 style='margin:0;color:#f8fafc;'>{user['full_name']} &nbsp;{badge_html(user['role'], role_var)}</h3>"
                    f"<div style='color:#94a3b8;margin-top:4px;'>@{user['username']} • GitHub: <span class='meta-mono'>{user['github_handle']}</span></div>"
                    f"<div style='color:#cbd5e1;margin-top:6px;font-size:0.9rem;'>{user['bio']}</div>",
                    unsafe_allow_html=True,
                )

            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(kpi_card("Organization", user["org"], "Tenant boundary (C3)"), unsafe_allow_html=True)
            with c2:
                st.markdown(kpi_card("Owned Systems", str(len(owned_projects)), f"{user.get('uploads_count', 0)} uploaded via UI"), unsafe_allow_html=True)
            with c3:
                st.markdown(kpi_card("Preferred LLM", user["preferred_llm"].split(" (")[0], "Pluggable engine (A4)"), unsafe_allow_html=True)

            st.markdown("#### Account Metadata")
            meta_df = pd.DataFrame(
                [
                    {"Field": "User ID", "Value": user["id"]},
                    {"Field": "Email", "Value": user["email"]},
                    {"Field": "Persona", "Value": user["persona"]},
                    {"Field": "Created At", "Value": user["created_at"]},
                    {"Field": "Last Login", "Value": user["last_login"]},
                    {"Field": "Session Token (RS256)", "Value": jwt_info["token_preview"]},
                    {"Field": "Token Expiry", "Value": jwt_info["expires_in"]},
                    {"Field": "Session ID", "Value": jwt_info["session_id"]},
                ]
            )
            st.dataframe(meta_df, use_container_width=True, hide_index=True)

            export_payload = {k: v for k, v in user.items() if k != "avatar_bytes"}
            st.download_button(
                "⬇️ Export Profile JSON",
                data=json.dumps(export_payload, indent=2),
                file_name=f"profile_{user['username']}.json",
                mime="application/json",
            )

        with top_r:
            st.markdown("#### Effective RBAC Permissions")
            st.caption(f"Evaluated by `PermissionService.can()` for **{user['role']}**")
            perms = ROLE_PERMISSIONS.get(user["role"], {})
            for perm_key, allowed in perms.items():
                label = perm_key.replace("_", " ").title()
                icon = "✅" if allowed else "🚫"
                color = "#34d399" if allowed else "#f87171"
                st.markdown(
                    f"<div style='display:flex;justify-content:space-between;padding:6px 10px;"
                    f"border-bottom:1px solid rgba(148,163,184,0.12);font-size:0.86rem;'>"
                    f"<span>{label}</span><span style='color:{color};font-weight:700;'>{icon}</span></div>",
                    unsafe_allow_html=True,
                )

            st.markdown("#### My Systems")
            if owned_projects:
                for pr in owned_projects:
                    st.markdown(
                        f"- **{pr['name']}** {badge_html(pr['status'])} (`{pr['stack'].split(' ')[0]}`)",
                        unsafe_allow_html=True,
                    )
            else:
                st.caption("You haven't uploaded any systems yet.")
                if st.button("📤 Upload Your First System", type="primary", use_container_width=True):
                    st.session_state.active_page = "Upload System"
                    st.rerun()

    with tab_edit:
        st.markdown("#### Edit Current Profile")
        with st.form("edit_profile_form"):
            c1, c2 = st.columns(2)
            with c1:
                new_name = st.text_input("Full Name", value=user["full_name"])
                new_email = st.text_input("Email", value=user["email"])
                new_gh = st.text_input("GitHub Handle", value=user["github_handle"])
            with c2:
                new_org = st.text_input("Organization", value=user["org"])
                new_role = st.selectbox(
                    "Role (C3 RBAC)",
                    ["Owner", "Maintainer", "Viewer"],
                    index=["Owner", "Maintainer", "Viewer"].index(user["role"]),
                )
                new_llm = st.selectbox(
                    "Preferred LLM Provider",
                    LLM_PROVIDERS,
                    index=LLM_PROVIDERS.index(user["preferred_llm"]) if user["preferred_llm"] in LLM_PROVIDERS else 0,
                )
            new_bio = st.text_area("Bio", value=user["bio"], height=90)
            new_color = st.selectbox(
                "Avatar Color",
                AVATAR_COLORS,
                index=AVATAR_COLORS.index(user["avatar_color"]) if user["avatar_color"] in AVATAR_COLORS else 0,
            )
            new_avatar = st.file_uploader("Update Avatar Image", type=["png", "jpg", "jpeg", "webp"], key="edit_avatar_up")
            save = st.form_submit_button("💾 Save Profile Changes", type="primary", use_container_width=True)

        if save:
            if not new_name.strip():
                st.error("Full name cannot be empty.")
            elif not _validate_email(new_email):
                st.error("Invalid email format.")
            else:
                user["full_name"] = new_name.strip()
                user["email"] = new_email.strip()
                user["github_handle"] = new_gh.strip()
                user["org"] = new_org.strip()
                user["role"] = new_role
                user["preferred_llm"] = new_llm
                user["bio"] = new_bio.strip()
                user["avatar_color"] = new_color
                if new_avatar:
                    user["avatar_bytes"] = new_avatar.getvalue()
                st.session_state.active_llm_provider = new_llm
                log_audit("PROFILE_UPDATED", user["username"], f"Updated profile (role={new_role})")
                st.success("Profile updated successfully!")
                st.rerun()

    with tab_create:
        _create_profile_form(key_prefix="inapp", auto_login=False)

    with tab_directory:
        st.markdown("#### Directory & Active Profile Switcher")
        st.caption("Switch between profiles to test multi-tenant RBAC permissions (`Owner` vs `Maintainer` vs `Viewer`).")
        for p in st.session_state.profiles:
            is_active = p["id"] == user["id"]
            c_av, c_info, c_act = st.columns([0.5, 3.0, 1.1])
            with c_av:
                if p.get("avatar_bytes"):
                    st.image(p["avatar_bytes"], width=48)
                else:
                    st.markdown(avatar_html(p["full_name"], p["avatar_color"], 48), unsafe_allow_html=True)
            with c_info:
                active_tag = badge_html("ACTIVE", "healthy") if is_active else ""
                st.markdown(
                    f"**{p['full_name']}** {badge_html(p['role'], 'info')} {active_tag}  \n"
                    f"<span style='color:#94a3b8;font-size:0.84rem;'>@{p['username']} • {p['email']} • {p['org']}</span>",
                    unsafe_allow_html=True,
                )
            with c_act:
                if not is_active:
                    if st.button("Switch User", key=f"switch_{p['id']}", use_container_width=True):
                        p["last_login"] = now_iso()
                        st.session_state.current_user_id = p["id"]
                        st.session_state.active_llm_provider = p["preferred_llm"]
                        log_audit("PROFILE_SWITCHED", p["username"], f"Switched session to {p['username']} ({p['role']})")
                        st.rerun()
                else:
                    st.caption("Current session")
            st.markdown("<hr style='border-color:rgba(148,163,184,0.12);margin:8px 0;'>", unsafe_allow_html=True)
