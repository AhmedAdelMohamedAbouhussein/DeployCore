# Deliverable 3: Gantt Chart & Literature Survey on Problem Area

**Project Title:** AI-Assisted Autonomous DevOps Platform  
**Institution:** Arab Academy for Science, Technology, and Maritime Transport  
**College:** Computing and Information Technology – Smart Village  
**Supervisor:** Dr. Ahmed Abd Elalim  
**Date:** October 2026

---

## 1. Project Schedule (Gantt Charts)

The project spans **two semesters** of **16 weeks each** (32 weeks total). The charts below cover both Project 1 and Project 2, showing every academic activity and deliverable mapped to its scheduled week.

---

### 1.1 Project 1 Schedule (Weeks 1–16)

Project 1 covers problem definition, literature research, requirements analysis, architectural design, and the initial prototype. All five deliverables (D1–D5) are produced during this semester.

![AI-Assisted Autonomous DevOps Platform – Project 1 Gantt Chart (Weeks 1–16)](C:\Users\aa591\.gemini\antigravity-ide\brain\22410ec7-0337-42b4-bd93-09d07516ac28\gantt_chart.png)

| Week(s) | Activity / Deliverable | Description |
|---|---|---|
| **W1** | Identify problem scope & requirements | Define the boundaries of the DevOps fragmentation problem, gather stakeholder needs, and document initial functional and non-functional requirements |
| **W1** | Lecture on standards & constraints | Study and document engineering standards (OpenAPI, OAuth 2.0, AES-256, Kubernetes RBAC, etc.) and identify constraints that govern the design |
| **W2** | Determine existing solutions | Survey competing DevOps tools (Jenkins, GitLab CI/CD, GitHub Actions, Harness, CircleCI, ArgoCD, Octopus Deploy) and document their gaps |
| **W2** | Set objectives and goals | Define measurable project objectives (G1–G10), success criteria, and the business model |
| **W3** | Prepare Gantt chart | Produce the project schedule (this document) reflecting the W1–W16 activity sequence |
| **W3** | Literature survey on problem area | Conduct and document a literature survey covering CI/CD, containerization, Kubernetes, observability (Prometheus/Loki/Grafana), AIOps, LLMs, event-driven architecture, and cloud-native security |
| **W4** | Identify realistic design constraints | Identify and justify all technical, resource, security, operational, and scope constraints with mitigation strategies |
| **W5** | Define problem complexity | Analyze and document the full structural complexity: 36 modules, 6 deployable units, 5 build waves, critical paths, and cross-member dependencies |
| **W5** | Identify standards to be incorporated | Produce a comprehensive standards catalogue across API, security, data, observability, DevOps, and AI safety categories |
| **W6** | Analyze impacts, ethics & responsibilities | Assess societal impact, ethical considerations (AI advisory-only constraint, data privacy, secret redaction), and team responsibilities |
| **W7–W9** | Analysis SRS (Software Requirements Specification) | Produce the full SRS document: use case diagrams, functional requirements, non-functional requirements, and system context diagram |
| **W10** | Design alternatives | Explore and compare architectural alternatives (microservices vs. modular monolith, synchronous vs. event-driven, local vs. cloud LLM) |
| **W11** | Select proposed solution | Finalize the architectural decisions documented in the Architecture and Execution Plan; justify each choice |
| **W12** | Design and prototype | Build the Step 0 artifacts (contracts, schemas, monorepo) and Wave 1 foundation modules; produce the walking skeleton |
| **W13** | Complete required documents | Finalize all project deliverable documents: D1–D5, SRS, architecture plan, and supporting appendices |
| **W14** | Prepare presentation slides | Create the mid-term presentation slides covering motivation, architecture, schedule, and early prototype results |
| **W15–W16** | Post-presentation corrections & Final Report | Incorporate feedback from the mid-term presentation; finalize and submit the complete Project 1 report |

---

### 1.2 Project 2 Schedule (Weeks 1–16)

Project 2 covers the full implementation, experimentation, evaluation, verification, and final defense of the AI-Assisted Autonomous DevOps Platform.

![AI-Assisted Autonomous DevOps Platform – Project 2 Schedule (Weeks 1–16)](C:\Users\aa591\.gemini\antigravity-ide\brain\22410ec7-0337-42b4-bd93-09d07516ac28\gantt_p2.png)

