# AI-Assisted Autonomous DevOps Platform — Python Frontend-Only Prototype

A **Streamlit** frontend-only prototype implementing the core screens, workflows, and SRS features of the **AI-Assisted Autonomous DevOps Platform** (AASTMT — College of Computing and Information Technology, Smart Village).

> **Note:** This prototype is strictly **frontend-only** (no backend API, database, or Kubernetes cluster required). All data lives in your active browser session (`st.session_state`).

## Quick Start

### Using the Bash Script (Git Bash / WSL / macOS / Linux)
```bash
cd Prototype
bash run.sh
```
(Or make it executable once: `chmod +x run.sh && ./run.sh`)

### Or Manually (Windows PowerShell)
```powershell
cd Prototype
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

## Implemented Features Mapped to SRS

| Feature / Screen | SRS Modules | What You Can Do |
|---|---|---|
| **Login & GitHub OAuth Mock** | `SCR-0`, `C2`, `FR1.1` | Sign in with demo personas (`Owner`, `Maintainer`, `Viewer`) or mock GitHub OAuth |
| **Create, View, Edit & Switch Profiles** | `C2`, `C3`, `FR1.2` | Create new user profiles (with avatar upload/color, org, role, persona, LLM preference), view RS256 session metadata & effective RBAC permissions, export profile JSON, switch users live |
| **Upload Your System** | `F1`, `C4`, `D2`, `D5` | Upload `.zip` archives or source files (`package.json`, `.js`, `.py`, `.java`, etc.), see real stack detection, receive an explicit **`Upload Successful!`** confirmation, inspect auto-synthesized non-root Dockerfile & Kubernetes YAML, and deploy immediately |
| **Connect GitHub Repo** | `C5`, `FR2.1` | One-click repository connection & simulated webhook registration |
| **Projects Overview** | `SCR-1`, `F1` | Single-pane dashboard with KPIs, health badges, filters, and quick navigation |
| **Live Pipeline & Release Ledger** | `SCR-2`, `D1`, `D4`, `D7`, `D8` | Animated state machine (`QUEUED → DETECTING → BUILDING → RENDERING → DEPLOYING → VERIFYING → SUCCEEDED`), simulated crash & deterministic auto-rollback (`≤ 120s`), anti-loop circuit breaker test, Trivy scan summary, manual rollback |
| **Logs & Grafana-Style Metrics** | `SCR-3`, `SCR-4`, `O1–O5` | Tenant-scoped Plotly charts (CPU, RAM, 5xx error rate, p95 latency/rps), live log viewer with **Alloy secret redaction toggle**, Alertmanager rule simulation |
| **Incidents, AI Diagnostics & Chat** | `SCR-5`, `A1–A6`, `F5` | Root-cause diagnosis cards with `<LOG_DATA>` evidence, confidence gauge, fix steps, JSON export, thumbs up/down feedback, **all 15 seeded failure scenarios (TC-01 to TC-15)**, and **read-only AI chat assistant with FR9.2 mutation guardrail** |
| **Secrets Vault, Guardrails & Audit Log** | `SCR-6`, `C6`, `C7`, `A4`, `D8` | Write-only AES-256-GCM envelope encryption simulator, pluggable LLM switcher (Ollama/OpenAI/Gemini), auto-heal guardrails, immutable audit log with correlation IDs, architecture diagrams |
