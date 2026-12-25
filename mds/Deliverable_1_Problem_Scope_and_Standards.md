# Deliverable 1: Identify Problem Scope, Standards, Constraints, Engineering Design & Project Requirements

**Project Title:** AI-Assisted Autonomous DevOps Platform  
**Institution:** Arab Academy for Science, Technology, and Maritime Transport  
**College:** Computing and Information Technology – Smart Village  
**Supervisor:** Dr. Ahmed Abd Elalim  
**Specialization:** Cloud Computing / Software Engineering / DevOps  

**Date:** October 2026

---

## 1. Problem Scope

### 1.1 Problem Statement

Delivering software from a developer's computer to a live, user-accessible application is a long and complex process. Modern development teams typically combine **five to eight separate tools** to build, test, publish, and monitor their software. Each tool has its own interface and setup procedure, and each requires specialized knowledge. This fragmentation:

- Increases **training costs** for new team members.
- **Slows software releases** due to manual handoffs between tools.
- **Excludes beginners, students, and small teams** who lack dedicated DevOps engineers.
- Results in **longer Mean Time to Resolution (MTTR)** when failures occur.

### 1.2 Scope of the Project

This project proposes an **AI-Assisted Autonomous DevOps Platform** — a single web-based application that replaces the traditional fragmented tool chain. The platform operates across four functional layers:

| Layer | Responsibility |
|---|---|
| Interface & Control | User authentication, project management, GitHub integration, real-time notifications |
| Build & Deployment | Automated Docker build, CI/CD pipeline orchestration, Kubernetes deployment |
| Observability | Metrics collection, log aggregation, alerting, dashboards |
| Intelligence | AI-driven log analysis, incident diagnosis, automated rollback, conversational assistant |

**In-scope for the MVP:**
- One language stack (Node.js) and one GitHub-hosted source control.
- Single Kubernetes cluster (K3s) for staging and demo.
- Automated build and deployment triggered by a `git push`.
- Continuous 24/7 health monitoring with auto-rollback.
- AI-powered diagnosis and plain-English explanations of failures.

**Out of scope (Stretch / Future):**
- Multiple language stacks (Spring Boot, Python) beyond Node.js MVP.
- Multi-cloud or multi-cluster support.
- Billing and payment processing.
- Full Arabic/RTL UI support.

### 1.3 Target Audience

| Segment | Specific Need |
|---|---|
| Students & Beginners | Guided, simple deployment without wrestling with YAML files or CLI commands |
| Startups & Small Teams | Automated, low-cost pipeline management without dedicated DevOps staff |
| Freelancers | Rapid, hassle-free project setup and monitoring |

---

## 2. Engineering Design Overview

The platform follows a **modular monolith-first** architecture, broken into **36 modules** across **6 deployable units**, built in **5 dependency-ordered waves**:

| Deployable Unit | Contents | Runtime |
|---|---|---|
| `web` | 7 frontend modules (F0-F6) | React + TypeScript + Nginx |
| `control-api` | Core platform (C2-C8), release ledger (D7), incidents (A1) | Node.js (TypeScript) / Spring Boot |
| `pipeline-worker` | Build & delivery modules (D1-D5) | Same as control-api |
| `cluster-agent` | Kubernetes operator (D6, D8) | TypeScript or Go |
| `ai-service` | Intelligence modules (A2-A6) | Python (FastAPI) |
| `telemetry-gateway` | Observability APIs (O4, O5) | Same as control-api |

### 2.1 Five Core Design Decisions

1. **Modular monolith, not microservices** — Modules sharing a lifecycle share a deployable unit; clean package boundaries allow later extraction.
2. **Events for workflows, REST for queries** — Deployment and rollback run as durable events on NATS JetStream; UI queries use REST.
3. **Deterministic recovery, advisory AI** — Health checks and alert rules (D8) decide rollbacks; the AI only explains and suggests.
4. **Single credential holder** — Only the `cluster-agent` holds Kubernetes credentials, connecting outbound to the message bus.
5. **Contracts before code** — OpenAPI files, event schemas, and database schemas are frozen before development begins, enabling parallel work.

---

## 3. Project Requirements

### 3.1 Functional Requirements (FR)