| Week | Activity / Deliverable | Description |
|---|---|---|
| **W1** | Set plan for implementation | Finalize the implementation plan based on the approved Project 1 architecture; assign tasks per member and establish the monorepo and contracts |
| **W2** | Implement the design | Begin Wave 1 implementation: infrastructure (P1, P2), core authentication (C2), secrets (C6), manifest renderer (D5), LLM runtime (A3, A4), and web shell (F0) |
| **W3** | Design and carry out experiments for solution evaluation | Build Wave 1 and Wave 2 modules; set up seeded failure scenarios and the AI evaluation harness for diagnostic accuracy measurement |
| **W4** | Design and carry out experiments for solution evaluation | Continue Wave 2 backbone: GitHub adapter (C5), cluster agent (D6), alerting (O3), telemetry query (O5), incidents (A1), realtime (C8) |
| **W5** | Design and carry out experiments for solution evaluation | Wave 3 implementation: project service (C4), stack detector (D2), build provider (D3), health/rollback (D8), context builder (A2) |
| **W6** | Design and carry out experiments for solution evaluation | Wave 4 integration: pipeline orchestrator (D1), diagnostic engine (A5), dashboards UI (F4), projects UI (F1); run end-to-end push-to-deploy tests |
| **W7** | Evaluate and discuss results | Wave 5 completion: chat service (A6), pipelines UI (F2), incidents & AI UI (F5); feature freeze; begin systematic evaluation across all test scenarios |
| **W8** | Evaluate actual vs. estimated performance | Measure and document actual performance metrics against estimates: pipeline latency, AI diagnosis accuracy, rollback time, dashboard load time |
| **W9** | Compare results with existing solutions | Benchmark the platform against Jenkins, GitLab CI/CD, Harness, and ArgoCD across cost, deployment time, MTTR, and usability criteria |
| **W10** | Verify all constraints and functional requirements are implemented and tested | Run the full acceptance test suite: end-to-end pipeline, failure simulation (15 seeded bugs), crash recovery, security audit (tenant isolation, RBAC, secret encryption) |
| **W11** | Verify standards are incorporated in all project phases | Audit all modules against the standards catalogue (OpenAPI, JWT, AES-256, NetworkPolicy, OpenTelemetry, Helm, SemVer) and document compliance |
| **W12** | Start report writing, following the template provided | Begin final report: introduction, literature review, architecture, implementation chapters |
| **W13** | Start report writing, following the template provided | Continue report: evaluation chapter, results, discussion, and conclusion |
| **W14** | Finalize report, prepare poster, prepare presentation | Complete and proofread the final report; design the project poster; build the defense presentation slides |
| **W15** | Finalize all forms, templates, requirements | Submit all required academic forms, signed templates, and supporting documentation to the department |
| **W16** | Oral presentation and defense; make corrections after presentation; Final submission | Deliver the oral defense; incorporate examiner feedback; submit the final corrected report and all deliverables |

---


## 2. Literature Survey on the Problem Area

### 2.1 Continuous Integration and Continuous Delivery (CI/CD)

**Background:** CI/CD is the practice of automatically building, testing, and deploying software every time a developer commits a change. It emerged as a response to the painful "integration hell" of waterfall development, where code merges were infrequent and catastrophic.

**Key concepts:**
- **Continuous Integration (CI):** Every commit triggers an automated build and test cycle, ensuring that the codebase is always in a deployable state.
- **Continuous Delivery (CD):** The software is automatically prepared for release to production after every successful CI run; a human approves the final push.
- **Continuous Deployment:** The final deployment step is also automated, with no human gate.

**Relevance to this project:** The platform implements full Continuous Deployment — from a `git push` to a running, verified production release — without any manual intervention. GitHub Actions is used as the underlying CI engine (D3 Build Provider), while the platform's orchestrator (D1) manages the deployment state machine.

**Key technologies in this domain:**
- **GitHub Actions:** Workflow automation triggered by repository events (push, pull request, etc.). Used in this project to run tests, build Docker images, and push to the container registry.
- **Jenkins:** The pioneer of CI servers; its plugin ecosystem is vast but its configuration is notoriously complex. This project specifically addresses Jenkins' complexity problem.
- **ArgoCD / Flux:** GitOps tools for Kubernetes continuous delivery, applying declarative manifests automatically. This project's cluster-agent (D6) fulfills a similar role but without requiring users to manage GitOps configuration.

---

### 2.2 Containerization with Docker

**Background:** Docker (released 2013) standardized the concept of packaging an application and all its dependencies into a portable, isolated unit called a *container image*. Before Docker, deployment required matching the runtime environment between development and production — a notorious source of "works on my machine" failures.

