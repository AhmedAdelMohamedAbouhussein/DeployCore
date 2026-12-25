# Deliverable 5: Define Problem Complexity & Identify Standards to Be Incorporated

**Project Title:** AI-Assisted Autonomous DevOps Platform  
**Institution:** Arab Academy for Science, Technology, and Maritime Transport  
**College:** Computing and Information Technology – Smart Village  
**Supervisor:** Dr. Ahmed Abd Elalim  
**Date:** October 2026

---

## Part A: Define Problem Complexity

### 1. Overview of System Complexity

The AI-Assisted Autonomous DevOps Platform is a **full-stack, distributed, multi-tenant cloud application** with AI capabilities. It is significantly more complex than a typical graduation project in four compounding dimensions: **breadth** (it spans six technical domains), **depth** (each domain requires production-quality engineering), **coordination** (four developers must build in parallel without blocking each other), and **integration** (all modules must compose into one coherent, testable system).

---

### 2. Structural Complexity: 36 Modules, 6 Deployable Units

The platform is composed of **36 modules** across 6 module groups:

| Group | Modules | Count |
|---|---|---|
| C – Core Platform | C1 Edge Gateway, C2 Identity & Session, C3 Tenancy & RBAC, C4 Project Service, C5 GitHub Adapter, C6 Secrets Service, C7 Audit Log, C8 Realtime & Notifications | 8 |
| D – Delivery | D1 Pipeline Orchestrator, D2 Stack Detector, D3 Build Provider, D4 Registry & Scanner, D5 Manifest Renderer, D6 Cluster Agent, D7 Release Ledger, D8 Health Verifier & Rollback Controller | 8 |
| O – Observability | O1 Metrics Collection, O2 Log Pipeline, O3 Alerting, O4 Dashboard Provisioner, O5 Telemetry Query Service | 5 |
| P – Platform Infrastructure | P1 Data Platform, P2 Platform Delivery | 2 |
| A – Intelligence | A1 Incident Service, A2 Context Builder, A3 Prompt Manager, A4 LLM Gateway, A5 Diagnostic Engine, A6 Chat Service | 6 |
| F – Frontend | F0 App Shell & Design System, F1 Projects UI, F2 Pipelines UI, F3 Logs UI, F4 Dashboards UI, F5 Incidents & AI UI, F6 Settings UI | 7 |
| **Total** | | **36** |

These 36 logical modules are packaged into 6 deployable runtime units:

| Deployable Unit | Modules Contained | Reason for Separation |
|---|---|---|
| `web` | F0–F6 (7 modules) | Static assets; different deployment and caching lifecycle |
| `control-api` | C2–C8, D7, A1, O3 alert receiver | Shared modular monolith with one database connection pool and NATS consumer |
| `pipeline-worker` | D1, D2, D3, D5 | Long-running build jobs; scales with build volume independently of API traffic |
| `cluster-agent` | D6, D8 | Requires Kubernetes API credentials; runs inside the cluster; outbound-only connections |
| `ai-service` | A2–A6 | CPU/GPU bound; slow inference calls; best Python ecosystem for LLM work |
| `telemetry-gateway` | O4, O5 | Tenant-scoped proxy to Loki, Prometheus, and Grafana; independent scaling from the main API |

---

### 3. Dependency Complexity

The 36 modules form a dense directed acyclic graph of hard dependencies and stub-first dependencies. The build order is determined by this graph and divided into 5 waves:

| Wave | Modules | Key Exit Criterion |
|---|---|---|
| Wave 1 (Foundations) | C1, C2, C6, F0, D5, O1, O2, P1, P2, A3, A4 | Full local stack running; GitHub login works; LLM responds; metrics visible |
| Wave 2 (Backbone) | C3, C5, D7, D6, D4, O3, O5, C7, C8, A1 | Webhook to event; cluster agent applies manifests; alerts reach control-api |
| Wave 3 (Pipeline Core) | C4, F6, D2, D3, D8, O4, F3, A2 | Real build and deploy; auto-rollback of crashing release |
| Wave 4 (Integration) | F1, D1, F4, A5 | Full push-to-deploy flow; diagnosis API returns structured JSON |
| Wave 5 (Experience) | F2, A6, F5 | All 7 frontend modules usable; AI chat drawer works; feature freeze |

#### 3.1 Critical Paths

Three critical paths exist — a slip in any of these delays the corresponding end-to-end capability:

**Path 1 – Delivery Chain:**
```
C2 Identity → C5 GitHub Adapter → D3 Build Provider → D1 Orchestrator → F2 Pipelines UI
```
*Risk:* D1 Orchestrator (Wave 4) is the hardest single module. Mitigated by building the D1 skeleton with fake adapters in Wave 1.

**Path 2 – Secrets Chain:**
```
C6 Secrets → D4 Registry → D3 Build Provider → D1 Orchestrator
```
*Risk:* D3 cannot push images to the registry without credentials from C6. C6 is Wave 1 (earliest possible).

