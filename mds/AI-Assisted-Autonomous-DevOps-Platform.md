# AI-Assisted Autonomous DevOps Platform

**Detailed Architecture, Module Specification and Team Execution Plan**

Arab Academy for Science, Technology, and Maritime Transport
College of Computing and Information Technology, Smart Village

- **Supervisor:** Dr. Ahmed Abd Elalim
- **Specialization:** Cloud Computing / Software Engineering / DevOps
- **Team:** mem_1, mem_2, mem_3, mem_4
- **Version:** 1.0 | October 2026 | Companion to the approved Project Proposal

---

## Document map

This document turns the approved project proposal into an executable engineering plan. It answers five questions: what are the modules, what does each one do, what does each depend on, in which order should they be built, and who builds what.

| Section | What it contains |
|---|---|
| 1. Executive summary | The plan on one page: key numbers, key decisions and what to start with. |
| 2. Architecture principles | The rules every module must follow. |
| 3. System architecture | Layers to modules, deployable units, technology stack, communication model, the deploy flow and the failure flow (with diagrams). |
| 4. Component specifications | A detailed card for each of the 36 modules: purpose, responsibilities, dependencies, interfaces, data, MVP cut and acceptance criteria. |
| 5. Dependencies | Dependency graph, full dependency matrix, cross-member dependencies and critical path. |
| 6. Build order | Step 0 (contracts), five build waves, per-member sequence, first five working days and milestones. |
| 7. Team assignment | Ownership of mem_1 to mem_4, effort balance, interface contracts between members and working agreements. |
| 8. Production standards and testing | Quality gates, and how the proposal test scenarios map to modules. |
| 9. Risks and open decisions | Issues to settle in the proposal, a risk register and decisions needed by week 7 to 12. |
| Appendix A | Suggested monorepo layout. |

---

## 1. Executive summary

The platform replaces the five to eight separate tools of a typical DevOps chain with one web application: connect a repository, and the platform builds, deploys, monitors and, when something fails, heals and explains. To build this with four people, the four layers of the proposal are broken into 36 modules, grouped into 6 deployable units, built in 5 dependency-ordered waves and divided between mem_1 to mem_4 by vertical slice.

| Item | Value |
|---|---|
| Modules | 36 in total: 29 backend and infrastructure modules (C, D, O, P, A groups) plus 7 frontend modules (F0 to F6) |
| Deployable units | 6: web, control-api, pipeline-worker, cluster-agent, ai-service, telemetry-gateway |
| Build waves | 5 waves, then a hardening phase (testing, security audit, documentation, defense) |
| Milestones | M0 (week 9, contracts frozen) to M6 (week 26, defense) |
| Estimated effort | About 166 person-days for the MVP version of all modules, plus 18 for cross-cutting work packages; about 234 person-days for full scope. All figures are planning estimates to be re-measured after wave 1. |
| Team | mem_1 Core platform and security; mem_2 Delivery pipeline; mem_3 Observability and infrastructure; mem_4 Intelligence and realtime |

### Five decisions that shape everything

1. **Modular monolith, not 29 microservices.** Modules that share a lifecycle live in one deployable unit with strict package boundaries. Services are split only where the runtime, privileges or scaling differ.
2. **Events for workflows, REST for questions.** A deployment takes minutes and can fail halfway, so it runs as events on a message bus. Queries that need an immediate answer use REST.
3. **Deterministic recovery, advisory AI.** The rollback decision is made by health checks and alert rules (D8). The AI explains what happened and suggests fixes. This is safer than letting a language model trigger actions, and it still delivers the proposal's promise of self-healing.
4. **One component holds Kubernetes credentials.** Only the cluster-agent (D6, D8) talks to the cluster API, and it connects outbound to the bus, so the cluster is never exposed.
5. **Contracts before code.** OpenAPI files, event schemas and database schemas are written and frozen in weeks 5 to 9, so four people can build in parallel without blocking each other.

### What to start with

Start with Step 0: contracts and a shared local environment (weeks 5 to 9, everyone). Then build wave 1, the modules that depend on no other module: infrastructure (P1, P2), the front door and crypto core (C1, C2, C6), the manifest renderer (D5), metrics and logs (O1, O2), the LLM runtime and prompts (A3, A4) and the web shell (F0). Section 6 gives the full order and the first five working days for each member.

### Changes compared with the earlier chat plan

To balance workload, three moves were made: C7 (Audit log) and C8 (Realtime) went to mem_4, D4 (Registry and scanner) went to mem_3, and D7 (Release ledger) went to mem_1 because it runs inside control-api. A priority tag (MVP, MVP-lite, Stretch) was also added to every module so the team can cut scope without re-planning.

---

## 2. Architecture principles

| Principle | What it means in practice | Why |
|---|---|---|
| Modular monolith first | Modules in the same unit communicate through interfaces, never through each other's tables or internals. | Four people cannot operate 29 services, but clean boundaries keep later extraction possible. |
| Events for workflows, REST for queries | Push-to-deploy, rollback and diagnosis are chains of events. UI reads and short lookups use REST. | Long workflows fail midway; events can be retried and replayed. |
| Deterministic recovery, advisory AI | D8 decides rollbacks. The AI never executes actions. | A language model can be wrong; the platform must still heal. |
| Single credential holder | Only the cluster-agent has Kubernetes access, with a least-privilege role. | Limits the damage of any other component being compromised. |
| Contracts before code | OpenAPI, JSON Schema for events and DB schemas live in `contracts/` and change only through reviewed pull requests. | Lets four members work in parallel. |
| Schema per module | Each module owns its database schema; no cross-schema joins. | Modules can evolve independently. |
| Multi-tenant from day one | One Kubernetes namespace per project, NetworkPolicies, resource quotas and a tenant label on every metric and log line. | Required by the proposal's security goals (NFR3). |
| Idempotency everywhere | Webhooks and events can be delivered twice; every consumer must cope. | Prevents duplicate pipelines and duplicate rollbacks. |
| Observe the platform itself | Structured JSON logs, correlation ID, OpenTelemetry traces, `/healthz` and `/readyz` on every service. | You cannot defend a monitoring product that cannot monitor itself. |

---

## 3. System architecture

### 3.1 From four layers to modules

The proposal defines four layers. They remain the conceptual view, but are too coarse to assign work, so each is split into modules. Module IDs are used throughout this document: **C** core platform, **D** delivery, **O** observability, **P** platform infrastructure, **A** intelligence, **F** frontend.

| Proposal layer | Modules | Why split further |
|---|---|---|
| Interface and Control | C1 to C8, F0 to F6 | Login, tenancy, secrets, GitHub access and realtime updates are different concerns with different security needs. |
| Build and Deployment | D1 to D8 | Orchestration, build, manifest generation, cluster access and rollback have different privileges and failure modes. |
| Observability | O1 to O5, P1, P2 | Collection, alerting, dashboards and tenant-safe queries are separate; P1 and P2 are the foundation under everything. |
| Intelligence | A1 to A6 | Incident correlation, context building, prompting, provider access, diagnosis and chat can be tested and improved independently. |

### 3.2 Deployable units

Modules are logical; deployable units are what actually runs. Figure 1 shows the six units, the event bus and the external systems.

```mermaid
flowchart TB
    Browser([Browser])
    GitHub([GitHub<br/>webhooks and API])
    C1["C1 Edge gateway<br/>TLS | routing | rate limiting | correlation ID"]
    Browser --> C1
    GitHub --> C1

    web["web<br/>React SPA on nginx<br/>F0 - F6"]
    api["control-api<br/>C2-C8, D7, A1<br/>+ O3 alert receiver"]
    tg["telemetry-gateway<br/>O4 dashboards / embed<br/>O5 telemetry query"]
    C1 --> web
    C1 --> api
    C1 --> tg

    bus{{"NATS JetStream event bus<br/>transactional outbox | idempotent consumers | versioned event contracts"}}
    api <--> bus

    pw["pipeline-worker<br/>D1 D2 D3 D5<br/>state machine, builds, manifests"]
    ca["cluster-agent<br/>D6 D8<br/>only holder of kube credentials"]
    ai["ai-service<br/>A2 - A6 (Python)<br/>diagnosis and chat"]
    bus <--> pw
    bus <--> ca
    bus <--> ai
    ai -. "reads telemetry through O5 (sync REST)" .-> tg

    pw --> GA["GitHub Actions + GHCR<br/>D4 registry and scanner"]
    ca --> K3S["K3s cluster<br/>tenant namespaces"]
    ai --> LLM["Ollama / OpenAI / Gemini<br/>via A4 LLM gateway"]

    infra["Shared infrastructure (P1, P2, O1-O3):<br/>PostgreSQL (schema per module) | Redis | Prometheus | Loki | Grafana | Alertmanager"]
```

*Figure 1. Deployable units, event bus and external systems. Solid arrows: REST/HTTPS or commands. Dashed line: ai-service reads telemetry through O5 (synchronous REST).*

| Unit | Contains | Suggested runtime | Why it is separate |
|---|---|---|---|
| web | F0 to F6 | React, TypeScript, nginx | Static assets. |
| control-api | C2 to C8, D7, A1, O3 alert receiver | Node.js (TypeScript) or Spring Boot | Modular monolith: shared lifecycle and database access; separate packages per module. |
| pipeline-worker | D1, D2, D3, D5 (D4 as service config) | Same as control-api | Long-running jobs; scales with build volume. |
| cluster-agent | D6, D8 | TypeScript or Go with the Kubernetes client | Needs cluster credentials; runs in-cluster; outbound connections only. |
| ai-service | A2 to A6 | Python (FastAPI) | CPU or GPU bound, slow calls; best ecosystem for LLM work. |
| telemetry-gateway | O4, O5 | Same as control-api | Tenant-scoped access to Loki, Prometheus and Grafana; protects the data stores. |

### 3.3 Technology stack

| Concern | Choice | Notes |
|---|---|---|
| Web UI | React, TypeScript, Vite | API client generated from OpenAPI. |
| Backend services | Node.js (TypeScript) recommended; Spring Boot as the alternative | One language for web and backend reduces context switching. Decision needed by week 7. |
| AI service | Python, FastAPI | Adapters for Ollama, OpenAI and Gemini. |
| Contracts | OpenAPI 3.1 and JSON Schema | Stored in `contracts/`; contract tests in CI. |
| Database | PostgreSQL 16, Flyway or Prisma migrations | One schema per module, one role per schema. |
| Cache and fan-out | Redis | SSE fan-out and query caching. |
| Message bus | NATS JetStream | Durable streams, replay and dead-letter handling. |
| Cluster | K3s (staging and demo), kind (local) | Traefik ingress ships with K3s. |
| Packaging and CI | Helm, GitHub Actions | One chart per unit plus an umbrella chart. |
| Observability | Prometheus, Alertmanager, Loki, Grafana Alloy, Grafana | All free and open source. |
| Registry and scanning | GHCR (Harbor optional), Trivy | GHCR avoids exposing a registry publicly. |
| LLM | Ollama (Llama 3 or Mistral) plus OpenAI or Gemini | Switchable per project (NFR5). |
| Telemetry of the platform | OpenTelemetry, structured JSON logs | Correlation ID on every request and event. |

### 3.4 Communication model

| Channel | Use for | Technology | Rules |
|---|---|---|---|
| Browser to backend | UI requests and live updates | REST (OpenAPI) and SSE | Always through the edge gateway; JWT on every call. |
| Service to service, synchronous | Queries that need an immediate answer | Internal REST | Service token plus NetworkPolicy; short timeouts; no call chains deeper than two. |
| Service to service, asynchronous | Workflows, notifications, anything that can fail midway | NATS JetStream | Transactional outbox; idempotent consumers; every event has a correlation ID. |
| Cluster-agent to platform | Commands and status | Outbound NATS connection | The cluster API is never exposed. |
| Module to database | Persistence | PostgreSQL | Each module accesses only its own schema. |