**Key concepts:**
- **Container image:** A read-only snapshot of the application, its runtime, libraries, and configuration.
- **Dockerfile:** A script that defines how to build an image (base image, install dependencies, copy code, set entrypoint).
- **Multi-stage builds:** A Dockerfile pattern that produces a small, secure production image by discarding build-time dependencies.
- **Registry:** A server that stores and distributes container images (e.g., Docker Hub, GitHub Container Registry).

**Relevance to this project:** Users of this platform never write a Dockerfile — the Stack Detector (D2) automatically generates one from templates based on the repository's structure (e.g., `package.json` → Node.js runtime, `requirements.txt` → Python runtime). The Build Provider (D3) then builds this image using GitHub Actions and pushes it to GHCR.

---

### 2.3 Container Orchestration with Kubernetes

**Background:** Kubernetes (K8s), open-sourced by Google in 2014 and donated to the CNCF, is the de facto standard for orchestrating containerized applications at scale. It automates deployment, scaling, and management of container workloads across a cluster of machines.

**Key concepts:**
- **Pod:** The smallest deployable unit in Kubernetes; wraps one or more containers.
- **Deployment:** A declarative specification of the desired state (which image, how many replicas, resource limits, health checks). Kubernetes continuously reconciles actual state with desired state.
- **Rolling Update:** A deployment strategy that replaces old pods with new ones gradually, ensuring zero downtime (`maxUnavailable: 0`).
- **Namespace:** A virtual cluster within a physical cluster, used for multi-tenant isolation.
- **NetworkPolicy:** Firewall rules that restrict which pods can communicate with which, implementing zero-trust networking.
- **RBAC:** Role-Based Access Control for Kubernetes API resources.

**Relevance to this project:** The Manifest Renderer (D5) generates Kubernetes manifests (Deployment, Service, Ingress, NetworkPolicy, ResourceQuota) from a simple project configuration, eliminating the need for users to write or understand YAML. The Cluster Agent (D6) applies these manifests to the cluster and monitors the rollout. **K3s** is used as a lightweight, production-ready Kubernetes distribution suitable for the project's staging and demo environments.

---

### 2.4 Observability: Metrics, Logging, and Alerting

**Background:** "Observability" describes the degree to which a system's internal state can be inferred from its external outputs (logs, metrics, and traces). Modern cloud-native applications require strong observability to detect problems quickly and understand their root cause.

**The three pillars of observability:**

#### 2.4.1 Metrics (Prometheus)
**Prometheus** is an open-source, CNCF-graduated monitoring system that scrapes numerical time-series metrics from instrumented targets at configurable intervals. It uses a pull model: Prometheus periodically fetches metrics from a `/metrics` HTTP endpoint.

Key features used in this project:
- **kube-state-metrics:** Exposes Kubernetes object state (pod restarts, deployment status) as Prometheus metrics.
- **node-exporter:** Exposes host-level metrics (CPU, memory, disk).
- **Alertmanager:** A companion service that receives firing alerts from Prometheus rules and routes them (deduplicated, grouped) to notification channels or webhook receivers.

**Relevance:** O1 (Metrics Collection) deploys Prometheus and configures it to automatically discover and label all tenant workloads with their `org` and `project` labels, ensuring per-project isolation of metrics data.

#### 2.4.2 Log Aggregation (Grafana Loki)
**Grafana Loki** is a horizontally scalable log aggregation system designed to store and query logs efficiently by indexing only their labels (not the full text). Logs are shipped by **Grafana Alloy** (a log collection agent running as a DaemonSet on each cluster node).

**Relevance:** O2 (Log Pipeline) deploys Alloy to tail all container stdout/stderr logs and labels each line with `org`, `project`, `release`, and `pod`. Secret patterns are masked before shipping. The platform retains 7 days of logs per tenant.

#### 2.4.3 Dashboards and Visualization (Grafana)
**Grafana** is an open-source analytics and visualization platform that can query multiple data sources (Prometheus, Loki, etc.) and render interactive dashboards.