**Path 3 – Intelligence Chain:**
```
O1 + O2 → O5 Telemetry Query → A2 Context Builder → A5 Diagnostic Engine → F5 Incidents UI
```
*Risk:* AI diagnosis depends on the full observability stack being operational. Starting O1 and O2 in Wave 1 (no upstream dependencies) creates maximum buffer.

#### 3.2 Cross-Module Dependencies

17 cross-module dependency pairs exist where one module's output is a required input for another. Each requires a frozen contract before implementation begins, and a stub so both sides can be developed in parallel. Examples:

| Provider Module | Consumer Module | Contract |
|---|---|---|
| C2 Identity & Session | C8 Realtime & Notifications | `authenticate()` middleware and JWT claims |
| C4 Project Service | D1 Pipeline Orchestrator | `ProjectConfig` v1 schema and internal config endpoint |
| C5 GitHub Adapter | D2 Stack Detector | Internal file-reading API |
| C6 Secrets Service | D6 Cluster Agent | Secret resolve API |
| O5 Telemetry Query | A2 Context Builder | Normalized logs and metrics JSON schema |
| D4 Registry & Scanner | D3 Build Provider | Image naming scheme and pull credentials |
| C8 Realtime & Notifications | F2 Pipelines UI | SSE stream and event envelope |

---

### 4. Algorithmic and Logic Complexity

Beyond module count and dependencies, several modules contain genuinely complex logic:

| Module | Complexity |
|---|---|
| **D1 Pipeline Orchestrator** | A durable state machine with 7+ states (queued, detecting, building, rendering, deploying, verifying, succeeded/failed/rolled_back), timeouts, retries, and a "supersede on newer push" rule. Must survive worker crashes and restart idempotently. |
| **D8 Health Verifier & Rollback Controller** | Multi-source health determination (readiness, restart count, HTTP check, Prometheus error rate), deterministic rollback decision, and three safety guardrails (max one rollback per release, loop breaker, no rollback to an unhealthy release). |
| **A2 Context Builder** | Intelligent log compression: de-duplication, stack trace grouping, errors-first ordering, secret redaction, prompt-injection neutralization, and token budget fitting — all while preserving diagnostic value. |
| **A5 Diagnostic Engine** | Structured output enforcement (JSON schema validation, retry with repair prompt), evidence attachment to prevent hallucination, confidence scoring, and result storage for reproducibility. |
| **C6 Secrets Service** | Envelope encryption, key rotation, write-only API surface, and a resolve API secured by service identity tokens — not user JWTs. |
| **O4 Dashboard Provisioner** | Automated Grafana folder and dashboard creation via API, enforced project-variable filtering, short-lived signed embed URLs, frame-ancestors enforcement, and cleanup on project deletion. |

---

### 5. Integration and Operational Complexity

- **36 modules from 4 developers** must integrate into a system that can be demonstrated end-to-end at each weekly integration demo.
- **Two distributed data stores** (PostgreSQL schemas and NATS streams) must be set up, migrated, and backed up as a coherent whole.
- **Observability of the platform itself** — correlation IDs, structured JSON logs, OpenTelemetry traces, and health endpoints must be present on every service. This is not a nice-to-have; it is a required quality gate.
- **AI evaluation** — The diagnostic engine must be tested against 15 seeded failure scenarios and must achieve a documented primary-cause accuracy rate (target ≥ 70%). This quantitative evaluation is novel compared to typical software deliverables.

---

## Part B: Standards to Be Incorporated

### 1. API and Communication Standards

| Standard | Version / Specification | Applied In | Purpose |
|---|---|---|---|
| **OpenAPI** | 3.1 | All REST APIs in `contracts/openapi/` | Contract-first API design; auto-generates clients for web and backend services |
| **JSON Schema** | Draft 07 / 2020-12 | Event schemas in `contracts/events/`; `ProjectConfig`, `StackProfile` | Validates event payloads and configuration documents at producer and consumer |
| **REST (HTTP/1.1 + HTTP/2)** | RFC 7231 + RFC 9110 | All synchronous service-to-service calls and browser-to-backend calls | Standard request-response communication |
| **Server-Sent Events (SSE)** | W3C EventSource API | C8 Realtime & Notifications; browser live updates | Unidirectional server-to-browser streaming without WebSocket complexity |
| **NATS JetStream Protocol** | NATS 2.x | All asynchronous workflows | Durable event streaming with at-least-once delivery guarantees |
| **Problem+JSON** | RFC 7807 | All API error responses | Consistent, machine-readable error format across all endpoints |

---

### 2. Security Standards and Protocols