| ID | Requirement |
|---|---|
| FR1 | The system shall allow users to authenticate securely via GitHub OAuth 2.0 and select repositories for deployment in one click. |
| FR2 | The system shall automatically build Docker container images upon code changes pushed to connected repositories. |
| FR3 | The system shall trigger CI/CD pipelines via GitHub Actions and continuously monitor job execution and completion status. |
| FR4 | The system shall deploy containerized applications into a Kubernetes cluster automatically following successful pipeline builds. |
| FR5 | The system shall scrape application and cluster metrics using Prometheus and aggregate logs centrally using Grafana Loki. |
| FR6 | The system shall render interactive Grafana health dashboards and dispatch real-time alert notifications upon performance threshold breaches. |
| FR7 | The system shall provide an AI assistant that ingests Loki logs and Prometheus metrics to explain errors in natural language, suggest code/configuration fixes, and recommend autoscaling rules. |
| FR8 | The system shall automatically trigger deployment rollback to the previous healthy revision when health checks fail. |

### 3.2 Non-Functional Requirements (NFR)

| ID | Category | Requirement |
|---|---|---|
| NFR1 | Usability | The system shall provide an intuitive web interface enabling application deployment and management without writing manual YAML scripts or Kubernetes manifests. |
| NFR2 | Affordability | The system should leverage open-source core technologies to maintain zero tool subscription costs for students, startups, and small teams. |
| NFR3 | Security & Compliance | The system shall enforce encrypted secrets storage (AES-256), HTTPS transport encryption, Role-Based Access Control (RBAC), and container network isolation. |
| NFR4 | Reliability & Availability | The system shall perform continuous 24/7 health tracking with automated failure detection and zero-downtime crash recovery. |
| NFR5 | Flexibility & Provider Interoperability | The system should support pluggable AI engines, allowing seamless switching between local offline models (Ollama) and cloud LLM APIs. |
| NFR6 | Performance & Response Latency | The system should process telemetry logs and metrics to deliver alert notifications within sub-2-second processing latency after an alert is received. |

---

## 4. Standards to Be Incorporated

| Standard / Protocol | Where Applied |
|---|---|
| **OpenAPI 3.1** | All REST API contracts stored in `contracts/openapi/`; generated clients for web and services |
| **JSON Schema (Draft 07+)** | Event payload schemas in `contracts/events/`; `ProjectConfig` and `StackProfile` validation |
| **OAuth 2.0 Authorization Code Flow** | GitHub user authentication (C2 Identity & Session) |
| **JWT (RS256)** | Platform session tokens; short-lived (15-min) access tokens + httpOnly refresh cookies |
| **AES-256-GCM** | Envelope encryption for all secrets stored in the Secrets Service (C6) |
| **TLS / HTTPS (Let's Encrypt)** | All public endpoints via cert-manager; enforced at the Edge Gateway (C1) |
| **RBAC (Role-Based Access Control)** | Multi-tenant permission model: Owner, Maintainer, Viewer (C3) |
| **Kubernetes NetworkPolicy** | Default-deny isolation between tenant namespaces (D5, D6) |
| **OpenTelemetry** | Distributed tracing with correlation IDs on every request and event |
| **Prometheus / OpenMetrics** | Metrics collection and alerting (O1, O3) |
| **Helm (Chart best practices)** | One Helm chart per deployable unit plus an umbrella chart (P2) |
| **NATS JetStream** | Durable event streaming with transactional outbox and idempotent consumers |

---

## 5. Key Constraints

| Constraint | Description |
|---|---|
| **Team Size** | 4 developers working across 16 weeks per semester (32 weeks total across Project 1 and Project 2) |
| **Technology Stack** | All core technologies must be free and open-source (Kubernetes, Prometheus, Loki, Grafana, NATS, PostgreSQL) |
| **Security First** | Access controls, encrypted secrets, and network protection must be built in from day one |
| **No YAML Exposure** | End users must never need to write Kubernetes manifests or Dockerfiles; platform generates these automatically |
| **Budget** | Zero tool subscription costs; cloud LLM APIs are optional and user-provided |
| **MVP Scope Freeze** | Feature freeze at Project 2 Week 7; final report due Project 2 Week 16; oral defense and submission at Project 2 Week 16 |
| **Single Credential Exposure Point** | Only the `cluster-agent` may hold Kubernetes API credentials |
| **AI Safety** | Secrets and personal data must be redacted before any text reaches a language model; the AI may never execute actions |

---

## 6. Benefits Summary

| Benefit | Description |
|---|---|
| One tool instead of many | A single dashboard replaces five to eight separate tools |
| Faster releases | Setup that previously took hours completes automatically in minutes |
| Lower cost | Estimated 40-60% savings on infrastructure staffing cost |
| Fewer outages and crashes | Platform automatically reverts to the last working version without human intervention |
| Accessible to non-experts | Students and small teams can deploy software without years of specialized training |
| AI-explained problems | The built-in AI explains in plain English what went wrong, why, and how to fix it |

---

*End of Deliverable 1*