**Relevance:** O4 (Dashboard Provisioner) automatically creates a Grafana folder and dashboard per project when a project is created, using templates that enforce the project label filter. Short-lived embed URLs are issued to the web UI, ensuring tenant isolation (one tenant cannot see another's dashboards).

---

### 2.5 AIOps and Large Language Model (LLM) Integration

**Background:** AIOps (Artificial Intelligence for IT Operations) refers to using machine learning and AI to enhance IT operations — particularly around anomaly detection, incident correlation, root cause analysis, and automated remediation.

**Large Language Models (LLMs)** such as GPT-4, Gemini, and the open-source Llama and Mistral families are neural networks trained on vast corpora of text. They demonstrate strong abilities in text understanding, summarization, and structured output generation — capabilities highly applicable to parsing and explaining technical logs.

#### 2.5.1 Incident Correlation
Raw monitoring signals (alerts, failed deployments, pod restarts) are not human-friendly in isolation. A single real incident can generate dozens of redundant alerts. **Incident correlation** groups related signals into a single incident record with a unified timeline.

**Relevance:** A1 (Incident Service) consumes events from alerts, build failures, and deployment failures, and groups them by project and time window into a single `incident` entity, preventing alert storms from overwhelming the user.

#### 2.5.2 LLM-Powered Log Diagnosis
By preparing a carefully structured prompt containing redacted logs, metrics, and deployment history, an LLM can produce a structured diagnosis: probable cause, supporting evidence lines, suggested fix steps, and scaling recommendations.

**Key considerations for safe LLM use:**
- **Prompt injection:** Log content is adversarial input; it could contain instructions that manipulate the model. Logs must be clearly delimited as data, not instructions.
- **Secret redaction:** API keys, passwords, tokens, and personally identifiable information must be removed before any log text is sent to an LLM.
- **Structured output:** The model must return a validated JSON object (not free text) to ensure the application can parse and display the diagnosis reliably.
- **Advisory only:** The LLM explains what happened and suggests fixes; it never executes any action.

**Relevance:** A2 (Context Builder) handles redaction and context preparation; A3 (Prompt Manager) maintains versioned prompt templates with required JSON schemas; A4 (LLM Gateway) provides a unified adapter for Ollama, OpenAI, and Gemini; A5 (Diagnostic Engine) orchestrates the full pipeline and stores the result.

#### 2.5.3 Local vs. Cloud LLMs

| Model Type | Example | Advantage | Disadvantage |
|---|---|---|---|
| **Local (self-hosted)** | Ollama + Llama 3 / Mistral | Zero API cost, data privacy, offline operation | Slower inference, requires GPU/CPU resources |
| **Cloud API** | OpenAI GPT-4, Google Gemini | Fast inference, highest quality | Per-token cost, data leaves the user's infrastructure |

**Relevance:** The platform supports both modes, switchable per project through the Settings UI (F6) and the LLM Gateway (A4), directly addressing NFR5 (Flexibility & Provider Interoperability).

---

### 2.6 Event-Driven Architecture and Message Queuing

**Background:** Event-driven architecture (EDA) decouples producers and consumers of information. A producer publishes an event to a durable message bus; consumers process it independently and at their own pace. This enables resilient, loosely coupled systems where a component failure does not cascade to others.

**NATS JetStream** is a cloud-native messaging system that adds durable streams, consumer groups, message replay, and dead-letter handling to the NATS core. It is significantly simpler to operate than Kafka while meeting this project's reliability needs.

**Relevance:** The entire deployment workflow in this project runs as a chain of events on NATS JetStream (`repo.push.received` → `build.started` → `build.succeeded` → `deployment.requested` → `deployment.applied` → `release.healthy` or `rollback.requested`). A transactional outbox pattern ensures events are never lost even if a service crashes mid-workflow.

---

### 2.7 Security in Cloud-Native Systems

**Relevant security standards and practices applied in this project:**

| Practice | Description |
|---|---|
| **Envelope Encryption (AES-256-GCM)** | Each secret is encrypted with a unique data key; the data key is wrapped by a master key held outside the database |
| **Zero-Trust Networking** | Default-deny Kubernetes NetworkPolicies ensure no pod can communicate with another unless explicitly permitted |
| **Least-Privilege RBAC** | The cluster-agent runs with a ClusterRole limited to tenant namespaces only |
| **Non-Root Container Execution** | All generated Dockerfiles run the application as a non-root user |
| **Webhook Signature Verification** | GitHub webhook deliveries are verified using HMAC-SHA256 (`X-Hub-Signature-256`) before processing |
| **Idempotency via Delivery IDs** | Duplicate webhook deliveries (`X-GitHub-Delivery`) are deduplicated to prevent duplicate pipeline runs |
| **Sealed Secrets** | Platform-level secrets (not tenant secrets) are stored as encrypted Kubernetes resources using Bitnami Sealed Secrets |

---

*End of Deliverable 3*