Every event uses the same envelope: `id`, `type`, `version`, `occurred_at`, `correlation_id`, `project_id`, `org_id`, `data`. The event catalog below is the contract between members and is versioned in `contracts/events/`.

| Event | Producer | Consumers | Key payload |
|---|---|---|---|
| `repo.push.received` | C5 | D1, C7 | repository, branch, commit SHA, delivery ID |
| `workflow.completed` | C5 | D3 | workflow run ID, conclusion |
| `pipeline.requested` | C4 | D1 | project, trigger (manual or rollback), target revision |
| `build.started` / `succeeded` / `failed` | D3 | D1, C8, A1, C7 | run ID, image digest, log URL |
| `deployment.requested` | D1 | D6, C7 | run ID, manifest reference, image digest, config hash |
| `deployment.applied` / `failed` | D6 | D1, D7, D8, C8, C7 | revision, reason |
| `release.healthy` / `unhealthy` | D8 | D7, D1, C8, A1 | release ID, check results |
| `rollback.requested` / `triggered` | D8 | D6, D7, C8, A1, C7 | from and to release, reason, source (auto or manual) |
| `rollback.completed` / `failed` | D6 | D7, D1, C8, A1, C7 | result, duration |
| `alert.fired` / `resolved` | O3 (receiver in control-api) | D8, A1, C8, C7 | alert name, severity, project, release |
| `project.created` / `updated` / `deleted` | C4 | D6, O3, O4, C7 | project, organization, settings snapshot |
| `incident.opened` | A1 | A5, C8 | incident ID, summary |
| `diagnosis.requested` | A1 | A5 | incident ID, time window |
| `diagnosis.completed` / `failed` | A5 | A1, C8, C7 | diagnosis ID, summary, confidence |

### 3.5 Push-to-deploy flow

Figure 2 follows one git push from GitHub to a verified release. Solid arrows are direct calls, dashed arrows are events on the bus.

```mermaid
sequenceDiagram
    participant GH as GitHub
    participant API as control-api
    participant PW as pipeline-worker
    participant CA as cluster-agent
    participant K as Kubernetes

    GH->>API: 1. push webhook (C5 verifies the signature)
    API-->>PW: repo.push.received (D1 starts a run, D2 detects the stack)
    PW->>GH: 3. dispatch workflow via C5 (Actions builds, tests, pushes image)
    GH->>PW: 4. workflow done + image digest (D5 renders manifests)
    PW-->>CA: 5. deployment.requested
    CA->>K: 6. apply manifests
    K->>CA: 7. rollout ready (D8 verifies health)
    CA-->>API: 8. release.healthy (D7 records release, C8 updates the UI)
```

*Figure 2. Push-to-deploy sequence. Every message carries one correlation ID, so a whole deployment can be traced across all modules.*

1. GitHub sends a push webhook. **C5** verifies the signature, drops duplicates and publishes `repo.push.received`.
2. **D1** starts a pipeline run. **D2** detects the stack and prepares a Dockerfile.
3. **D3** dispatches a GitHub Actions workflow through C5. The workflow tests the code, builds the image and pushes it to the registry.
4. GitHub reports completion with the image digest. **D5** renders Kubernetes manifests from the project configuration.
5. D1 publishes `deployment.requested`. The **D6** cluster-agent receives it through its outbound bus connection.
6. D6 applies the manifests with a rolling update and watches the rollout.
7. **D8** verifies health after the rollout and publishes `release.healthy`.
8. **D7** records the release in the ledger and **C8** updates the browser live.

### 3.6 Failure handling

Figure 3 shows what happens when a release becomes unhealthy. Two independent paths start at the same moment. The left path is deterministic code and heals the system in seconds. The right path uses the language model to explain the failure and never blocks the left one.

```mermaid
flowchart TB
    S["Release becomes unhealthy"]
    S --> D8a
    S --> A1a
    subgraph DET["Deterministic path (no AI): seconds"]
        D8a["D8 confirms failure<br/>probes and O3 alerts"] --> D7a["D7 picks last known good<br/>never a release that failed"]
        D7a --> D6a["D6 rolls back<br/>Kubernetes rollout undo"]
        D6a --> C8a["C8 notifies the user<br/>SSE, email, Slack"]
    end
    subgraph ADV["Advisory AI path: runs in parallel"]
        A1a["A1 opens incident<br/>groups related events"] --> A2a["A2 builds context<br/>logs and metrics, secrets redacted"]
        A2a --> A5a["A5 asks the LLM<br/>prompt (A3) and provider (A4)"]
        A5a --> F5a["F5 shows diagnosis<br/>cause, fix steps, scaling advice"]
    end
```

*Figure 3. Failure handling: deterministic rollback and advisory AI diagnosis. The rollback never waits for the AI. If the LLM is slow or wrong, the platform is still healed.*

**Guardrails on automation (D8):** roll back only to a known-good release; at most one automatic rollback per release; a loop breaker that stops after two rollbacks in 30 minutes; a manual override and a per-project switch to pause auto-heal.

**Guardrails on the AI:** secrets and personal data are redacted before any text reaches a model; log content is treated as untrusted input; the model returns validated JSON; the model never triggers actions.

---

## 4. Component specifications

Each card describes one module. **Hard dependencies** must exist before the module can be finished and tested end to end. **Stub-first dependencies** are other modules the code talks to, but the contract is frozen in Step 0, so development can start against a stub and integrate when the real module lands. Effort is in person-days (pd): the full estimate, then the MVP cut in brackets. The MVP cut line says what to build if time is short.

### 4.1 Core platform (C)

#### C1 Edge Gateway

**Owner** mem_1 | **Unit** Ingress (config only) | **Wave** 1 | **Priority** MVP-lite | **Effort** 3 pd (MVP 2 pd)

