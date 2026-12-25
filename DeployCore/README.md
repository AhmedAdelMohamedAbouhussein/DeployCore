# DeployCore

**AI-Assisted Autonomous DevOps Platform**  
Arab Academy for Science, Technology, and Maritime Transport (AASTMT) — CCIT, Smart Village  
**Supervisor:** Dr. Ahmed Abd Elalim

## Team
- **Ahmed Adel** — Delivery Pipeline & Kubernetes (`pipeline-worker`, `cluster-agent`)
- **Omar Wael** — Core Platform & Security (`control-api`: identity, tenancy, projects, GitHub, secrets, ledger)
- **Mohamed El Hosany** — Observability, Infrastructure & AI (`telemetry-gateway`, `ai-service`, `platform/`)
- **Ahmed Tarek** — Frontend (`web`: F0–F6)

## Architecture
Modular monolith-first design organized into **36 modules** across **6 deployable units**:

| Unit | Path | Purpose |
|---|---|---|
| `web` | `apps/web/` | React + TypeScript + Vite dashboard (F0–F6) |
| `control-api` | `apps/control-api/` | Core platform, RBAC, secrets, GitHub, ledger, incidents, realtime |
| `pipeline-worker` | `apps/pipeline-worker/` | Orchestrator, stack detector, build provider, manifest renderer |
| `cluster-agent` | `apps/cluster-agent/` | In-cluster manifest applier & deterministic health/rollback controller |
| `ai-service` | `apps/ai-service/` | Python (FastAPI) context builder, LLM gateway, diagnostics & chat |
| `telemetry-gateway` | `apps/telemetry-gateway/` | Tenant-scoped Prometheus/Loki query proxy & Grafana dashboards |

## Repository Layout
```text
DeployCore/
├── contracts/          # Frozen OpenAPI 3.1, NATS event JSON Schemas, ProjectConfig/StackProfile
├── apps/               # 6 deployable units
├── platform/           # Docker Compose, K3s bootstrap, observability configs, Helm charts
├── test/               # E2E tests, seeded failure-lab apps, D2 fixture repos
├── docs/               # ADRs and runbooks
├── .github/            # CI workflows and PR template
├── CODEOWNERS
└── Makefile
```

## Build Order (Wave-by-Wave)
- [x] **Step 1:** Monorepo skeleton & repository setup
- [x] **Step 2:** Freeze `contracts/` (`v0.1`: event envelope, `ProjectConfig`, `StackProfile`, OpenAPI stubs)
- [x] **Step 3:** Local stack (`make up`: PostgreSQL 16, Redis 7, NATS JetStream, optional Ollama)

## Local Quick Start
```bash
cd DeployCore
cp .env.example .env
make up          # Starts PostgreSQL 16, Redis 7, NATS JetStream
# make up-ai     # Optional: also starts Ollama on port 11434
make status      # Verify containers are healthy
```
*(No `make` on Windows? Run `docker compose -f platform/compose/docker-compose.yml up -d` directly.)*
- [x] **Wave 1 (Foundations):** `C1`, `C2`, `C6`, `F0`, `D5`, `O1`, `O2`, `P1`, `P2`, `A3`, `A4`
- [x] **Wave 2 (Backbone):** `C3`, `C5`, `D7`, `D6`, `D4`, `O3`, `O5`, `C7`, `C8`, `A1`
- [x] **Wave 3 (Pipeline Core):** `C4`, `F6`, `D2`, `D3`, `D8`, `O4`, `F3`, `A2`
- [ ] **Wave 4 (Integration):** `D1`, `A5`, `F1`, `F4`
- [ ] **Wave 5 (Experience):** `F2`, `A6`, `F5`

## Working Rules
- `main` is protected; every change goes through a Pull Request.
- **Contracts before code:** Changes under `contracts/` require review from all affected consumers.
- **Stub-first:** Never wait for a teammate's module; develop against frozen contracts and stubs.
- **No plaintext secrets:** Never commit `.env` files, tokens, or credentials.
