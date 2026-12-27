"""SCR-1 Projects Overview & Upload/Connect System Wizard (F1, C4, C5, D2, D5)."""

from __future__ import annotations

import hashlib
import re
import time
import uuid
from typing import Any, Dict

import streamlit as st

from state import (
    DEMO_GITHUB_REPOS,
    can,
    detect_stack_from_files,
    get_current_user,
    log_audit,
    new_corr_id,
    new_id,
    now_iso,
    synthesize_dockerfile,
    synthesize_k8s_manifests,
)
from ui_components import badge_html, kpi_card


def _fmt_bytes(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.2f} MB"


def _slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9\-]", "-", name.lower().strip()).strip("-") or f"system-{uuid.uuid4().hex[:5]}"


def render_overview_page() -> None:
    """SCR-1: Projects Overview — Single Pane of Glass."""
    user = get_current_user()
    projects = st.session_state.projects
    healthy_count = sum(1 for p in projects if p["status"] == "HEALTHY")
    rolled_count = sum(1 for p in projects if p["status"] == "ROLLED_BACK")
    open_incidents = sum(1 for i in st.session_state.incidents if i["status"] in ("OPEN", "MITIGATED"))

    h_left, h_right = st.columns([3, 1.1])
    with h_left:
        st.markdown("## 📊 Projects Overview")
        st.caption(
            f"Welcome back, **{user['full_name']}** (`{user['role']}`) — "
            f"Organization: **{user['org']}** • Unified Single Pane of Glass (F0–F6)"
        )
    with h_right:
        if st.button("📤 Upload System", type="primary", use_container_width=True):
            st.session_state.active_page = "Upload System"
            st.rerun()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(kpi_card("Active Systems", str(len(projects)), f"{healthy_count} healthy / {rolled_count} auto-healed"), unsafe_allow_html=True)
    with k2:
        st.markdown(kpi_card("Avg Rollback MTTR", "51s", "Target ≤ 120s (G5 / NFR4.1)"), unsafe_allow_html=True)
    with k3:
        st.markdown(kpi_card("Active Incidents", str(open_incidents), "AI advisory diagnostics ready"), unsafe_allow_html=True)
    with k4:
        st.markdown(kpi_card("Tool Licensing Cost", "$0 / mo", "100% open-source stack (NFR2.1)"), unsafe_allow_html=True)

    st.markdown("### Managed Applications")
    search = st.text_input("Filter projects by name or stack", placeholder="Search e.g. node, campus, orders...")
    filtered = [
        p for p in projects
        if not search.strip() or search.lower() in p["name"].lower() or search.lower() in p["stack"].lower()
    ]

    if not filtered:
        st.info("No matching projects found. Upload a system or clear the filter.")
        return

    for pr in filtered:
        st.markdown(
            f"""
            <div class="project-card">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                    <div>
                        <span style="font-size:1.12rem;font-weight:700;color:#f8fafc;">{pr['name']}</span>
                        &nbsp;{badge_html(pr['status'])}
                        &nbsp;{badge_html(pr['source_type'], 'purple' if pr['source_type']=='System Upload' else 'info')}
                    </div>
                    <div style="font-size:0.8rem;color:#94a3b8;">
                        Namespace: <span class="meta-mono">{pr['namespace']}</span>
                        &nbsp;•&nbsp; Commit: <span class="meta-mono">{pr['last_commit']}</span>
                    </div>
                </div>
                <div style="display:flex;gap:22px;flex-wrap:wrap;margin-top:10px;font-size:0.84rem;color:#cbd5e1;">
                    <span><b>Stack:</b> {pr['stack']}</span>
                    <span><b>Port:</b> {pr['port']}</span>
                    <span><b>Replicas:</b> {pr['replicas']}</span>
                    <span><b>CPU:</b> {pr['cpu_pct']}%</span>
                    <span><b>RAM:</b> {pr['mem_mb']}/{pr['mem_limit_mb']} MiB</span>
                    <span><b>5xx:</b> {pr['err_5xx_pct']}%</span>
                    <span><b>Auto-Heal:</b> {'ON ✅' if pr['auto_heal'] else 'PAUSED ⏸️'}</span>
                </div>
                <div style="margin-top:8px;font-size:0.78rem;color:#64748b;">
                    Live URL: <span style="color:#60a5fa;">{pr['live_url']}</span> • Owner: @{pr['owner_username']} • Last Deploy: {pr['last_deploy']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        b1, b2, b3, b4, b5 = st.columns(5)
        with b1:
            if st.button("🚀 Pipeline", key=f"ov_pipe_{pr['id']}", use_container_width=True):
                st.session_state.selected_project_id = pr["id"]
                st.session_state.active_page = "Pipelines & Releases"
                st.rerun()
        with b2:
            if st.button("📜 Logs", key=f"ov_logs_{pr['id']}", use_container_width=True):
                st.session_state.selected_project_id = pr["id"]
                st.session_state.active_page = "Logs & Observability"
                st.rerun()
        with b3:
            if st.button("📈 Metrics", key=f"ov_met_{pr['id']}", use_container_width=True):
                st.session_state.selected_project_id = pr["id"]
                st.session_state.active_page = "Logs & Observability"
                st.rerun()
        with b4:
            if st.button("🧠 AI View", key=f"ov_ai_{pr['id']}", use_container_width=True):
                st.session_state.selected_project_id = pr["id"]
                st.session_state.active_page = "Incidents & AI"
                st.rerun()
        with b5:
            if can("delete_project"):
                if st.button("🗑️ Delete", key=f"ov_del_{pr['id']}", use_container_width=True):
                    st.session_state.projects = [x for x in st.session_state.projects if x["id"] != pr["id"]]
                    if st.session_state.selected_project_id == pr["id"] and st.session_state.projects:
                        st.session_state.selected_project_id = st.session_state.projects[0]["id"]
                    log_audit("PROJECT_DELETED", pr["name"], f"Removed project & tenant namespace {pr['namespace']}")
                    st.toast(f"Deleted {pr['name']}")
                    st.rerun()
            else:
                st.button("🔒 Delete", key=f"ov_del_dis_{pr['id']}", disabled=True, use_container_width=True)


def render_upload_page() -> None:
    """Upload Your System / Connect GitHub Repo with real file inspection & Upload Successful confirmation."""
    user = get_current_user()
    st.markdown("## 📤 Upload Your System")
    st.caption(
        "Upload your application files or `.zip` archive directly, or connect a GitHub repository. "
        "The platform runs **D2 Stack Detection** and **D5 Zero-YAML Manifest Synthesis** automatically."
    )

    if not can("upload_project"):
        st.warning(
            f"Your current RBAC role is **{user['role']}** (`C3 Tenancy & RBAC`). "
            "Viewers have read-only access and cannot upload or deploy systems. "
            "Switch to an `Owner` or `Maintainer` profile under **My Profile → All Profiles** to test uploads."
        )
        return

    # Show persistent last upload success confirmation banner if user just uploaded
    last = st.session_state.get("last_upload_result")
    if last:
        st.markdown(
            f"""
            <div class="upload-success-banner">
                <h3>✅ Upload Successful!</h3>
                <div style="color:#d1fae5;font-size:0.95rem;">
                    Your system <b>{last['name']}</b> was uploaded, verified, and provisioned into tenant namespace
                    <span class="meta-mono">{last['namespace']}</span> without writing any YAML.
                </div>
                <div style="margin-top:10px;display:flex;gap:18px;flex-wrap:wrap;font-size:0.82rem;color:#a7f3d0;">
                    <span><b>Detected Stack:</b> {last['stack']}</span>
                    <span><b>Files:</b> {last['file_count']} ({last['size_label']})</span>
                    <span><b>SHA-256:</b> {last['sha256']}</span>
                    <span><b>Confidence:</b> {int(last['confidence']*100)}%</span>
                    <span><b>Correlation ID:</b> {last['corr_id']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        col_a, col_b, col_c = st.columns([1.2, 1.2, 1.2])
        with col_a:
            if st.button("🚀 Open Live Pipeline", type="primary", use_container_width=True):
                st.session_state.selected_project_id = last["project_id"]
                st.session_state.active_page = "Pipelines & Releases"
                st.rerun()
        with col_b:
            if st.button("📊 View in Projects Overview", use_container_width=True):
                st.session_state.active_page = "Overview"
                st.rerun()
        with col_c:
            if st.button("✖ Dismiss Banner", use_container_width=True):
                st.session_state.last_upload_result = None
                st.rerun()

        with st.expander("🔍 Advanced (Optional): Inspect Auto-Synthesized Dockerfile & Kubernetes YAML"):
            st.caption("End users never need to touch these files — generated automatically by **D2** & **D5**.")
            t1, t2 = st.tabs(["Generated Dockerfile (D2)", "Generated Kubernetes Manifests (D5)"])
            with t1:
                st.code(last["dockerfile"], language="dockerfile")
            with t2:
                st.code(last["manifests"], language="yaml")

    tab_upload, tab_github = st.tabs(["📦 Upload Local System / Files", "🐙 Connect GitHub Repository (FR2.1)"])

    with tab_upload:
        st.markdown("#### Drag & Drop Your System Package or Source Files")
        st.info(
            "Supports `.zip`, `.tar`, `.gz`, `.js`, `.ts`, `.json` (including `package.json`), "
            "`.py`, `.java`, `Dockerfile`, `.txt`, and config files. For a quick test, upload any `.zip` "
            "or even a single `package.json` / `.py` / `.js` file!"
        )

        uploaded_files = st.file_uploader(
            "Choose your system archive or source files",
            accept_multiple_files=True,
            key="system_file_uploader",
            help="Frontend-only prototype: files are inspected in memory inside your browser session and never sent to an external server.",
        )

        c1, c2 = st.columns(2)
        with c1:
            default_proj_name = ""
            if uploaded_files:
                base = uploaded_files[0].name.rsplit(".", 1)[0]
                default_proj_name = _slugify(base)
            project_name = st.text_input(
                "System / Project Name *",
                value=default_proj_name,
                placeholder="e.g., my-capstone-api",
            )
            branch = st.text_input("Tracked Branch", value="main")
        with c2:
            env_port_override = st.number_input("Port Override (0 = Auto-Detect)", min_value=0, max_value=65535, value=0)
            replicas = st.slider("Initial Replicas", min_value=1, max_value=5, value=2)
            auto_heal = st.checkbox("Enable Deterministic Auto-Rollback (D8)", value=True)

        if uploaded_files:
            stack = detect_stack_from_files(uploaded_files, fallback_name=project_name or "uploaded-system")
            final_port = int(env_port_override) if env_port_override > 0 else int(stack["port"])
            stack["port"] = final_port

            st.markdown("#### Live Pre-Upload Stack Detection (Module D2)")
            sc1, sc2, sc3, sc4 = st.columns(4)
            with sc1:
                st.markdown(kpi_card("Detected Runtime", stack["runtime"].split(" (")[0], stack["runtime"]), unsafe_allow_html=True)
            with sc2:
                st.markdown(kpi_card("Files Inspected", str(stack["file_count"]), _fmt_bytes(stack["total_size_bytes"])), unsafe_allow_html=True)
            with sc3:
                st.markdown(kpi_card("Start Command", f"Port {final_port}", stack["start_cmd"][:32]), unsafe_allow_html=True)
            with sc4:
                st.markdown(kpi_card("Confidence", f"{int(stack['confidence']*100)}%", "Existing Dockerfile" if stack["has_dockerfile"] else "Auto-generated Dockerfile"), unsafe_allow_html=True)

            with st.expander("Preview Uploaded Files"):
                st.write(stack["files_detected"])

            if not stack["mvp_native"]:
                st.caption("ℹ️ Note: SRS MVP natively targets Node.js; Python/Java/other stacks are supported in this prototype preview as roadmap extensions.")

        if st.button("⬆️ Upload & Deploy System", type="primary", use_container_width=True, key="btn_upload_system"):
            if not uploaded_files:
                st.error("Please select at least one file or `.zip` archive of your system before uploading.")
                return
            slug = _slugify(project_name or uploaded_files[0].name.rsplit(".", 1)[0])
            stack = detect_stack_from_files(uploaded_files, fallback_name=slug)
            final_port = int(env_port_override) if env_port_override > 0 else int(stack["port"])
            stack["port"] = final_port

            with st.status("Uploading & provisioning your system...", expanded=True) as status_box:
                st.write("1/4 Verifying uploaded archive integrity (SHA-256)...")
                time.sleep(0.35)
                st.write(f"2/4 Running D2 Stack Detection → **{stack['runtime']}**")
                time.sleep(0.35)
                st.write("3/4 Synthesizing hardened non-root Dockerfile & Kubernetes manifests (Zero YAML)...")
                time.sleep(0.35)
                st.write("4/4 Provisioning tenant namespace, Prometheus scrape target, Loki labels & Grafana dashboard...")
                time.sleep(0.35)
                status_box.update(label="Upload Successful!", state="complete", expanded=False)

            commit_sha = stack["sha256"][:7]
            proj_id = new_id("proj")
            namespace = f"app-{slug[:18]}-{uuid.uuid4().hex[:3]}"
            image_uri = f"ghcr.io/{user['username']}/{slug}:{commit_sha}"
            dockerfile = synthesize_dockerfile(stack)
            manifests = synthesize_k8s_manifests(slug, namespace, image_uri, port=final_port, replicas=replicas)
            corr_id = new_corr_id()

            new_proj: Dict[str, Any] = {
                "id": proj_id,
                "name": slug,
                "repo_url": f"Local Upload ({uploaded_files[0].name})",
                "source_type": "System Upload",
                "branch": branch.strip() or "main",
                "namespace": namespace,
                "live_url": f"https://{slug}.autodevops.local",
                "stack": stack["runtime"],
                "port": final_port,
                "replicas": replicas,
                "status": "HEALTHY",
                "auto_heal": auto_heal,
                "owner_username": user["username"],
                "last_commit": commit_sha,
                "last_deploy": now_iso(),
                "mttr_seconds": 0,
                "rollbacks_30m": 0,
                "circuit_breaker": "CLOSED",
                "cpu_pct": 14.2,
                "mem_mb": 96,
                "mem_limit_mb": 256,
                "rps": 8.5,
                "err_5xx_pct": 0.0,
                "p95_ms": 64,
                "restarts": 0,
                "uploaded_files": stack["files_detected"],
                "trivy_scan": {"critical": 0, "high": 0, "medium": 0, "low": 2},
                "dockerfile": dockerfile,
                "manifests": manifests,
            }

            st.session_state.projects.insert(0, new_proj)
            st.session_state.selected_project_id = proj_id
            user["uploads_count"] = user.get("uploads_count", 0) + 1

            st.session_state.releases.insert(
                0,
                {
                    "id": new_id("rel"),
                    "project_id": proj_id,
                    "revision": 1,
                    "commit": commit_sha,
                    "image_uri": image_uri,
                    "status": "HEALTHY",
                    "last_known_good": True,
                    "trigger": f"Direct Upload ({uploaded_files[0].name})",
                    "deployed_at": now_iso(),
                    "duration_s": 42,
                    "trivy": "0C / 0H / 0M",
                },
            )
            st.session_state.logs.insert(
                0,
                {
                    "ts": now_iso().split(" ")[1],
                    "project_id": proj_id,
                    "level": "INFO",
                    "pod": f"{slug}-v1-init",
                    "msg": f"Upload successful! Detected {stack['runtime']}; health probe /healthz -> 200 OK ({corr_id})",
                },
            )
            st.session_state.pipeline_state = {
                "project_id": proj_id,
                "run_id": new_id("run"),
                "commit": commit_sha,
                "status": "SUCCEEDED",
                "step_index": 6,
                "correlation_id": corr_id,
                "message": f"Uploaded system '{slug}' built, deployed, and verified healthy on {namespace}.",
            }
            st.session_state.last_upload_result = {
                "project_id": proj_id,
                "name": slug,
                "namespace": namespace,
                "stack": stack["runtime"],
                "file_count": stack["file_count"],
                "size_label": _fmt_bytes(stack["total_size_bytes"]),
                "sha256": stack["sha256"],
                "confidence": stack["confidence"],
                "corr_id": corr_id,
                "dockerfile": dockerfile,
                "manifests": manifests,
            }
            log_audit(
                "SYSTEM_UPLOADED",
                slug,
                f"Upload successful ({stack['file_count']} files, {stack['runtime']})",
                corr_id=corr_id,
            )
            st.toast("✅ Upload Successful!", icon="✅")
            st.success("Upload successful! Your system is now live in Projects Overview.")
            st.balloons()
            st.rerun()

    with tab_github:
        st.markdown("#### Connect a GitHub Repository in One Click (C5 GitHub Adapter)")
        st.caption("Simulated OAuth 2.0 repo discovery with automatic HMAC-SHA256 webhook registration (FR2.1 / FR2.2).")
        selected_idx = st.selectbox(
            "Select Repository from Connected GitHub Account",
            range(len(DEMO_GITHUB_REPOS)),
            format_func=lambda i: f"{DEMO_GITHUB_REPOS[i]['repo']}  —  {DEMO_GITHUB_REPOS[i]['stack']}",
        )
        repo_meta = DEMO_GITHUB_REPOS[selected_idx]
        custom_url = st.text_input("Or paste a custom GitHub URL", placeholder="https://github.com/username/repo")
        gh_branch = st.text_input("Branch to track", value=repo_meta["branch"], key="gh_branch")

        if st.button("🔗 Connect Repo & Deploy", type="primary", use_container_width=True):
            repo_url = custom_url.strip() or f"https://github.com/{repo_meta['repo']}"
            raw_name = repo_url.rstrip("/").split("/")[-1].replace(".git", "")
            slug = _slugify(raw_name)
            commit_sha = hashlib.sha1(f"{repo_url}{now_iso()}".encode()).hexdigest()[:7]
            proj_id = new_id("proj")
            namespace = f"app-{slug[:18]}-{uuid.uuid4().hex[:3]}"
            port = int(repo_meta["port"])
            fake_stack = {
                "runtime": repo_meta["stack"],
                "port": port,
                "package_manager": "yarn" if "yarn" in repo_meta["stack"] else "npm",
                "build_cmd": "npm run build",
                "start_cmd": "npm start",
                "health_path": "/healthz",
            }
            dockerfile = synthesize_dockerfile(fake_stack)
            manifests = synthesize_k8s_manifests(slug, namespace, f"ghcr.io/{slug}:{commit_sha}", port=port)
            corr_id = new_corr_id()

            st.session_state.projects.insert(
                0,
                {
                    "id": proj_id,
                    "name": slug,
                    "repo_url": repo_url,
                    "source_type": "GitHub OAuth",
                    "branch": gh_branch,
                    "namespace": namespace,
                    "live_url": f"https://{slug}.autodevops.local",
                    "stack": repo_meta["stack"],
                    "port": port,
                    "replicas": 2,
                    "status": "HEALTHY",
                    "auto_heal": True,
                    "owner_username": user["username"],
                    "last_commit": commit_sha,
                    "last_deploy": now_iso(),
                    "mttr_seconds": 0,
                    "rollbacks_30m": 0,
                    "circuit_breaker": "CLOSED",
                    "cpu_pct": 16.4,
                    "mem_mb": 110,
                    "mem_limit_mb": 256,
                    "rps": 12.1,
                    "err_5xx_pct": 0.0,
                    "p95_ms": 79,
                    "restarts": 0,
                    "uploaded_files": ["package.json", "src/index.js"],
                    "trivy_scan": {"critical": 0, "high": 0, "medium": 1, "low": 4},
                    "dockerfile": dockerfile,
                    "manifests": manifests,
                },
            )
            st.session_state.selected_project_id = proj_id
            st.session_state.last_upload_result = {
                "project_id": proj_id,
                "name": slug,
                "namespace": namespace,
                "stack": repo_meta["stack"],
                "file_count": 12,
                "size_label": "GitHub Webhook",
                "sha256": commit_sha,
                "confidence": 0.96,
                "corr_id": corr_id,
                "dockerfile": dockerfile,
                "manifests": manifests,
            }
            log_audit("GITHUB_REPO_CONNECTED", slug, f"Webhook registered on {gh_branch}; {repo_url}", corr_id=corr_id)
            st.toast("✅ Upload Successful! Repository Connected.", icon="✅")
            st.success("Upload successful! GitHub repository connected and webhook registered.")
            st.rerun()