- **Purpose:** The single public entry point. It terminates TLS, routes traffic to the right internal service and shields everything else from the internet.
- **Responsibilities:**
  - Terminate HTTPS using cert-manager (Let's Encrypt in production, self-signed locally).
  - Route `/` to web, `/api` to control-api, `/telemetry` to telemetry-gateway, `/ai` to ai-service.
  - Apply rate limiting per IP and per user, and generate or forward an `X-Correlation-ID` header on every request.
  - Expose wildcard hostnames (`<project>.<domain>`) so deployed tenant apps get a public URL.
- **Depends on:** Hard: none (can start immediately). Also needs: P2 (ingress controller, cert-manager).
- **Required by:** Also used by: C2 Identity.
- **Interfaces:** No code API: Traefik IngressRoutes and Middleware resources in the Helm chart. Public routes listed above; internal services are never exposed directly.
- **Data and tech:** Data: stateless. Tech: Traefik (ships with K3s) or ingress-nginx, cert-manager.
- **MVP cut:** Traefik with four routes and the default rate-limit middleware; no custom gateway code.
- **Done when:** All four routes answer over HTTPS; every request carries a correlation ID; a sample tenant app is reachable on its wildcard host.

#### C2 Identity & Session

**Owner** mem_1 | **Unit** control-api | **Wave** 1 | **Priority** MVP | **Effort** 6 pd (MVP 5 pd)

- **Purpose:** Authenticates users with GitHub OAuth 2.0 (FR1) and issues the platform's own sessions.
- **Responsibilities:**
  - Run the OAuth authorization-code flow with state protection; exchange the code for a GitHub token.
  - Create or update the user record and store the GitHub token encrypted through the C6 crypto library.
  - Issue a short-lived JWT access token (about 15 minutes) and a refresh token in an httpOnly cookie.
  - Provide `/me`, logout and token revocation, plus an `authenticate()` middleware every other module uses.
- **Depends on:** Hard: none (can start immediately). Stub-first: C1 Edge gateway, C6 Secrets. Also needs: P1 (users table); C6 crypto library only.
- **Required by:** Blocks: C3 Tenancy / RBAC, C5 GitHub adapter, C8 Realtime / notify. Also used by: A6 Chat service, F0 App shell.
- **Interfaces:** REST: `GET /auth/github/login`, `GET /auth/github/callback`, `POST /auth/refresh`, `POST /auth/logout`, `GET /me`. In-process: `authenticate(request) -> Principal` middleware.
- **Data and tech:** Data: schema `identity`: users, sessions, oauth_tokens (encrypted). Tech: Spring Security OAuth2 client or Passport; JWT signed with RS256.
- **MVP cut:** GitHub as the only identity provider; one session type.
- **Done when:** A new user signs in with GitHub and `/me` returns their profile; expired access tokens refresh silently; tokens never appear in logs.

#### C3 Tenancy & RBAC

**Owner** mem_1 | **Unit** control-api | **Wave** 2 | **Priority** MVP-lite | **Effort** 6 pd (MVP 3 pd)

- **Purpose:** Defines which organization and project every resource belongs to and what each user is allowed to do with it.
- **Responsibilities:**
  - Model organizations, memberships and roles (owner, maintainer, viewer).
  - Offer a single `can(user, action, resource)` function and a middleware that enforces it on every route.
  - Attach the tenant context (org and project IDs) to each request so it can be propagated as Kubernetes namespace labels and telemetry labels.
  - Expose an internal tenant lookup API used by the observability modules.
- **Depends on:** Hard: C2 Identity. Also needs: P1.
- **Required by:** Blocks: C4 Project service, F6 Settings UI. Also used by: C6 Secrets, C8 Realtime / notify, O4 Dashboards, O5 Telemetry query.
- **Interfaces:** REST: `/orgs`, `/orgs/{id}/members`, `/roles`. In-process: `PermissionService.can()`. Internal REST: `GET /internal/tenants/{projectId}`.
- **Data and tech:** Data: schema `tenancy`: orgs, members, role_bindings. Tech: Casbin or Spring method security with a policy table.
- **MVP cut:** A personal organization is created at first login; roles limited to owner and viewer; no invitation flow.
- **Done when:** An automated test proves a user from organization A receives 403 on every organization B resource; a viewer cannot deploy.

#### C4 Project Service

**Owner** mem_1 | **Unit** control-api | **Wave** 3 | **Priority** MVP | **Effort** 6 pd (MVP 5 pd)

- **Purpose:** The platform's central record of what a user wants deployed: repository, branch, runtime settings and environment.
- **Responsibilities:**
  - Connect a repository in one click: verify access through C5 and install the webhook.
  - Store project settings: branch, port, replicas, resource limits, domain and references to secrets.
  - Validate and publish a versioned `ProjectConfig` document that D5 and D1 consume.
  - Publish `project.created|updated|deleted` events and support manual redeploy.
- **Depends on:** Hard: C3 Tenancy / RBAC, C5 GitHub adapter. Stub-first: C6 Secrets. Also needs: P1 (database, NATS).
- **Required by:** Blocks: D1 Orchestrator, F1 Projects UI. Also used by: O4 Dashboards.
- **Interfaces:** REST: `POST/GET/PATCH/DELETE /projects`, `POST /projects/{id}/deploy`. Internal REST: `GET /internal/projects/{id}/config`. Events out: `project.created|updated|deleted`, `pipeline.requested`.
- **Data and tech:** Data: schema `projects`: projects, environments, settings. Tech: same framework as control-api; JSON Schema validation for ProjectConfig.
- **MVP cut:** One environment (production) and one tracked branch per project.
- **Done when:** Selecting a repository creates a project with an installed webhook; invalid settings are rejected by schema; `project.created` is delivered exactly once.

#### C5 GitHub Adapter

**Owner** mem_1 | **Unit** control-api | **Wave** 2 | **Priority** MVP | **Effort** 8 pd (MVP 7 pd)

- **Purpose:** The only module that talks to GitHub. Everything else uses its internal API or its events.
- **Responsibilities:**
  - List the user's repositories and read files from a repository (for stack detection).
  - Install webhooks, verify the HMAC signature (`X-Hub-Signature-256`) and de-duplicate deliveries using `X-GitHub-Delivery`.
  - Translate GitHub push and workflow_run payloads into internal events.
  - Dispatch or commit the generated workflow file, post commit statuses, and handle GitHub rate limits with retry and back-off.
- **Depends on:** Hard: C2 Identity, C6 Secrets. Also needs: P1, NATS.
- **Required by:** Blocks: C4 Project service, D1 Orchestrator, D2 Stack detector, D3 Build provider.
- **Interfaces:** Public: `POST /webhooks/github`. Internal REST: `GET /internal/github/repos`, `GET /internal/github/repos/{repo}/files`, `POST /internal/github/dispatch`. Events out: `repo.push.received`, `workflow.completed`.
- **Data and tech:** Data: schema `github`: webhook registrations, delivery_log (idempotency). Tech: Octokit (Node) or github-api (Java).
- **MVP cut:** OAuth token plus repository webhook; a GitHub App is a later improvement.
- **Done when:** A push to a test repository produces exactly one `repo.push.received` even when GitHub delivers it twice; a forged signature is rejected with 401.

#### C6 Secrets Service

**Owner** mem_1 | **Unit** control-api | **Wave** 1 | **Priority** MVP | **Effort** 6 pd (MVP 5 pd)

- **Purpose:** Stores every secret (GitHub tokens, project environment variables, registry and LLM keys) encrypted with AES-256, as required by NFR3.
- **Responsibilities:**
  - Envelope encryption: a data key per secret, wrapped by a master key held outside the database.
  - CRUD for project environment variables; values are write-only in the UI, listings return names only.
  - An internal resolve API for D3 (build) and D6 (inject as Kubernetes Secret), callable only by service identities.
  - Key rotation command, and a hard rule that plaintext is never logged.
- **Depends on:** Hard: none (can start immediately). Stub-first: C3 Tenancy / RBAC. Also needs: P1; P2 (master key provisioning).
- **Required by:** Blocks: C5 GitHub adapter, D3 Build provider, D4 Registry / scan, D6 Cluster agent, F6 Settings UI. Also used by: C2 Identity, C4 Project service.
- **Interfaces:** REST: `PUT/DELETE /projects/{id}/secrets/{key}`, `GET /projects/{id}/secrets` (names only). Internal REST: `POST /internal/secrets/resolve`. Library: `encrypt()` and `decrypt()` for other modules.
- **Data and tech:** Data: schema `secrets`: secrets (ciphertext, wrapped data key, key version). Tech: AES-256-GCM (JCA or Node crypto); Sealed Secrets for platform-level secrets.
- **MVP cut:** Master key stored as a Kubernetes Secret; rotation done by script, no UI.
- **Done when:** A database dump contains no plaintext; a tampered ciphertext fails authentication; the resolve API rejects callers without a service token.

#### C7 Audit Log

**Owner** mem_4 | **Unit** control-api | **Wave** 2 | **Priority** Stretch | **Effort** 3 pd (MVP 0 pd)

- **Purpose:** An append-only record of who did what and when. It supports the security audit scenario in your test plan.
- **Responsibilities:**
  - Subscribe to domain events and to authentication events.
  - Store actor, action, resource, timestamp and correlation ID for each entry.
  - Provide a filtered query API for project owners.
  - Enforce immutability: the database role has INSERT and SELECT only.
- **Depends on:** Hard: none (can start immediately). Also needs: P1; every event producer (soft).
- **Required by:** Blocks: nothing; it is a leaf module.
- **Interfaces:** Consumes all events from the catalog. REST: `GET /audit?project=&actor=&from=&to=`.
- **Data and tech:** Data: schema `audit`: entries (partitioned by month). Tech: NATS durable consumer; PostgreSQL.
- **MVP cut:** Stretch goal. If time is short, log only login, project, secret and rollback events.
- **Done when:** Every deployment and every secret change has an audit row carrying the same correlation ID as the pipeline run.

#### C8 Realtime & Notifications

**Owner** mem_4 | **Unit** control-api | **Wave** 2 | **Priority** MVP | **Effort** 6 pd (MVP 4 pd)

- **Purpose:** Pushes live updates to the browser (build progress, rollbacks, diagnoses) and sends alerts outside the app.
- **Responsibilities:**
  - Provide a Server-Sent Events endpoint per project.
  - Subscribe to build, deployment, rollback, alert and diagnosis events and fan them out only to users allowed to see that project.
  - Support `Last-Event-ID` replay so a reconnecting browser misses nothing.
  - Optional channels: email and Slack webhooks with per-user preferences.
- **Depends on:** Hard: C2 Identity. Stub-first: C3 Tenancy / RBAC. Also needs: P1 (NATS, Redis).
- **Required by:** Blocks: F2 Pipelines UI. Also used by: F5 Incidents / AI UI.
- **Interfaces:** REST: `GET /events/stream?project=` (SSE), `GET/PUT /notifications/preferences`. Events in: `build.*`, `deployment.*`, `release.*`, `rollback.*`, `alert.fired`, `diagnosis.completed`.
- **Data and tech:** Data: Redis streams with short retention; schema `notify`: preferences. Tech: SSE (passes through proxies easily); Redis for multi-replica fan-out; SMTP.
- **MVP cut:** SSE only; email and Slack are stretch.
- **Done when:** A pipeline state change reaches the browser in under 2 seconds; a user outside the organization never receives the event.

### 4.2 Delivery (D)

#### D1 Pipeline Orchestrator

**Owner** mem_2 | **Unit** pipeline-worker | **Wave** 4 | **Priority** MVP | **Effort** 12 pd (MVP 10 pd)

- **Purpose:** The brain of delivery: a durable state machine that carries one deployment from git push to a verified release.
- **Responsibilities:**
  - Consume `repo.push.received` and `pipeline.requested`, then create a pipeline run.
  - Move the run through its states: queued, detecting, building, rendering, deploying, verifying, then succeeded, failed or rolled_back.
  - Call D2, D3 and D5 in order and publish `deployment.requested`; enforce timeouts and retries.
  - Allow one active run per project (a newer push supersedes a queued run); support cancel; stay idempotent on redelivered events.
- **Depends on:** Hard: C4 Project service, C5 GitHub adapter, D2 Stack detector, D3 Build provider, D5 Manifest renderer, D6 Cluster agent. Stub-first: D7 Release ledger. Also needs: P1 (database, NATS).
- **Required by:** Blocks: F2 Pipelines UI.
- **Interfaces:** REST: `GET /projects/{id}/pipelines`, `GET /pipelines/{id}`, `POST /pipelines/{id}/cancel`. Events in: `repo.push.received`, `pipeline.requested`, `build.*`, `deployment.applied|failed`, `release.*`. Events out: `pipeline.*`, `deployment.requested`.
- **Data and tech:** Data: schema `pipeline`: runs, run_steps, outbox. Tech: hand-written state machine with row-level locking, or XState / Spring Statemachine; transactional outbox.
- **MVP cut:** Sequential runs for one environment; build the skeleton early against fake adapters and replace them as real modules land.
- **Done when:** Killing the worker mid-run leaves the run resumable or cleanly failed; a duplicated webhook never creates two runs.

#### D2 Stack Detector & Dockerfile Generator

**Owner** mem_2 | **Unit** pipeline-worker | **Wave** 3 | **Priority** MVP-lite | **Effort** 8 pd (MVP 5 pd)

- **Purpose:** Removes the need for users to write Dockerfiles or YAML (NFR1) by working out how to build and run their code.
- **Responsibilities:**
  - Inspect repository files through C5 (package.json, pom.xml, requirements.txt, an existing Dockerfile).
  - Decide runtime, install and build commands, start command and port; use the user's own Dockerfile when one exists.
  - Generate a multi-stage Dockerfile from tested templates (non-root user, health check).
  - Return a detection report with confidence and allow user overrides; reject unsupported stacks with a clear message.
- **Depends on:** Hard: C5 GitHub adapter.
- **Required by:** Blocks: D1 Orchestrator. Also used by: D3 Build provider.
- **Interfaces:** Library: `detect(repoRef) -> StackProfile { runtime, port, buildCmd, startCmd, dockerfile }`.
- **Data and tech:** Data: stateless; the profile is stored on the pipeline run. Tech: plain code plus Mustache Dockerfile templates; fixture repositories for tests.
- **MVP cut:** Node.js (npm and yarn) only. Spring Boot and Python are later additions.
- **Done when:** Five fixture repositories are detected correctly; each generated image starts as a non-root user and passes its health check.

#### D3 Build Provider

**Owner** mem_2 | **Unit** pipeline-worker | **Wave** 3 | **Priority** MVP | **Effort** 8 pd (MVP 7 pd)

- **Purpose:** Builds and tests the code and produces a container image (FR2, FR3), behind a `BuildProvider` interface so the build engine can change later.
- **Responsibilities:**
  - Generate a GitHub Actions workflow: checkout, test, docker build, push with the commit SHA as the tag.
  - Dispatch the workflow through C5 and track its status from workflow_run events, with polling as a fallback.
  - Publish `build.started|succeeded|failed` including the image digest and a link to the build log.
  - Keep the interface generic so an in-cluster Kaniko provider can replace GitHub Actions later.
- **Depends on:** Hard: C5 GitHub adapter, C6 Secrets, D4 Registry / scan. Stub-first: D2 Stack detector.
- **Required by:** Blocks: D1 Orchestrator.
- **Interfaces:** Internal: `BuildProvider.start(run, stackProfile) -> buildId`, `status(buildId)`. Events out: `build.started`, `build.succeeded`, `build.failed`.
- **Data and tech:** Data: schema `pipeline`: builds (run_id, workflow_run_id, image_ref, digest). Tech: GitHub Actions workflow templates, docker/build-push-action.
- **MVP cut:** GitHub Actions and GHCR only. The StackProfile arrives from D1, so D3 does not call D2 directly.
- **Done when:** A push to the sample repository yields `ghcr.io/<org>/<app>:<sha>` and a `build.succeeded` event with a digest; a failing test yields `build.failed` with a log link.

#### D4 Registry & Scanner

**Owner** mem_3 | **Unit** Registry + CI step | **Wave** 2 | **Priority** MVP-lite | **Effort** 5 pd (MVP 2 pd)

- **Purpose:** Stores container images and checks them for known vulnerabilities.
- **Responsibilities:**
  - Configure the registry (GHCR for the MVP, Harbor for self-hosted installs) and the per-project image naming scheme.
  - Create pull secrets in each tenant namespace so private images can be pulled.
  - Apply a retention policy that keeps the last N images and never deletes the deployed or last-known-good image.
  - Run Trivy and expose the scan report per image digest.
- **Depends on:** Hard: C6 Secrets. Also needs: P2.
- **Required by:** Blocks: D3 Build provider. Also used by: D6 Cluster agent.
- **Interfaces:** Internal REST: `POST /internal/registry/pullsecret?project=`, `GET /internal/images/{digest}/scan`.
- **Data and tech:** Data: registry storage; schema `registry`: image_scans. Tech: GHCR or Harbor; Trivy in the build workflow.
- **MVP cut:** GHCR plus pull secrets; Trivy reports are shown but do not block a release.
- **Done when:** A tenant namespace pulls a private image successfully; a scan report is visible for each release.

#### D5 Manifest Renderer

**Owner** mem_2 | **Unit** pipeline-worker (library) | **Wave** 1 | **Priority** MVP | **Effort** 8 pd (MVP 6 pd)

- **Purpose:** Turns a simple project configuration into correct Kubernetes manifests. This is what lets users avoid writing YAML.
- **Responsibilities:**
  - A pure function: `render(ProjectConfig, imageRef) -> manifests[]` with no side effects.
  - Generate Namespace, Deployment (rolling update with `maxUnavailable: 0`, readiness and liveness probes, resource limits, restricted securityContext), Service, Ingress, NetworkPolicy and ResourceQuota; HPA as an option.
  - Validate output with kubeconform and protect it with golden-file tests.
  - Version the template set so an old release re-renders identically.
- **Depends on:** Hard: none (can start immediately). Also needs: contracts only (ProjectConfig schema).
- **Required by:** Blocks: D1 Orchestrator, D6 Cluster agent.
- **Interfaces:** Library: `render()`; optional internal `POST /internal/render` for debugging.
- **Data and tech:** Data: none. Tech: Helm library chart or code templates; kubeconform; snapshot tests.
- **MVP cut:** Deployment, Service, Ingress and NetworkPolicy; HPA added once scaling advice is built.
- **Done when:** 20 golden tests pass; `kubectl apply --dry-run=server` accepts every output; rendering the same input twice gives byte-identical manifests.

#### D6 Cluster Agent

**Owner** mem_2 | **Unit** cluster-agent | **Wave** 2 | **Priority** MVP | **Effort** 12 pd (MVP 10 pd)

- **Purpose:** The only component that holds Kubernetes credentials. It applies desired state and reports exactly what happened.
- **Responsibilities:**
  - Connect outbound to NATS, so the cluster API is never exposed to the platform or the internet.
  - Apply manifests with server-side apply and watch the rollout (Deployment status, pod events, probe failures) until ready or timed out.
  - Execute rollbacks by re-applying a previous release or using rollout undo.
  - On `project.created`, create the tenant namespace with quota, labels and NetworkPolicies; inject secrets resolved from C6.
  - Run with a least-privilege ClusterRole limited to tenant namespaces.
- **Depends on:** Hard: D5 Manifest renderer, C6 Secrets. Stub-first: D4 Registry / scan. Also needs: P1 (NATS), P2 (K3s).
- **Required by:** Blocks: D1 Orchestrator, D8 Health / rollback. Also used by: D7 Release ledger.
- **Interfaces:** No inbound ports. Events in: `deployment.requested`, `rollback.requested`, `project.created|deleted`. Events out: `deployment.applied|failed`, `rollback.completed|failed`.
- **Data and tech:** Data: stateless; state lives in Kubernetes and the release ledger. Tech: official Kubernetes client (fabric8, client-go or client-node); Helm chart for the agent itself.
- **MVP cut:** Single cluster; Deployment, Service, Ingress, Secret and NetworkPolicy kinds only.
- **Done when:** A bad image produces `deployment.failed` within the timeout while the previous version keeps serving; the agent's RBAC cannot read or write outside tenant namespaces.

#### D7 Release Ledger

**Owner** mem_1 | **Unit** control-api | **Wave** 2 | **Priority** MVP | **Effort** 4 pd (MVP 3 pd)

- **Purpose:** The history of every release, so a rollback always has a safe target.
- **Responsibilities:**
  - Record each release: revision, image digest, config hash, commit SHA and what triggered it.
  - Track status: deploying, healthy, unhealthy, rolled_back.
  - Compute `last_known_good`: the latest release that became healthy and stayed healthy for a configured window.
  - Provide the release timeline for the UI and release context for the AI.
- **Depends on:** Hard: none (can start immediately). Stub-first: D6 Cluster agent. Also needs: P1.
- **Required by:** Blocks: D8 Health / rollback. Also used by: D1 Orchestrator, A1 Incidents, A2 Context builder, F2 Pipelines UI.
- **Interfaces:** REST: `GET /projects/{id}/releases`. Internal REST: `GET /internal/projects/{id}/last-known-good`. Events in: `deployment.*`, `release.*`, `rollback.*`.
- **Data and tech:** Data: schema `ledger`: releases, release_events. Tech: PostgreSQL; idempotent consumers.
- **MVP cut:** As described; it is already small.
- **Done when:** After three releases with one failure, last-known-good returns the right revision; replaying all events creates no duplicate rows.

#### D8 Health Verifier & Rollback Controller

**Owner** mem_2 | **Unit** cluster-agent | **Wave** 3 | **Priority** MVP | **Effort** 8 pd (MVP 6 pd)

- **Purpose:** Makes the auto-healing decision deterministically (FR8). The AI is deliberately not in this loop.
- **Responsibilities:**
  - After `deployment.applied`, run a verification window: readiness, restart count, an HTTP health check, and optionally error rate and latency from Prometheus.
  - Publish `release.healthy` or `release.unhealthy`; on failure, or on a critical `alert.fired`, request a rollback to the last known good release from D7.
  - Guardrails: at most one automatic rollback per release, a loop breaker (stop after two rollbacks in 30 minutes), never roll back onto a release that was itself unhealthy.
  - Provide a manual rollback and a per-project switch to pause auto-heal.
- **Depends on:** Hard: D6 Cluster agent, D7 Release ledger, O3 Alerting. Stub-first: O1 Metrics.
- **Required by:** Also used by: F6 Settings UI.
- **Interfaces:** Events in: `deployment.applied|failed`, `alert.fired`. Events out: `release.healthy|unhealthy`, `rollback.requested`, `rollback.triggered`. REST (via control-api): `POST /projects/{id}/rollback`, `PUT /projects/{id}/autoheal`.
- **Data and tech:** Data: schema `health`: verification_runs, policies. Tech: runs inside cluster-agent for Kubernetes access; Prometheus HTTP client.
- **MVP cut:** Readiness, restarts and an HTTP check; Prometheus-based error-rate checks are optional.
- **Done when:** A crash-looping release is rolled back in under two minutes; the loop breaker is covered by an automated test.

### 4.3 Observability and platform infrastructure (O, P)

#### O1 Metrics Collection

**Owner** mem_3 | **Unit** Prometheus stack | **Wave** 1 | **Priority** MVP | **Effort** 4 pd (MVP 3 pd)

- **Purpose:** Collects application and cluster metrics (FR5).
- **Responsibilities:**
  - Deploy Prometheus with kube-state-metrics and node-exporter.
  - Discover tenant workloads automatically and relabel every series with org and project taken from namespace labels.
  - Use ingress-controller metrics so every app gets request rate, error rate and latency without adding instrumentation.
  - Size storage and retention (about 15 days).
- **Depends on:** Hard: none (can start immediately). Also needs: P2.
- **Required by:** Blocks: O3 Alerting, O4 Dashboards, O5 Telemetry query. Also used by: D8 Health / rollback.
- **Interfaces:** Prometheus HTTP API (internal only); scrape configuration and the label contract.
- **Data and tech:** Data: time-series database on a PersistentVolume. Tech: Prometheus, kube-state-metrics, node-exporter.
- **MVP cut:** Pod CPU, memory, restarts and ingress request metrics.
- **Done when:** A query shows per-project CPU and request rate; the project label is present on every series.

#### O2 Log Pipeline

**Owner** mem_3 | **Unit** Alloy + Loki | **Wave** 1 | **Priority** MVP | **Effort** 4 pd (MVP 3 pd)

- **Purpose:** Collects all application logs in one central place (FR5).
- **Responsibilities:**
  - Run Grafana Alloy as a DaemonSet that tails container logs.
  - Label each line with org, project, release and pod; parse JSON logs.
  - Mask known secret patterns before shipping; ship Kubernetes events too.
  - Set per-tenant rate limits and a retention period (about 7 days).
- **Depends on:** Hard: none (can start immediately). Also needs: P2.
- **Required by:** Blocks: O4 Dashboards, O5 Telemetry query.
- **Interfaces:** Loki push API (internal only); documented label contract shared with O5.
- **Data and tech:** Data: Loki chunks on filesystem or MinIO. Tech: Grafana Alloy, Loki in single-binary mode.
- **MVP cut:** Stdout logs and Kubernetes events.
- **Done when:** A query for `{project="x"}` returns fresh logs within 5 seconds; the label contract is written down.

#### O3 Alerting

**Owner** mem_3 | **Unit** Alertmanager + control-api receiver | **Wave** 2 | **Priority** MVP-lite | **Effort** 5 pd (MVP 3 pd)

- **Purpose:** Turns raw metrics into actionable alerts (FR6).
- **Responsibilities:**
  - Provide per-project rule templates: crash loop, high restart count, 5xx rate, high latency, OOMKilled.
  - Configure Alertmanager grouping and inhibition to avoid alert storms.
  - Implement a small receiver package inside control-api (`POST /internal/alerts`, shared-token protected) that publishes `alert.fired` and `alert.resolved`.
  - Generate the rules for a project when `project.created` arrives.
- **Depends on:** Hard: O1 Metrics. Also needs: P1 (NATS); control-api hosts the webhook receiver.
- **Required by:** Blocks: D8 Health / rollback.
- **Interfaces:** Alertmanager webhook to `POST /internal/alerts`. Events out: `alert.fired`, `alert.resolved` (with project, release, severity, correlation ID).
- **Data and tech:** Data: PrometheusRule resources; schema `alerts`: alert_log (de-duplication). Tech: Prometheus rules, Alertmanager.
- **MVP cut:** Four rules: crash loop, restarts, 5xx above 5 percent, p95 latency.
- **Done when:** A crash-looping sample app produces `alert.fired` within 60 seconds end to end; this measured figure becomes your documented NFR6 target.

#### O4 Dashboard Provisioner & Embed Proxy

**Owner** mem_3 | **Unit** telemetry-gateway | **Wave** 3 | **Priority** MVP-lite | **Effort** 6 pd (MVP 3 pd)

- **Purpose:** Gives every project its own Grafana dashboards and lets the web UI embed them safely (FR6, NFR3).
- **Responsibilities:**
  - On `project.created`, create a Grafana folder and dashboards from templates (health, resources, logs) through the Grafana API.
  - Enforce the project filter so a dashboard can only show that project's data.
  - Issue short-lived signed embed URLs only to users that C3 authorizes; set frame-ancestors and kiosk mode.
  - Delete dashboards on `project.deleted`.
- **Depends on:** Hard: O1 Metrics, O2 Log pipeline. Stub-first: C3 Tenancy / RBAC, C4 Project service. Also needs: P2 (Grafana).
- **Required by:** Blocks: F4 Dashboards UI.
- **Interfaces:** REST: `GET /projects/{id}/dashboards` returns embed URLs. Events in: `project.created|deleted`.
- **Data and tech:** Data: Grafana database; schema `dashboards`: uid mapping. Tech: Grafana provisioning API, JWT or auth-proxy login, small proxy service.
- **MVP cut:** One dashboard template with an enforced project variable.
- **Done when:** User A cannot open project B's panel by editing the URL; the embedded panel renders inside the web app.

#### O5 Telemetry Query Service

**Owner** mem_3 | **Unit** telemetry-gateway | **Wave** 2 | **Priority** MVP | **Effort** 6 pd (MVP 4 pd)

- **Purpose:** A single tenant-safe API for logs and metrics, used by the web UI and by the AI.
- **Responsibilities:**
  - `GET /projects/{id}/logs` with filters for level, release, time and text; LogQL is built on the server, never accepted from users.
  - `GET /projects/{id}/metrics/summary` with CPU, memory, restarts, request rate, error rate and p95 latency.
  - Always inject the project label; cap the time range and result size; paginate; offer live tail over SSE.
  - Return normalized JSON that A2 can consume directly.
- **Depends on:** Hard: O1 Metrics, O2 Log pipeline. Stub-first: C3 Tenancy / RBAC.
- **Required by:** Blocks: A2 Context builder, F3 Logs UI. Also used by: F4 Dashboards UI.
- **Interfaces:** REST for the UI and an internal variant for A2 (service token).
- **Data and tech:** Data: stateless; optional Redis cache. Tech: Loki and Prometheus HTTP clients; OpenAPI contract.
- **MVP cut:** Log search plus six summary metrics.
- **Done when:** Injection attempts (closing braces, label overrides) cannot escape the tenant; a 24-hour query returns in under one second.

#### P1 Data Platform

**Owner** mem_3 | **Unit** PostgreSQL, Redis, NATS | **Wave** 1 | **Priority** MVP | **Effort** 6 pd (MVP 5 pd)

- **Purpose:** Provides the shared state infrastructure for the whole platform.
- **Responsibilities:**
  - PostgreSQL with one schema and one database role per module owner; connection pooling.
  - Redis for caching and SSE fan-out; NATS JetStream with streams per domain, durable consumers, retention and a dead-letter stream.
  - Migration tooling and conventions (Flyway or Prisma) and a shared outbox library.
  - Automated backups with a rehearsed restore, and a local Docker Compose file.
- **Depends on:** Hard: none (can start immediately). Also needs: P2 for production; none locally.
- **Required by:** Every backend module.
- **Interfaces:** Connection strings via secrets; stream definitions in `contracts/events`; `make dbmigrate`.
- **Data and tech:** Data: owns the physical databases; every module owns its own schema. Tech: PostgreSQL 16, Redis 7, NATS 2.x JetStream, Flyway.
- **MVP cut:** Single instances on persistent volumes with a nightly backup.
- **Done when:** Each module can run its migrations locally and in the cluster; a restore from backup has been rehearsed; stream configuration lives in the repository.

#### P2 Platform Delivery

**Owner** mem_3 | **Unit** K3s, Helm, CI | **Wave** 1 | **Priority** MVP | **Effort** 10 pd (MVP 8 pd)

- **Purpose:** Builds, deploys and operates the platform itself and the cluster that tenant apps run on.
- **Responsibilities:**
  - Bootstrap K3s on one or more VMs with ingress, cert-manager and a storage class.
  - Provide a Helm chart per deployable unit plus an umbrella chart, and CI for the platform repository (lint, test, build, helm lint, deploy to staging).
  - Deploy Prometheus, Loki, Alloy, Grafana and Ollama (with a pulled model and resource limits).
  - Manage platform secrets (Sealed Secrets), environments (local kind, staging, demo) and runbooks.
- **Depends on:** Hard: none (can start immediately).
- **Required by:** Every module (cluster, ingress, Helm charts, CI/CD).
- **Interfaces:** `make up` for a local stack, Helm values per environment, written runbooks.
- **Data and tech:** Data: none. Tech: K3s, Helm, GitHub Actions, Sealed Secrets, kind for local use.
- **MVP cut:** One-node K3s on a VM, one umbrella chart, automatic deploy of main to staging.
- **Done when:** `make up` produces a working stack on a fresh laptop in under 15 minutes; merging to main deploys to staging automatically.

### 4.4 Intelligence (A)

#### A1 Incident Service

**Owner** mem_4 | **Unit** control-api | **Wave** 2 | **Priority** MVP-lite | **Effort** 5 pd (MVP 3 pd)

- **Purpose:** Correlates many raw signals into one incident with a readable timeline.
- **Responsibilities:**
  - Consume `alert.fired`, `build.failed`, `deployment.failed`, `release.unhealthy` and `rollback.*`.
  - Group signals by project and release within a time window; track state (open, mitigated, resolved).
  - Publish `incident.opened` and `diagnosis.requested`; expose the incident API to the UI.
  - Auto-resolve when the release has been healthy for a configured period.
- **Depends on:** Hard: none (can start immediately). Stub-first: D7 Release ledger. Also needs: P1 (NATS).
- **Required by:** Blocks: A2 Context builder, F5 Incidents / AI UI. Also used by: A5 Diagnostic engine.
- **Interfaces:** REST: `GET /projects/{id}/incidents`, `GET /incidents/{id}`. Events in and out as listed above.
- **Data and tech:** Data: schema `incidents`: incidents, timeline_events. Tech: package inside control-api; simple rule-based correlation.
- **MVP cut:** Group by project and release; three states.
- **Done when:** The crash-loop scenario creates exactly one incident with at least four timeline entries even when ten alerts fire.

#### A2 Context Builder

**Owner** mem_4 | **Unit** ai-service | **Wave** 3 | **Priority** MVP | **Effort** 6 pd (MVP 5 pd)

- **Purpose:** Prepares small, safe and useful input for the language model.
- **Responsibilities:**
  - Fetch log and metric windows before and after the release time through O5.
  - De-duplicate repeated lines, group stack traces and put errors first.
  - Redact secrets and personal data (token patterns, keys, emails, IPs, and values known to C6).
  - Treat logs as untrusted input: delimit them as data and neutralize instruction-like text.
  - Fit the result into the target model's token budget by priority.
- **Depends on:** Hard: O5 Telemetry query, A1 Incidents. Stub-first: D7 Release ledger.
- **Required by:** Blocks: A5 Diagnostic engine, A6 Chat service.
- **Interfaces:** Library: `build(incidentId, options) -> DiagnosticContext` (JSON).
- **Data and tech:** Data: stateless; may store the context snapshot for reproducibility. Tech: Python (FastAPI), regex and detect-secrets style redaction, approximate tokenizer.
- **MVP cut:** Logs, six metrics and release information.
- **Done when:** A redaction test suite of 50 sample secrets passes completely; a 10 MB log excerpt is reduced to under about 6,000 tokens.

#### A3 Prompt Manager

**Owner** mem_4 | **Unit** ai-service (library) | **Wave** 1 | **Priority** MVP-lite | **Effort** 3 pd (MVP 2 pd)

- **Purpose:** Versioned prompt templates, so AI quality can be improved and measured instead of guessed.
- **Responsibilities:**
  - Templates for diagnosis, fix suggestions, scaling advice and chat grounding, each with a required JSON output schema.
  - Semantic versioning and a changelog; model-specific variants (Llama 3 versus cloud models).
  - A golden test set of recorded failures with the expected root cause, and a script that scores each prompt version.
- **Depends on:** Hard: none (can start immediately).
- **Required by:** Blocks: A5 Diagnostic engine.
- **Interfaces:** Library: `render(template, version, context)`.
- **Data and tech:** Data: YAML files in the repository; optional `prompt_runs` table. Tech: Jinja2 and YAML.
- **MVP cut:** Files in the repository, no admin UI.
- **Done when:** The evaluation script scores a prompt version against 15 seeded failures and prints a comparable result.

#### A4 LLM Gateway

**Owner** mem_4 | **Unit** ai-service | **Wave** 1 | **Priority** MVP | **Effort** 6 pd (MVP 5 pd)

- **Purpose:** One interface to every model provider, delivering the pluggable AI requirement (NFR5).
- **Responsibilities:**
  - A unified `complete(messages, schema?)` with streaming; adapters for Ollama, OpenAI and Gemini.
  - Provider selection per project, timeouts, retries with jitter and an optional local-to-cloud fallback.
  - A concurrency limit and queue, because a local model is slow and memory hungry.
  - Latency and usage metrics; cloud API keys fetched from C6.
- **Depends on:** Hard: none (can start immediately). Also needs: P2 (Ollama runtime); C6 for cloud keys.
- **Required by:** Blocks: A5 Diagnostic engine, A6 Chat service. Also used by: F6 Settings UI.
- **Interfaces:** Library and internal REST: `POST /llm/complete`.
- **Data and tech:** Data: optional usage table. Tech: Python httpx, Ollama API, OpenAI and Gemini SDKs.
- **MVP cut:** Ollama plus one cloud provider.
- **Done when:** Switching provider by configuration alone yields a valid JSON diagnosis from both; a timeout produces a graceful "AI unavailable" result, not an error.

#### A5 Diagnostic Engine

**Owner** mem_4 | **Unit** ai-service | **Wave** 4 | **Priority** MVP | **Effort** 6 pd (MVP 5 pd)

- **Purpose:** Produces the plain-English diagnosis that the proposal promises (FR7).
- **Responsibilities:**
  - On `diagnosis.requested`, run A2, then A3, then A4.
  - Require structured output: summary, probable cause, evidence lines, fix steps, scaling advice and a confidence value; validate it and retry once with a repair prompt.
  - Attach the log lines used as evidence, which discourages hallucination.
  - Store the result with prompt version and model; publish `diagnosis.completed`. It never executes actions.
- **Depends on:** Hard: A2 Context builder, A3 Prompt manager, A4 LLM gateway. Stub-first: A1 Incidents.
- **Required by:** Blocks: A6 Chat service, F5 Incidents / AI UI.
- **Interfaces:** Events in: `diagnosis.requested`. Events out: `diagnosis.completed|failed`. REST: `GET /incidents/{id}/diagnosis`.
- **Data and tech:** Data: schema `ai`: diagnoses (JSON, prompt version, model). Tech: Python, FastAPI, pydantic.
- **MVP cut:** Diagnosis, fix steps and basic scaling advice.
- **Done when:** On the 15 seeded failures the primary cause is correct in at least 70 percent of cases (record the real figure for your evaluation chapter).

#### A6 Chat Service

**Owner** mem_4 | **Unit** ai-service | **Wave** 5 | **Priority** MVP-lite | **Effort** 6 pd (MVP 3 pd)

- **Purpose:** The conversational troubleshooting drawer: the user asks follow-up questions about an incident.
- **Responsibilities:**
  - Chat sessions bound to an incident or project, grounded in the stored diagnosis and fresh context from A2.
  - Streaming replies over SSE; bounded conversation memory.
  - Read-only tools only (for example "show errors from the last 10 minutes"); rate and length limits.
  - Prompt-injection guard: the model never follows instructions found inside log text.
- **Depends on:** Hard: A5 Diagnostic engine, A4 LLM gateway, A2 Context builder. Stub-first: C2 Identity.
- **Required by:** Also used by: F5 Incidents / AI UI.
- **Interfaces:** REST: `POST /ai/chat/sessions`, `POST /ai/chat/{id}/messages` (SSE), `GET /ai/chat/{id}`.
- **Data and tech:** Data: schema `ai`: chat_sessions, chat_messages. Tech: Python FastAPI with SSE streaming.
- **MVP cut:** Questions and answers grounded in one incident; no extra tools beyond a context refresh.
- **Done when:** The assistant cites log lines, stays on topic and refuses to reveal its system prompt.

### 4.5 Frontend (F)

#### F0 App Shell & Design System

**Owner** mem_1 | **Unit** web | **Wave** 1 | **Priority** MVP | **Effort** 8 pd (MVP 6 pd)

- **Purpose:** The foundation every other page is built on.
- **Responsibilities:**
  - React and TypeScript (Vite), routing, layout, authentication guard and an API client generated from the OpenAPI files.
  - A small design system: buttons, tables, status badges, empty states, toasts, dark mode.
  - An SSE hook for live updates and consistent loading and error patterns.
  - A mock server (MSW) so the other three members can build pages before their backends exist.
- **Depends on:** Hard: none (can start immediately). Stub-first: C2 Identity. Also needs: contracts (OpenAPI).
- **Required by:** Blocks: F1 Projects UI, F2 Pipelines UI, F3 Logs UI, F4 Dashboards UI, F5 Incidents / AI UI, F6 Settings UI.
- **Interfaces:** Consumes `GET /me` and the OpenAPI contracts; exports shared components.
- **Data and tech:** Data: none (client state only). Tech: React, TypeScript, Vite, TanStack Query, MSW, Storybook (optional).
- **MVP cut:** English left-to-right only; Arabic and RTL support is a stretch goal.
- **Done when:** Everyone can run the web app against mocks with one command; the login guard works against the real C2.

#### F1 Projects & Repositories UI

**Owner** mem_1 | **Unit** web | **Wave** 4 | **Priority** MVP | **Effort** 8 pd (MVP 5 pd)

- **Purpose:** The one-click experience: connect a repository and see the project's state.
- **Responsibilities:**
  - A guided wizard: sign in, choose a repository, review the detected stack, confirm settings, deploy.
  - Project list with status, and a project overview page with the latest release and health.
  - Clear error states when stack detection fails.
- **Depends on:** Hard: F0 App shell, C4 Project service.
- **Required by:** Blocks: nothing; it is a leaf module.
- **Interfaces:** Calls C4, and C5 through C4.
- **Data and tech:** Data: none. Tech: React.
- **MVP cut:** Wizard with three steps; no bulk operations.
- **Done when:** A new user with no DevOps knowledge connects a repository and starts a first deployment without touching YAML.

#### F2 Pipelines & Live Build Status UI

**Owner** mem_2 | **Unit** web | **Wave** 5 | **Priority** MVP | **Effort** 8 pd (MVP 6 pd)

- **Purpose:** Shows what the platform is doing right now and what it did before.
- **Responsibilities:**
  - Run list and run detail with a step timeline that mirrors the D1 state machine, updating live over SSE.
  - Cancel and redeploy buttons; release history with a manual rollback button.
  - Links from a failed step to its log excerpt and to the AI diagnosis.
- **Depends on:** Hard: F0 App shell, D1 Orchestrator, C8 Realtime / notify. Stub-first: D7 Release ledger.
- **Required by:** Blocks: nothing; it is a leaf module.
- **Interfaces:** Calls D1 and D7 REST APIs; subscribes to C8.
- **Data and tech:** Data: none. Tech: React with the shared SSE hook.
- **MVP cut:** No pipeline comparison or diff views.
- **Done when:** A push in GitHub appears in the UI within seconds and advances through every state without a page refresh.

#### F3 Logs Viewer UI

**Owner** mem_3 | **Unit** web | **Wave** 3 | **Priority** MVP | **Effort** 6 pd (MVP 4 pd)

- **Purpose:** Central log search without leaving the platform.
- **Responsibilities:**
  - Search and filter by time range, level, release and text; live tail.
  - Virtualized list for large results; level colouring; shareable links.
  - An "Explain this error" action that sends the selected lines to the AI drawer.
- **Depends on:** Hard: F0 App shell, O5 Telemetry query.
- **Required by:** Blocks: nothing; it is a leaf module.
- **Interfaces:** Calls O5; opens the F5 drawer.
- **Data and tech:** Data: none. Tech: React with a virtualized list.
- **MVP cut:** Search, filters and live tail.
- **Done when:** Searching 24 hours of logs feels instant and a user can select lines and ask the AI about them.

#### F4 Dashboards UI

**Owner** mem_3 | **Unit** web | **Wave** 4 | **Priority** MVP-lite | **Effort** 6 pd (MVP 3 pd)

- **Purpose:** Embedded health and performance dashboards.
- **Responsibilities:**
  - Embed the Grafana panels returned by O4 in an iframe with a time-range picker.
  - Summary cards (status, CPU, memory, error rate) from O5.
  - A clear message when metrics are not available yet for a new project.
- **Depends on:** Hard: F0 App shell, O4 Dashboards. Stub-first: O5 Telemetry query.
- **Required by:** Blocks: nothing; it is a leaf module.
- **Interfaces:** Calls O4 and O5.
- **Data and tech:** Data: none. Tech: React; iframe embedding.
- **MVP cut:** One dashboard and four summary cards.
- **Done when:** Health and resource panels render for the selected project and nothing from other projects is reachable.

#### F5 Incidents & AI Drawer UI

**Owner** mem_4 | **Unit** web | **Wave** 5 | **Priority** MVP | **Effort** 10 pd (MVP 7 pd)

- **Purpose:** The most visible part of the project: incidents explained in plain English.
- **Responsibilities:**
  - Incident list and detail with a timeline of alerts, rollback and diagnosis.
  - A diagnosis card: cause, evidence lines, fix steps and scaling advice, with a copy button.
  - The chat drawer (streaming) opened from incidents, logs and pipeline failures.
  - Thumbs up or down feedback stored for improving prompts.
- **Depends on:** Hard: F0 App shell, A1 Incidents, A5 Diagnostic engine. Stub-first: A6 Chat service, C8 Realtime / notify.
- **Required by:** Blocks: nothing; it is a leaf module.
- **Interfaces:** Calls A1, A5, A6; subscribes to C8.
- **Data and tech:** Data: none. Tech: React; SSE streaming.
- **MVP cut:** Start with the incident list and diagnosis card in wave 4; add the chat drawer when A6 lands.
- **Done when:** After a seeded failure, the user sees the rollback, the cause and the suggested fix without reading a raw log.

#### F6 Settings, Secrets & Members UI

**Owner** mem_1 | **Unit** web | **Wave** 3 | **Priority** MVP-lite | **Effort** 6 pd (MVP 3 pd)

- **Purpose:** Everything a project owner configures.
- **Responsibilities:**
  - Environment variable editor with write-only values.
  - Members and roles; AI provider choice (Ollama, OpenAI, Gemini) and key entry.
  - Auto-heal switch and thresholds; project deletion with confirmation.
- **Depends on:** Hard: F0 App shell, C3 Tenancy / RBAC, C6 Secrets. Stub-first: D8 Health / rollback, A4 LLM gateway.
- **Required by:** Blocks: nothing; it is a leaf module.
- **Interfaces:** Calls C3, C6, D8 and A4 configuration endpoints.
- **Data and tech:** Data: none. Tech: React forms with schema validation.
- **MVP cut:** Environment variables, AI provider and auto-heal switch; members UI is minimal.
- **Done when:** A secret saved in the UI cannot be read back, and it reaches the running container as an environment variable.

---

## 5. Dependencies

### 5.1 How to read the dependency graph

Three kinds of dependency exist:

- A **hard dependency** means module B cannot be finished or tested without module A (for example D1 needs D6 to deploy anything).
- A **stub-first dependency** means B calls A, but the contract is frozen in Step 0, so B starts against a stub and integrates later.
- An **infrastructure dependency** (P1 database and bus, P2 cluster) is shared by almost every module and is simply expected to be usable at the end of wave 1.

Waves are ordered by hard dependencies only.

**Figure 4. Modules by build wave and owner** (thick arrows in the original figure marked where one member must wait for another; those are listed in 5.3).

| Wave | mem_1 (core platform and security) | mem_2 (delivery pipeline) | mem_3 (observability and infrastructure) | mem_4 (intelligence and realtime) |
|---|---|---|---|---|
| **Wave 1** Foundations (wk 10-14) | C1, C2, C6, F0 | D5 | O1, O2, P1, P2 | A3, A4 |
| **Wave 2** Backbone (wk 15-17) | C3, C5, D7 | D6 | D4, O3, O5 | C7 (stretch), C8, A1 |
| **Wave 3** Pipeline core (wk 18-20) | C4, F6 | D2, D3, D8 | O4, F3 | A2 |
| **Wave 4** Integration (wk 20-22) | F1 | D1 | F4 | A5 |
| **Wave 5** Experience (wk 22-24) | - | F2 | - | A6, F5 |

### 5.2 Full dependency matrix

| Module | Owner | Wave | Hard dependencies | Stub-first | Unblocks |
|---|---|---|---|---|---|
| C1 Edge gateway | mem_1 | 1 | none | - | (leaf) |
| C2 Identity | mem_1 | 1 | none | C1, C6 | C3, C5, C8 |
| C3 Tenancy / RBAC | mem_1 | 2 | C2 | - | C4, F6 |
| C4 Project service | mem_1 | 3 | C3, C5 | C6 | D1, F1 |
| C5 GitHub adapter | mem_1 | 2 | C2, C6 | - | C4, D1, D2, D3 |
| C6 Secrets | mem_1 | 1 | none | C3 | C5, D3, D4, D6, F6 |
| C7 Audit log | mem_4 | 2 | none | - | (leaf) |
| C8 Realtime / notify | mem_4 | 2 | C2 | C3 | F2 |
| D1 Orchestrator | mem_2 | 4 | C4, C5, D2, D3, D5, D6 | D7 | F2 |
| D2 Stack detector | mem_2 | 3 | C5 | - | D1 |
| D3 Build provider | mem_2 | 3 | C5, C6, D4 | D2 | D1 |
| D4 Registry / scan | mem_3 | 2 | C6 | - | D3 |
| D5 Manifest renderer | mem_2 | 1 | none | - | D1, D6 |
| D6 Cluster agent | mem_2 | 2 | D5, C6 | D4 | D1, D8 |
| D7 Release ledger | mem_1 | 2 | none | D6 | D8 |
| D8 Health / rollback | mem_2 | 3 | D6, D7, O3 | O1 | (leaf) |
| O1 Metrics | mem_3 | 1 | none | - | O3, O4, O5 |
| O2 Log pipeline | mem_3 | 1 | none | - | O4, O5 |
| O3 Alerting | mem_3 | 2 | O1 | - | D8 |
| O4 Dashboards | mem_3 | 3 | O1, O2 | C3, C4 | F4 |
| O5 Telemetry query | mem_3 | 2 | O1, O2 | C3 | A2, F3 |
| P1 Data platform | mem_3 | 1 | none | - | (leaf) |
| P2 Platform delivery | mem_3 | 1 | none | - | (leaf) |
| A1 Incidents | mem_4 | 2 | none | D7 | A2, F5 |
| A2 Context builder | mem_4 | 3 | O5, A1 | D7 | A5, A6 |
| A3 Prompt manager | mem_4 | 1 | none | - | A5 |
| A4 LLM gateway | mem_4 | 1 | none | - | A5, A6 |
| A5 Diagnostic engine | mem_4 | 4 | A2, A3, A4 | A1 | A6, F5 |
| A6 Chat service | mem_4 | 5 | A5, A4, A2 | C2 | (leaf) |
| F0 App shell | mem_1 | 1 | none | C2 | F1, F2, F3, F4, F5, F6 |
| F1 Projects UI | mem_1 | 4 | F0, C4 | - | (leaf) |
| F2 Pipelines UI | mem_2 | 5 | F0, D1, C8 | D7 | (leaf) |
| F3 Logs UI | mem_3 | 3 | F0, O5 | - | (leaf) |
| F4 Dashboards UI | mem_3 | 4 | F0, O4 | O5 | (leaf) |
| F5 Incidents / AI UI | mem_4 | 5 | F0, A1, A5 | A6, C8 | (leaf) |
| F6 Settings UI | mem_1 | 3 | F0, C3, C6 | D8, A4 | (leaf) |

### 5.3 Cross-member dependencies

These are the places where one member's work blocks another's. Each needs a frozen contract in Step 0 and a stub that the waiting member can use meanwhile.

| Provider module | Owner | Consumer module | Owner | Contract to agree |
|---|---|---|---|---|
| C2 Identity | mem_1 | C8 Realtime / notify | mem_4 | `authenticate()` middleware and JWT claims |
| C4 Project service | mem_1 | D1 Orchestrator | mem_2 | ProjectConfig v1 schema and `GET /internal/projects/{id}/config` |
| C5 GitHub adapter | mem_1 | D1 Orchestrator | mem_2 | `repo.push.received` event schema |
| C5 GitHub adapter | mem_1 | D2 Stack detector | mem_2 | `GET /internal/github/repos/{repo}/files` |
| C5 GitHub adapter | mem_1 | D3 Build provider | mem_2 | `POST /internal/github/dispatch` and `workflow.completed` event |
| C6 Secrets | mem_1 | D3 Build provider | mem_2 | `POST /internal/secrets/resolve` for registry credentials |
| C6 Secrets | mem_1 | D4 Registry / scan | mem_3 | Resolve API for registry credentials |
| C6 Secrets | mem_1 | D6 Cluster agent | mem_2 | Resolve API to inject project secrets |
| D7 Release ledger | mem_1 | D8 Health / rollback | mem_2 | `GET /internal/projects/{id}/last-known-good` |
| F0 App shell | mem_1 | F2 Pipelines UI | mem_2 | Shell, generated API client, design system, mock server |
| F0 App shell | mem_1 | F3 Logs UI | mem_3 | Shell, generated API client, design system, mock server |
| F0 App shell | mem_1 | F4 Dashboards UI | mem_3 | Shell, generated API client, design system, mock server |
| F0 App shell | mem_1 | F5 Incidents / AI UI | mem_4 | Shell, generated API client, design system, mock server |
| D4 Registry / scan | mem_3 | D3 Build provider | mem_2 | Image naming scheme and pull credentials |
| O3 Alerting | mem_3 | D8 Health / rollback | mem_2 | `alert.fired` event schema |
| O5 Telemetry query | mem_3 | A2 Context builder | mem_4 | Normalized logs and metrics JSON from the internal query API |
| C8 Realtime / notify | mem_4 | F2 Pipelines UI | mem_2 | SSE stream and event envelope |

### 5.4 Critical path

- **Delivery chain:** C2 Identity, then C5 GitHub adapter, then D3 Build provider, then D1 Orchestrator, then F2 Pipelines UI. Five steps; a slip anywhere delays the first end-to-end deployment.
- **Secrets chain:** C6 Secrets, then D4 Registry, then D3 Build provider, then D1. D3 cannot push images without registry credentials.
- **Intelligence chain:** O1 and O2, then O5 Telemetry query, then A2 Context builder, then A5 Diagnostic engine, then F5 Incidents UI.
- **How to protect them:** mem_2 builds the D1 skeleton with fake adapters during waves 1 and 2; mem_1 delivers C6 crypto and C5 file and dispatch endpoints first; mem_3 delivers O5 with static sample data before the real data stores are fully tuned.

---

## 6. Build order

The order follows the dependency waves from section 5. A wave starts when its inputs have a frozen contract and a stub, not when the previous wave is completely finished, so waves overlap in the calendar. The week numbers use your proposal timeline (Project 1 weeks 1 to 14, Project 2 weeks 15 to 26).

### 6.1 Step 0: contracts and shared environment (weeks 5 to 9)

Nothing else should start before these exist, because every later integration depends on them.

| Artifact | Owner | Content |
|---|---|---|
| Monorepo and conventions | mem_1 | Repository layout (Appendix A), CODEOWNERS, branch and PR rules, lint and CI skeleton. |
| OpenAPI files | Each owner for own APIs | One file per API under `contracts/openapi/`, including internal endpoints. Generated clients for web and services. |
| Event schemas and catalog | Producer owns each event; mem_2 coordinates | JSON Schema per event, the common envelope, subject names and stream configuration (section 3.4). |
| Shared data models | mem_2 with mem_1 | ProjectConfig and StackProfile schemas. |
| Database schemas | Each owner for own schema | Entity diagrams and first migrations, one schema per module. |
| Local environment | mem_3 | `make up` with PostgreSQL, Redis, NATS and a kind cluster; documented in under one page. |
| Failure scenario list | mem_4 | Ten seeded failure types with the expected diagnosis, used for AI evaluation and tests. |
| Technology decisions | All | Backend language and framework, GitHub OAuth versus GitHub App, registry, cluster hosting (section 9.3). |

### 6.2 Waves

| Wave | Weeks | Goal | Modules | Exit criteria |
|---|---|---|---|---|
| Step 0 | Weeks 5 to 9 | Contracts, schemas, repository, local environment, technology decisions. | All members (see 6.1) | Milestone M0: contracts frozen at v0.1. |
| Wave 1 Foundations | Weeks 10 to 14 | Everything with no upstream module: infrastructure, front door, crypto core, renderer, LLM runtime, design system. | mem_1: C1, C2, C6, F0; mem_2: D5; mem_3: O1, O2, P1, P2; mem_4: A3, A4 | `make up` runs the full stack; GitHub login works; sample app metrics and logs visible; D5 renders a valid manifest; A4 gets a completion from Ollama. |
| Wave 2 Backbone | Weeks 15 to 17 | The event-driven backbone: tenancy, GitHub adapter, cluster agent, ledger, alerting, telemetry query, incidents, realtime. | mem_1: C3, C5, D7; mem_2: D6; mem_3: D4, O3, O5; mem_4: C7, C8, A1 | A webhook becomes `repo.push.received`; the agent applies a manifest from an event; an alert reaches control-api; incidents are created from events. |
| Wave 3 Pipeline core | Weeks 18 to 20 | Build and deploy for real, rollback logic, dashboards, context builder, first UI pages. | mem_1: C4, F6; mem_2: D2, D3, D8; mem_3: O4, F3; mem_4: A2 | Detection, build and registry work for the sample app; a crashing release is rolled back automatically; redacted AI context is produced. |
| Wave 4 Integration | Weeks 20 to 22 | Join everything: the orchestrator, diagnosis, projects and dashboards UI. | mem_1: F1; mem_2: D1; mem_3: F4; mem_4: A5 | D1 runs push to deploy to verify; diagnosis API returns structured JSON. |
| Wave 5 Experience | Weeks 22 to 24 | Chat, pipelines UI, incidents UI. Feature freeze at the end. | mem_2: F2; mem_4: A6, F5 | All seven frontend modules usable; chat drawer works; feature freeze. |
| Hardening | Weeks 23 to 26 | End-to-end and failure simulation tests, security audit, performance measurements, documentation, defense. | All members | Milestone M6: tested, documented, defended. |

### 6.3 Per-member sequence

Each row is one member; each column is the wave in which they finish that module. Work for a later wave may start earlier when its inputs exist (for example mem_2 starts the D1 skeleton in wave 1).

| Member | Wave 1 | Wave 2 | Wave 3 | Wave 4 | Wave 5 |
|---|---|---|---|---|---|
| mem_1 | C1, C2, C6, F0 | C3, C5, D7 | C4, F6 | F1 | - |
| mem_2 | D5 | D6 | D2, D3, D8 | D1 | F2 |
| mem_3 | O1, O2, P1, P2 | D4, O3, O5 | O4, F3 | F4 | - |
| mem_4 | A3, A4 | C7, C8, A1 | A2 | A5 | A6, F5 |

### 6.4 First five working days

**mem_1**
- Create the monorepo, CODEOWNERS, lint and CI skeleton (day 1).
- Register the GitHub OAuth application and write the C2 login flow skeleton.
- Write the C6 crypto core (encrypt and decrypt) so C2 can store tokens.
- Scaffold F0 with the mock server so other members can start pages.

**mem_2**
- Write the ProjectConfig and StackProfile schemas with mem_1 (day 1 to 2).
- Build D5 with golden tests; this module needs nothing else.
- Create the D1 state machine skeleton with fake adapters.
- Collect five fixture repositories for D2.

**mem_3**
- Create the local stack: Docker Compose or kind with PostgreSQL, Redis and NATS (day 1 to 3).
- Bootstrap K3s on the shared VM; publish `make up` instructions.
- Deploy Prometheus, Loki and Alloy; define and document the label contract (org, project, release).
- Define NATS streams and the shared outbox library with mem_1.

**mem_4**
- Deploy Ollama and build the A4 gateway with one provider.
- Write the first A3 prompt files and the JSON output schema.
- Start the failure dataset: 10 seeded-bug sample apps (crash on start, missing env var, out of memory, bad port, slow query, and so on).
- Define the A1 incident schema and the event consumers.

### 6.5 Milestones

| ID | Target | What can be demonstrated | Built in | Proposal stage |
|---|---|---|---|---|
| M0 | Week 9 | Contracts frozen: OpenAPI files, event schemas, database schemas, repo layout, `make up` skeleton. | Step 0 | Stage 2 (Architecture) |
| M1 | Week 14 | Walking skeleton: full local stack, GitHub login, sample app telemetry visible, manifest rendering, LLM answers. | Wave 1 | Stage 3 (Prototype validation) |
| M2 | Week 17 | Event backbone: webhook to event, cluster-agent applies a manifest, alert reaches control-api, incidents created. | Wave 2 | Stage 4 (Core pipeline) |
| M3 | Week 20 | Push to deploy with automatic rollback of a broken release, on one sample Node.js repository. | Wave 3 | Stage 4 to 5 |
| M4 | Week 22 | Orchestrator complete, dashboards embedded, diagnosis API returns structured results. | Wave 4 | Stage 5 (Monitoring, logging, AI) |
| M5 | Week 24 | Complete UI including AI chat; feature freeze. | Wave 5 | Stage 5 to 6 |
| M6 | Week 26 | Tested against the four proposal scenarios, documented, defense ready. | Hardening | Stage 6 (Testing and defense) |

> **Note on the proposal timeline.** Your proposal assigns the core pipeline to weeks 15 to 18 and monitoring and AI to weeks 19 to 22. Because the observability and AI foundations (O1, O2, A3, A4) have no upstream dependency, this plan starts them in weeks 10 to 14 as prototype validation. This shortens the later stages and creates buffer, while still delivering the same stage outcomes.

---

## 7. Team assignment

### 7.1 Ownership

| Member | Focus | Modules owned | Runs inside | Effort (MVP / full) |
|---|---|---|---|---|
| mem_1 | Core platform and security | C1, C2, C3, C4, C5, C6, D7, F0, F1, F6 | control-api (host and packages C2 to C6, D7), web | 44 / 61 pd |
| mem_2 | Delivery pipeline | D1, D2, D3, D5, D6, D8, F2 | pipeline-worker, cluster-agent, web (F2) | 50 / 64 pd |
| mem_3 | Observability and infrastructure | D4, O1, O2, O3, O4, O5, P1, P2, F3, F4 | telemetry-gateway, platform infrastructure, web (F3, F4), registry and scanner step | 38 / 58 pd |
| mem_4 | Intelligence and realtime | C7, C8, A1, A2, A3, A4, A5, A6, F5 | ai-service, control-api packages (A1, C7, C8), web (F5) | 34 / 51 pd |

**Why this split.** Ownership follows interface boundaries, so each member works mostly inside their own area. Each member also builds the UI pages for their own modules (vertical slices), while mem_1 provides the shell and design system. A module may run inside another member's deployable (for example A1, C7 and C8 run inside control-api); code ownership is by package, enforced with CODEOWNERS, so the host owner is not responsible for it.

### 7.2 Effort balance

**Figure 5. Estimated effort per member (person-days).**

| Member | MVP module work | Cross-cutting work package | MVP + WP | Full scope |
|---|---|---|---|---|
| mem_1 | 44 | 4 (WP-3) | 48 | 65 |
| mem_2 | 50 | 0 | 50 | 64 |
| mem_3 | 38 | 6 (WP-2) | 44 | 64 |
| mem_4 | 34 | 8 (WP-1) | 42 | 59 |

mem_2 carries the heaviest MVP load because the orchestrator and cluster agent are the hardest modules and sit on the critical path. mem_4 and mem_3 take cross-cutting work packages that use their lighter periods:

| Work package | Owner | Estimate | Content |
|---|---|---|---|
| WP-1 Failure Simulation Lab | mem_4 | 8 pd | Ten seeded-bug sample apps, the AI evaluation script and the end-to-end test harness. Supports the proposal's failure simulation and crash recovery tests. |
| WP-2 Security and load tests | mem_3 | 6 pd | Tenant isolation tests (NetworkPolicy, RBAC, label enforcement), image scan report, ingestion and dashboard load measurements. |
| WP-3 Documentation and defense | mem_1 | 4 pd | Coordinates the documentation template, reference list and defense deck; each member writes the chapters for their own modules. |

### 7.3 Interfaces between members

The table lists every place where one member waits for another (derived from the hard dependencies). The contract in the last column must be frozen in Step 0.

| Provider | Owner | Consumer | Owner | Contract |
|---|---|---|---|---|
| C2 Identity | mem_1 | C8 Realtime / notify | mem_4 | `authenticate()` middleware and JWT claims |
| C4 Project service | mem_1 | D1 Orchestrator | mem_2 | ProjectConfig v1 schema and `GET /internal/projects/{id}/config` |
| C5 GitHub adapter | mem_1 | D1 Orchestrator | mem_2 | `repo.push.received` event schema |
| C5 GitHub adapter | mem_1 | D2 Stack detector | mem_2 | `GET /internal/github/repos/{repo}/files` |
| C5 GitHub adapter | mem_1 | D3 Build provider | mem_2 | `POST /internal/github/dispatch` and `workflow.completed` event |
| C6 Secrets | mem_1 | D3 Build provider | mem_2 | `POST /internal/secrets/resolve` for registry credentials |
| C6 Secrets | mem_1 | D4 Registry / scan | mem_3 | Resolve API for registry credentials |
| C6 Secrets | mem_1 | D6 Cluster agent | mem_2 | Resolve API to inject project secrets |
| D7 Release ledger | mem_1 | D8 Health / rollback | mem_2 | `GET /internal/projects/{id}/last-known-good` |
| F0 App shell | mem_1 | F2 Pipelines UI | mem_2 | Shell, generated API client, design system, mock server |
| F0 App shell | mem_1 | F3 Logs UI | mem_3 | Shell, generated API client, design system, mock server |
| F0 App shell | mem_1 | F4 Dashboards UI | mem_3 | Shell, generated API client, design system, mock server |
| F0 App shell | mem_1 | F5 Incidents / AI UI | mem_4 | Shell, generated API client, design system, mock server |
| D4 Registry / scan | mem_3 | D3 Build provider | mem_2 | Image naming scheme and pull credentials |
| O3 Alerting | mem_3 | D8 Health / rollback | mem_2 | `alert.fired` event schema |
| O5 Telemetry query | mem_3 | A2 Context builder | mem_4 | Normalized logs and metrics JSON from the internal query API |
| C8 Realtime / notify | mem_4 | F2 Pipelines UI | mem_2 | SSE stream and event envelope |

### 7.4 Working agreements

- One monorepo with `contracts/`, `apps/`, `platform/` and `test/`. `main` is protected; every change goes through a pull request.
- CODEOWNERS per module package. A pull request that touches a contract file needs approval from the owner of every consumer.
- **Buddy review pairs:** mem_1 with mem_2 (GitHub adapter, build, secrets), mem_3 with mem_4 (telemetry and context builder), mem_2 with mem_3 (cluster agent and infrastructure), mem_1 with mem_4 (auth, realtime, shell). A buddy is also the backup if the owner is unavailable.
- **Stub rule:** never wait for a teammate's module. Build against the frozen contract and a stub, then replace the stub when the real module lands.
- **Definition of done for a module:** acceptance criteria on its card met; unit and contract tests passing in CI; Helm values and health endpoints present; a one-page README with how to run and what it emits; its correlation ID appears in logs.
- **Weekly integration demo:** every week, deploy main to staging and demo the newest end-to-end behaviour. Broken integration is fixed before new features.
- **Scope control:** stretch modules (C7) and non-MVP parts are started only after the milestone for the current wave is met. Scope freeze at week 20.

---

## 8. Production standards and testing

### 8.1 Quality gates

| Area | Standard | Verified by |
|---|---|---|
| Reliability | Transactional outbox and idempotent consumers; rolling update with `maxUnavailable: 0` plus readiness probes (this is what actually delivers zero-downtime updates). | Duplicate-delivery tests; crash recovery scenario. |
| Security | AES-256-GCM secrets, HTTPS everywhere, RBAC check on every route, default-deny NetworkPolicy, non-root restricted pods, dependency and image scanning. | Security audit scenario; Trivy reports; cross-tenant tests. |
| AI safety | Redaction before any LLM call; logs treated as untrusted; JSON schema validation of model output; AI never executes actions. | Redaction suite (50 samples); prompt-injection test cases. |
| Observability | Correlation ID, structured JSON logs, OpenTelemetry traces, `/healthz` and `/readyz` on every service. | Tracing one deployment across all modules. |
| Data | Versioned migrations, schema per module, automated backups with a rehearsed restore. | Restore rehearsal before week 20. |
| Delivery | Helm chart per unit; CI on every pull request (lint, unit, contract tests); automatic deploy of main to staging. | Green pipeline on main. |
| API design | OpenAPI first; versioned `/v1`; consistent error format (problem+json); pagination. | Contract tests in CI. |
| Automation guardrails | Rollback only to known-good; loop breaker; manual override. | D8 unit and scenario tests. |

### 8.2 Mapping the proposal's test scenarios

| Proposal scenario | What we do | Modules | Owner |
|---|---|---|---|
| End-to-end pipeline | Commit to a sample repository, measure time to a running app, repeat 10 times. | C5, D1 to D6 | mem_2 |
| Failure simulation | Deploy the seeded-bug apps and score diagnosis accuracy and explanation quality across LLM backends. | A1 to A5, WP-1 | mem_4 |
| Crash recovery | Force pod crashes and bad images; verify automatic rollback time and that the previous version keeps serving. | D6, D7, D8 | mem_2 |
| Security audit | Verify tenant isolation, secret isolation, RBAC and NetworkPolicy boundaries. | C3, C6, O4, O5, D5, WP-2 | mem_1 and mem_3 |
| Performance and quality | Pipeline latency, dashboard load time, log ingestion speed, accuracy of AI recommendations. | P2, O2, O5, A4 | mem_3 and mem_4 |

---

## 9. Risks and open decisions

### 9.1 Points in the proposal to settle now

- **Who builds the images?** FR2 says the platform builds images; FR3 says GitHub Actions runs CI. Recommendation: keep GitHub Actions as the MVP build provider behind the `BuildProvider` interface (D3) with GHCR as registry; in-cluster builds with Kaniko can follow later.
- **NFR6 (alerts under 2 seconds)** is not realistic with typical Prometheus scrape intervals (15 seconds) plus Alertmanager grouping. Redefine it as processing latency after an alert arrives, or set an end-to-end target of 30 to 60 seconds and measure it.
- **"The AI resolves failures automatically."** In the design the rollback is deterministic (D8) and the AI explains and advises. Update the proposal wording so the defense is consistent with the architecture.
- **Embedded Grafana** needs an authorization proxy and per-project scoping (O4), otherwise one tenant could see another's dashboards.
- **Running users' code in a shared cluster** is a security risk the proposal does not discuss. Use restricted pod security, NetworkPolicies and quotas, and for the demo deploy only trusted repositories.
- **Scope.** Define the MVP as one language stack (Node.js), one cluster, GitHub only.

### 9.2 Risk register

| Risk | Impact | Mitigation | Owner |
|---|---|---|---|
| D1 orchestrator slips (critical path) | High | Skeleton with fake adapters from wave 1; stub-first rule; weekly integration demo. | mem_2 |
| Scope creep across 36 modules | High | MVP cuts and stretch tags on every card; scope freeze at week 20. | All |
| Interface drift between members | High | Contracts repo, contract tests in CI, consumer approval on contract changes. | All |
| Untrusted code in a shared cluster | High | Restricted pod security, default-deny NetworkPolicy, quotas, trusted repositories in demo. | mem_3 |
| Local LLM too slow or inaccurate | Medium | Smaller models, asynchronous diagnosis, cloud fallback, evaluation set to measure progress. | mem_4 |
| Infrastructure limits (memory, CPU) | Medium | Size the one-node K3s early (rough estimate: 8 vCPU and 16 to 32 GB RAM for stack plus a small model; confirm in wave 1); retention limits. | mem_3 |
| GitHub rate limits and webhook loss | Medium | Idempotent handling, polling fallback, back-off. | mem_1 |
| Merge conflicts inside control-api | Medium | Package boundaries, CODEOWNERS, small pull requests. | mem_1 |
| A member becomes unavailable | Medium | Buddy pairs, a README per module, shared demo ownership. | All |

### 9.3 Decisions needed

| Decision | Options | Recommendation | By |
|---|---|---|---|
| Backend language and framework | Node.js (TypeScript), Spring Boot, or a mix | Node.js (TypeScript) for control-api, pipeline-worker, cluster-agent and telemetry-gateway; Python for ai-service | Week 7 |
| GitHub integration style | OAuth app or GitHub App | OAuth app for the MVP | Week 7 |
| MVP stack support | Node.js only, or several runtimes | Node.js only | Week 7 |
| Registry | GHCR or self-hosted Harbor | GHCR | Week 8 |
| Where the cluster runs | University VM, cloud VM, or local machines | Confirm with the supervisor; one-node K3s on a VM | Week 8 |
| Default local model | Llama 3 (8B), Mistral (7B), or a smaller model | Start with Llama 3 8B and verify memory use | Week 12 |

---

## Appendix A: suggested monorepo layout

```text
devops-platform/
├── contracts/
│   ├── openapi/            one file per API (public, internal, telemetry, ai)
│   ├── events/             JSON Schema per event, catalog.md
│   └── project-config/     ProjectConfig and StackProfile schemas
├── apps/
│   ├── web/                F0 to F6
│   ├── control-api/        packages: identity, tenancy, projects, github,
│   │                       secrets, audit, notify, ledger, incidents,
│   │                       alerts-receiver
│   ├── pipeline-worker/    orchestrator, detector, build-provider, renderer
│   ├── cluster-agent/      applier, health-verifier
│   ├── ai-service/         context, prompts, llm-gateway, diagnostics, chat
│   └── telemetry-gateway/  query, dashboards
├── platform/
│   ├── helm/               one chart per unit plus umbrella chart
│   ├── k3s/                bootstrap scripts
│   ├── observability/      rules, Loki, Alloy, Grafana dashboards
│   └── compose/            local stack
├── test/
│   ├── e2e/                end-to-end scenarios
│   ├── failure-lab/        seeded-bug sample apps (WP-1)
│   └── fixtures/           sample repositories for D2
├── docs/                   decisions (ADRs), runbooks, per-module README
├── CODEOWNERS
└── Makefile                make up | test | lint | db-migrate
```