| Standard | Specification | Applied In | Purpose |
|---|---|---|---|
| **OAuth 2.0 Authorization Code Flow** | RFC 6749 | C2 Identity & Session (GitHub login) | Secure user authentication via GitHub without storing GitHub passwords |
| **JSON Web Token (JWT)** | RFC 7519, RS256 algorithm | C2 (access tokens), all authenticated API calls | Short-lived (15-min) stateless authentication tokens |
| **TLS 1.2 / 1.3** | RFC 8446 | All public endpoints via cert-manager | Encrypts all data in transit; enforced at the Edge Gateway (C1) |
| **AES-256-GCM** | NIST SP 800-38D | C6 Secrets Service | Authenticated encryption of all secrets at rest; envelope encryption pattern |
| **HMAC-SHA256** | RFC 2104 | C5 GitHub Adapter (webhook signature verification) | Verifies that incoming webhook payloads are genuine (X-Hub-Signature-256) |
| **Role-Based Access Control (RBAC)** | NIST SP 800-162 | C3 Tenancy & RBAC; Kubernetes RBAC | Enforces least-privilege access for users and service accounts |
| **Kubernetes NetworkPolicy** | Kubernetes API | D5 Manifest Renderer (generated manifests) | Default-deny tenant namespace isolation; zero-trust container networking |
| **Pod Security Standards** | Kubernetes (restricted profile) | All generated Dockerfiles and Kubernetes manifests | Non-root user, read-only root filesystem, dropped capabilities |

---

### 3. Data and Persistence Standards

| Standard | Applied In | Purpose |
|---|---|---|
| **Database migration versioning (Flyway / Prisma)** | P1 Data Platform, all module schemas | Ensures schema changes are reproducible, reversible, and tracked in version control |
| **Transactional Outbox Pattern** | D1 Orchestrator, C4, C5, C8 | Guarantees that database writes and NATS event publications are atomic — no event is lost on crash |
| **Idempotent Consumers** | All NATS consumers (D1, D6, D7, D8, O3, A1) | Ensures duplicate event delivery produces no duplicate side effects |
| **One schema per module** | All PostgreSQL modules | Prevents cross-module coupling at the data layer; each module's schema is owned and managed by that module only |
| **Schema-per-role database access** | P1 Data Platform | Each module's database role can only access that module's own schema — SQL injection in module A cannot read module B's data |

---

### 4. Observability and Telemetry Standards

| Standard | Specification | Applied In | Purpose |
|---|---|---|---|
| **OpenTelemetry** | CNCF OpenTelemetry 1.x | All services | Distributed tracing with a correlation ID on every request and event; standardizes traces across Node.js, Python, and infrastructure components |
| **Prometheus / OpenMetrics** | CNCF Prometheus; OpenMetrics 1.0 | O1, O3, all services exposing `/metrics` | Standard time-series metrics format; enables Prometheus to scrape and alert on any CNCF-compatible service |
| **Structured JSON Logging** | Best practice (no formal RFC) | All backend services | Machine-parseable logs that Loki can index by label without requiring log parsing rules |
| **Health Check Endpoints** | Kubernetes liveness / readiness probes | All deployable units (`/healthz`, `/readyz`) | Enables Kubernetes to restart unhealthy pods and hold traffic from unready pods |
| **Grafana Provisioning API** | Grafana HTTP API v1 | O4 Dashboard Provisioner | Programmatic dashboard and folder management; enables automatic per-project dashboard creation |

---

### 5. Software Engineering and DevOps Standards

| Standard / Practice | Applied In | Purpose |
|---|---|---|
| **Helm Chart Packaging** | P2 Platform Delivery; one chart per deployable unit | Standardized, version-controlled Kubernetes application packaging and deployment |
| **GitOps (main branch → staging)** | P2 Platform Delivery (CI/CD for the platform itself) | Every merge to `main` automatically deploys to staging; ensures the platform eats its own dog food |
| **Semantic Versioning (SemVer)** | All OpenAPI contracts; A3 Prompt Manager (prompt versions) | Communicates backward compatibility of interface changes |
| **CODEOWNERS** | Monorepo root | Enforces that contract file changes require approval from all consumer owners |
| **Pull Request Workflow** | Monorepo (`main` branch protected) | Requires peer review before any change lands; prevents accidental contract breakage |
| **Contract Testing** | CI pipeline (every PR) | Validates that a service's responses match the OpenAPI or JSON Schema contract; catches integration failures before deployment |
| **Golden File Testing** | D5 Manifest Renderer | 20 deterministic snapshot tests ensure the manifest renderer produces byte-identical output for the same input |

---

### 6. AI Safety Standards and Best Practices

| Practice | Applied In | Purpose |
|---|---|---|
| **Secret Redaction Before LLM Calls** | A2 Context Builder | Prevents API keys, tokens, emails, and IPs from leaking to external LLM providers |
| **Log Content Treated as Untrusted Input** | A2 Context Builder | Delimits log content as data (not instructions) to prevent prompt injection attacks |
| **Structured JSON Output Validation** | A5 Diagnostic Engine | Model output is validated against a Pydantic JSON schema; invalid output triggers a single repair-prompt retry, then a graceful failure |
| **Evidence Attachment to Diagnoses** | A5 Diagnostic Engine | Attaching the specific log lines used as evidence discourages hallucination and provides auditability |
| **AI-Advisory-Only Constraint** | A5, A6; Architecture principle | The AI never calls any mutating API endpoint. Rollback decisions are made entirely by D8 (deterministic) |
| **Prompt Versioning and Evaluation** | A3 Prompt Manager | All prompt templates are version-controlled with SemVer and evaluated against a set of 15 seeded failures; enables measurable quality improvement |

---

*End of Deliverable 5*
