# Deliverable 4: Identify Realistic Design Constraints

**Project Title:** AI-Assisted Autonomous DevOps Platform  
**Institution:** Arab Academy for Science, Technology, and Maritime Transport  
**College:** Computing and Information Technology – Smart Village  
**Supervisor:** Dr. Ahmed Abd Elalim  
**Date:** October 2026

---

## Introduction

Engineering design constraints are boundaries within which the solution must be built. They are not optional preferences — they are real-world conditions imposed by the team's resources, the project's security requirements, its target users, and the academic timeline. Identifying constraints early prevents wasted effort and guides every architectural decision.

This deliverable documents all realistic constraints that govern the design and implementation of the AI-Assisted Autonomous DevOps Platform, organized by category.

---

## 1. Resource Constraints

### 1.1 Team Size
- **Constraint:** The platform must be built by exactly **4 developers**.
- **Impact:** A 4-person team cannot operate 29 independent microservices. This directly drove the **modular monolith** architecture — modules that share a lifecycle are grouped into one deployable unit. This reduces operational overhead (deployment, monitoring, debugging) while preserving clean code boundaries for parallel development.
- **Mitigation:** Vertical slice ownership (each member owns their modules end-to-end, including the UI), frozen inter-member contracts in Step 0, and a "stub-first" rule (never wait for a teammate's module; build against the frozen contract and a stub).

### 1.2 Development Timeline
- **Constraint:** The project spans **32 weeks** across two semesters of 16 weeks each (Project 1: W1–W16 covers problem definition, design, and prototype; Project 2: W1–W16 covers implementation, evaluation, and defense). Feature freeze occurs at Project 2 Week 7. The oral defense and final submission are at Project 2 Week 16.
- **Impact:** The total estimated effort is ~166 person-days for the MVP version of all 36 modules, plus 18 person-days for cross-cutting work packages (~184 person-days total for MVP). With 4 team members across 32 weeks, each member has roughly 46 effective working days on implementation — the MVP is tightly scoped.
- **Mitigation:** Every module has a defined **MVP cut** (minimum viable implementation) and a **stretch** tier. Feature freeze at Project 2 Week 7 protects the remaining 9 weeks for evaluation, report writing, and defense preparation.

### 1.3 Hardware and Compute
- **Constraint:** The team shares access to one or more virtual machines for staging and demo; no dedicated GPU cluster is available. Local development uses personal laptops.
- **Impact:** The local LLM (Ollama with Llama 3 or Mistral) must run on CPU or a consumer-grade laptop GPU. This imposes inference latency constraints: AI diagnosis is asynchronous and should not block the UI or the rollback logic.
- **Mitigation:** AI diagnosis is decoupled from the deterministic rollback path (D8 rollback runs independently of A5 diagnosis). A concurrency limit and queue are implemented in the LLM Gateway (A4). A cloud LLM fallback (OpenAI, Gemini) is available for performance-sensitive scenarios.

### 1.4 Budget
- **Constraint:** Zero tool subscription cost. All core platform technologies must be **free and open-source**.
- **Impact:** Rules out paid monitoring (Datadog, New Relic), paid CI/CD (CircleCI paid, Harness), and paid Kubernetes services (EKS, GKE). The platform must be self-hostable.
- **Mitigation:** The entire stack (Kubernetes/K3s, Prometheus, Loki, Grafana, NATS, PostgreSQL, Redis, Ollama) is open-source. Cloud LLM API keys are user-provided and optional (NFR5).

---

## 2. Technical Constraints

### 2.1 Open-Source Technology Stack Only
- **Constraint:** All required technologies must be free, open-source, and well-documented.
- **Rationale:** Ensures the platform is reproducible by the academic panel, deployable by students without budget, and maintainable without vendor dependencies.
- **Accepted technologies:** React/TypeScript/Vite (frontend), Node.js or Spring Boot (backend), Python/FastAPI (AI service), PostgreSQL 16 (database), Redis 7 (cache/fan-out), NATS JetStream (message bus), K3s (Kubernetes), Helm (packaging), Prometheus + Loki + Grafana Alloy + Grafana (observability), Ollama (local LLM).

### 2.2 GitHub as the Only Source Control Provider (MVP)
- **Constraint:** The MVP supports **GitHub only** as the repository and CI provider. GitLab, Bitbucket, and others are out of scope for the MVP.
- **Rationale:** Implementing a generic VCS adapter would consume disproportionate effort. A GitHub App can replace the OAuth token approach in a later iteration.
- **Impact:** The GitHub Adapter (C5) is the single integration point. All repository operations (listing repos, reading files, installing webhooks, verifying signatures, dispatching workflows, posting commit statuses) go through C5.

### 2.3 Single Kubernetes Cluster (MVP)
- **Constraint:** The MVP deploys to exactly **one Kubernetes cluster** (K3s on a shared VM for staging; `kind` for local development).
- **Rationale:** Multi-cluster management (federation, fleet) is a complex operational problem beyond the 32-week program scope.
- **Impact:** The Cluster Agent (D6) manages one cluster. The Manifest Renderer (D5) generates manifests for one cluster topology.

### 2.4 Node.js as the Only Supported Application Stack (MVP)
- **Constraint:** The Stack Detector (D2) generates Dockerfiles for **Node.js (npm and yarn) only** in the MVP. Spring Boot and Python application support are planned post-MVP.
- **Rationale:** Supporting multiple language stacks requires additional Dockerfile templates, fixture repositories, and test coverage. A single stack enables a clean MVP demo.
- **Impact:** The demo and evaluation scenarios use Node.js sample applications.

### 2.5 Contracts Before Code
- **Constraint:** OpenAPI files, event schemas, and database schemas must be **written, reviewed, and frozen** in Step 0 (Weeks 5–9) before any implementation begins.
- **Rationale:** Four developers building in parallel will produce integration failures if API shapes are negotiated ad-hoc. Frozen contracts + stubs ensure everyone can make progress independently.
- **Impact:** No contract file may change without a reviewed pull request approved by every consumer of that contract (enforced via CODEOWNERS).

### 2.6 No Cross-Module Database Access
- **Constraint:** Each module may only access **its own PostgreSQL schema**. No cross-schema JOINs are permitted.
- **Rationale:** Cross-schema coupling is the database equivalent of circular imports — it makes modules impossible to evolve independently or extract into separate services later.
- **Impact:** Each module owner creates and owns their own schema; the database connection role for each module is scoped to that schema only.

### 2.7 Idempotency Everywhere
- **Constraint:** Every webhook receiver and every event consumer must be **idempotent** — processing the same message twice must produce the same result as processing it once.
- **Rationale:** NATS JetStream may deliver a message more than once in failure scenarios. GitHub may deliver the same webhook event twice (using the `X-GitHub-Delivery` header to detect duplicates).
- **Impact:** The GitHub Adapter (C5) maintains a `delivery_log` table for deduplication. The Pipeline Orchestrator (D1) uses row-level locking and checks for existing runs before creating new ones.

---

## 3. Security Constraints

### 3.1 Secrets Must Never Be Stored in Plaintext
- **Constraint:** All secrets — GitHub tokens, project environment variables, registry credentials, and LLM API keys — must be stored using **AES-256-GCM envelope encryption**.
- **Rationale:** A database breach must not expose secrets. Plaintext secrets in a database are a critical vulnerability.
- **Implementation:** The Secrets Service (C6) generates a unique data key per secret, encrypted (wrapped) by a master key held outside the database (as a Kubernetes Sealed Secret). A verification test: a complete database dump must contain no plaintext secret values.

### 3.2 Secrets Must Never Appear in Logs
- **Constraint:** The platform must enforce that no secret value ever appears in any structured log, trace, or event payload.
- **Rationale:** Log shipping to Loki creates a secondary data store that must also be protected.
- **Implementation:** The Secrets Service (C6) provides `encrypt()` and `decrypt()` library functions. A strict logging policy and linting rules prevent raw secret values from entering log statements. The AI Context Builder (A2) applies an additional redaction pass before sending any log content to an LLM.

### 3.3 Cluster API Must Never Be Publicly Exposed
- **Constraint:** The Kubernetes API server must **never** accept inbound connections from the platform's public internet-facing components.
- **Rationale:** Exposing the Kubernetes API to the internet is a critical attack surface. Compromise of any public-facing component would grant an attacker full cluster control.
- **Implementation:** The Cluster Agent (D6) runs inside the cluster and connects **outbound** to the NATS message bus. The cluster API is never exposed. This is enforced at the network level; no inbound ports are opened on the cluster-agent pod.

### 3.4 Tenant Isolation is Mandatory
- **Constraint:** A user or application belonging to one organization must **never** be able to access data, logs, metrics, or Kubernetes resources belonging to another organization.
- **Rationale:** The platform hosts multiple tenants on a shared cluster. A tenant isolation failure is a critical data breach.
- **Implementation:** One Kubernetes namespace per project, with NetworkPolicies set to default-deny. Every metric and log line is labeled with `org` and `project`. The Telemetry Query Service (O5) injects the project label server-side — no user-supplied label overrides are accepted. An automated cross-tenant test is a required acceptance criterion (C3 "Done when" criterion).

### 3.5 AI Must Never Execute Actions
- **Constraint:** The AI system (A5, A6) must be strictly **advisory** — it explains, suggests, and displays. It may never trigger deployments, rollbacks, secret changes, or any other mutating action.
- **Rationale:** LLMs can produce incorrect or manipulated outputs. The platform's self-healing guarantee must be deterministic and independent of AI quality. Allowing an AI to execute actions creates an uncontrollable failure mode.
- **Implementation:** The rollback decision is made by D8 (Health Verifier) based on health checks and alert rules alone. D8 has no dependency on any AI module. The AI service (ai-service) has read-only access to telemetry; it cannot call any mutating API endpoint.

### 3.6 Non-Root Container Execution
- **Constraint:** All Docker images generated for tenant applications must run the application process as a **non-root user**.
- **Rationale:** If a container is compromised, a non-root process has limited ability to escalate privileges or escape the container.
- **Implementation:** The Stack Detector (D2) generates Dockerfiles that include `USER node` (or equivalent) and restricted securityContext in the Kubernetes manifests generated by D5.

---

## 4. Operational Constraints

### 4.1 Platform Must Monitor Itself
- **Constraint:** Every deployable unit must expose `/healthz` (liveness) and `/readyz` (readiness) HTTP endpoints, emit structured JSON logs with a correlation ID, and publish OpenTelemetry traces.
- **Rationale:** A monitoring platform that cannot monitor itself is untrustworthy. The platform must be its own first customer.
- **Mitigation:** This is enforced via the "Definition of Done" for every module: "its correlation ID appears in logs" and "health endpoints present."

### 4.2 Rollback Safety Guardrails
- **Constraint:** The auto-rollback system (D8) must include hard safety limits:
  - At most **one automatic rollback per release**.
  - A **loop breaker** that stops auto-rollback after two rollbacks in 30 minutes.
  - Never roll back to a release that was itself marked unhealthy.
  - A **per-project manual override switch** to pause auto-heal entirely.
- **Rationale:** Without guardrails, a poorly configured system could enter an infinite rollback loop, causing more disruption than the original failure.

### 4.3 Local Development Stack in Under 15 Minutes
- **Constraint:** `make up` must produce a working full-stack local development environment on a fresh laptop in **under 15 minutes**.
- **Rationale:** Slow onboarding costs developer hours and discourages contributors. With a 4-person team and a 16-week implementation semester, every hour matters.
- **Implementation:** A Docker Compose or `kind`-based local stack (PostgreSQL, Redis, NATS, Kubernetes) is set up and documented by a designated team member in Step 0.

---

## 5. Scope Constraints

### 5.1 MVP-First, Stretch-Second
- **Constraint:** Every module has an explicit **MVP cut** definition. Stretch features may only be started after the milestone for the current wave is met. No new features are added after Project 2 Week 7 (feature freeze).
- **Rationale:** A working MVP that meets all acceptance criteria is more valuable than a feature-rich system with broken core functionality.

### 5.2 No Arabic / RTL UI in MVP
- **Constraint:** The web interface is English-only and left-to-right in the MVP. Arabic and RTL support are explicitly deferred to stretch goals.
- **Rationale:** RTL layout changes affect every UI component and require significant extra testing. Given the 32-week program (16+16), it is a disproportionate investment relative to the academic evaluation criteria.

### 5.3 Trusted Repositories in Demo Only
- **Constraint:** For the final demo, only trusted, team-controlled repositories are deployed to the shared cluster.
- **Rationale:** Running arbitrary user code in a shared cluster is a security risk. While NetworkPolicies and resource quotas are in place, the risk cannot be fully eliminated in an academic setting without a dedicated security review.

---

## 6. Risk Register (Constraint-Related Risks)

| Risk | Constraint Violated | Severity | Mitigation |
|---|---|---|---|
| D1 Orchestrator slips (critical path) | Timeline constraint | High | Skeleton with fake adapters from Wave 1; weekly integration demo |
| Scope creep across 36 modules | Scope constraint | High | MVP cuts and stretch tags on every card; feature freeze at Project 2 Week 7 |
| Interface drift between members | Contracts-before-code constraint | High | Contracts repo, contract tests in CI, consumer approval on contract changes |
| Untrusted code in shared cluster | Tenant isolation constraint | High | Restricted pod security, default-deny NetworkPolicy, quotas |
| Local LLM too slow or inaccurate | Hardware/compute constraint | Medium | Smaller models, asynchronous diagnosis, cloud fallback, evaluation set |
| Infrastructure access limitations | Hardware constraint | Medium | Kind for local; cloud VM for staging; early infrastructure setup in Step 0 |

---

*End of Deliverable 4*
