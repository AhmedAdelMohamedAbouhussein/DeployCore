# College of Computing and Information Technology, Smart Village, Cairo, AASTMT
## Academic Year: 2025 – 2026

<br><br><br>

# Arab Academy for Science, Technology, and Maritime Transport
## College of Computing and Information Technology
### Smart Village Campus

<br><br><br>

# AI-Assisted Autonomous DevOps Platform
### Graduation Project Report & Software Requirements Specification (SRS)

<br>

**A Thesis submitted in partial fulfillment of the requirements of B.Sc. in Computer Science / Software Engineering**

<br><br>

### By:
- **Student 1 (mem_1):** Core Platform, Identity, Security & RBAC
- **Student 2 (mem_2):** Delivery Pipeline, Build Orchestration & Workload Deployment
- **Student 3 (mem_3):** Cloud Infrastructure, Telemetry, Metrics & Observability
- **Student 4 (mem_4):** Intelligence Engine, LLM Gateway, Realtime & Chat

<br><br>

### Supervised By:
- **Supervisor:** Dr. Ahmed Abd Elalim

<br><br>

**Date:** November 2026  
**Document Version:** 2.0 (Full CCIT SV Template Edition)

---

## Abstract

Delivering modern software from developer source control to production Kubernetes environments involves orchestrating between five and eight disparate tools. This severe tool fragmentation introduces excessive cognitive burden, escalates infrastructure costs, excludes non-expert developers and resource-constrained startups, and significantly increases Mean Time to Resolution (MTTR) when outages occur. 

This project presents the **AI-Assisted Autonomous DevOps Platform**, an integrated, multi-tenant cloud-native system designed to unify the entire software delivery lifecycle into a single web application. The platform provides one-click repository integration via GitHub OAuth 2.0, autonomous stack detection for Node.js workloads, automatic multi-stage Dockerfile and Kubernetes manifest synthesis without exposing raw YAML, durable event-driven delivery orchestration over NATS JetStream, turnkey observability utilizing Prometheus metrics, Grafana Loki log aggregation, and automated per-project Grafana dashboard provisioning. 

Crucially, the platform establishes an autonomous self-healing closed loop: application health is continuously evaluated post-rollout, and crashing releases are deterministically rolled back to the last known-good revision within 120 seconds, protected by anti-loop circuit breaker guardrails. Operating strictly as an advisory partner, a decoupled diagnostic intelligence service sanitizes telemetry and queries Large Language Models (supporting local offline Ollama instances or cloud APIs) to synthesize structured root-cause analyses, evidence extracts, and remediation fixes in plain English. The complete system is built upon a modular monolith-first architecture comprising 36 modules across 6 deployable units, adhering rigorously to IEEE 12207 lifecycle processes, IEEE 830 requirements specifications, and zero-licensing-cost open-source technologies.

---

## Acknowledgment

We express our deepest gratitude and sincere appreciation to our project supervisor, **Dr. Ahmed Abd Elalim**, for his invaluable guidance, technical insight, constructive critiques, and continuous encouragement throughout the conception, architectural formulation, and requirements analysis of this project.

We also extend our sincere appreciation to the faculty, academic coordinators, and administrative staff at the **College of Computing and Information Technology (CCIT), Smart Village Campus, Arab Academy for Science, Technology, and Maritime Transport (AASTMT)** for providing the academic infrastructure, computing facilities, and rigorous educational foundation that made this endeavor possible.

Finally, we thank our families and peers for their endless patience, moral support, and belief in our abilities throughout this engineering journey.

---

## Table of Contents

- [Abstract](#abstract)
- [Acknowledgment](#acknowledgment)
- [List of Figures](#list-of-figures)
- [List of Tables](#list-of-tables)
- [Abbreviations](#abbreviations)
- [Symbols](#symbols)
- [Chapter 1 - Introduction](#chapter-1---introduction)
  - [1. Motivation](#1-motivation)
  - [2. Problem Statement](#2-problem-statement)
  - [3. Objectives](#3-objectives)
  - [4. Problem Complexity](#4-problem-complexity)
  - [5. Constraints](#5-constraints)
  - [6. Standards](#6-standards)
  - [7. Feasibility Study and Business Model Canvas](#7-feasibility-study-and-business-model-canvas)
  - [8. Thesis Organization](#8-thesis-organization)
- [Chapter 2 - Background](#chapter-2---background)
  - [1. Continuous Integration and Continuous Delivery (CI/CD)](#1-continuous-integration-and-continuous-delivery-cicd)
  - [2. Containerization and Docker Packaging](#2-containerization-and-docker-packaging)
  - [3. Container Orchestration with Kubernetes and K3s](#3-container-orchestration-with-kubernetes-and-k3s)
  - [4. Cloud-Native Observability: Metrics, Logs, and Dashboards](#4-cloud-native-observability-metrics-logs-and-dashboards)
  - [5. Artificial Intelligence for IT Operations (AIOps) and LLMs](#5-artificial-intelligence-for-it-operations-aiops-and-llms)
  - [6. Event-Driven Architecture and Durable Messaging](#6-event-driven-architecture-and-durable-messaging)
  - [7. Cloud-Native Zero-Trust Security and Envelope Encryption](#7-cloud-native-zero-trust-security-and-envelope-encryption)
- [Chapter 3 - Related Work and Similar Systems](#chapter-3---related-work-and-similar-systems)
  - [1. Related Work in Literature](#1-related-work-in-literature)
  - [2. Detailed Survey of Similar Systems](#2-detailed-survey-of-similar-systems)
  - [3. Comparative Gap Analysis and Platform Novelty](#3-comparative-gap-analysis-and-platform-novelty)
- [Chapter 4 - Analysis: Software Requirements Specifications (IEEE Std 830-1998)](#chapter-4---analysis-software-requirements-specifications-ieee-std-830-1998)
  - [I. Introduction](#i-introduction)
  - [II. General Description](#ii-general-description)
  - [III. Functional Requirements](#iii-functional-requirements)
  - [IV. Non-Functional Requirements](#iv-non-functional-requirements)
  - [V. System Architecture (Domain Class Model)](#v-system-architecture-domain-class-model)
  - [VI. System Models](#vi-system-models)
  - [VII. Appendices](#vii-appendices)
    - [Appendix A: Data Dictionary](#appendix-a-data-dictionary)
    - [Appendix B: Use Case Point (UCP) Sizing Analysis](#appendix-b-use-case-point-ucp-sizing-analysis)
    - [Appendix C: UI Navigation Matrix and Screen Flow](#appendix-c-ui-navigation-matrix-and-screen-flow)
    - [Appendix D: Seeded Failure Scenarios and Evaluation Test Bench](#appendix-d-seeded-failure-scenarios-and-evaluation-test-bench)
    - [Appendix E: Requirements Traceability Matrix (RTM)](#appendix-e-requirements-traceability-matrix-rtm)
- [Appendix A - Capstone Project Summary Report (CCIT SV Official Form)](#appendix-a---capstone-project-summary-report-ccit-sv-official-form)

---

## List of Figures

- **Figure 1.1:** Business Model Canvas for the AI-Assisted Autonomous DevOps Platform
- **Figure 2.1:** High-Level Conceptual Layers of the Platform
- **Figure 4.1:** System Context and Boundary Architecture Diagram
- **Figure 4.2:** Complete Domain Class Diagram
- **Figure 4.3:** System Use Case Diagram with Actor Boundaries
- **Figure 4.4:** Autonomous Push-to-Deploy Lifecycle Sequence Diagram
- **Figure 4.5:** Failure Detection, Autonomous Rollback, and AI Diagnosis Sequence Diagram
- **Figure 4.6:** Pipeline and Release Lifecycle State Machine Transition Diagram

---

## List of Tables

- **Table 1.1:** Key Measurable Project Objectives and Success Criteria
- **Table 1.2:** Engineering Design Constraints, Metric Specifications, and Testing Methods
- **Table 1.3:** Standards Compliance Matrix across Document Chapters
- **Table 1.4:** Feasibility Analysis Breakdown (Technical, Economic, Operational, Schedule)
- **Table 3.1:** Architectural Comparison between Existing DevOps Solutions and the Proposed Platform
- **Table 4.1:** User Personas, Characteristics, and Skill Profiles
- **Table 4.2:** Data Dictionary Specification for Platform Relational Entities
- **Table 4.3:** Use Case Point (UCP) Effort and Sizing Calculation
- **Table 4.4:** UI Screen Navigation Matrix
- **Table 4.5:** 15 Seeded Failure Benchmark Scenarios for Self-Healing and AI Evaluation
- **Table 4.6:** Requirements Traceability Matrix (RTM)

---

## Abbreviations

| Abbreviation | Complete Expansion |
|---|---|
| **AASTMT** | Arab Academy for Science, Technology, and Maritime Transport |
| **AES-GCM** | Advanced Encryption Standard – Galois/Counter Mode |
| **AIOps** | Artificial Intelligence for IT Operations |
| **Alloy** | Grafana Alloy Telemetry Collector Agent |
| **API** | Application Programming Interface |
| **CCIT** | College of Computing and Information Technology |
| **CI/CD** | Continuous Integration and Continuous Delivery / Continuous Deployment |
| **CNCF** | Cloud Native Computing Foundation |
| **CPU** | Central Processing Unit |
| **CRD** | Custom Resource Definition |
| **DEK** | Data Encryption Key |
| **DNS** | Domain Name System |
| **EDA** | Event-Driven Architecture |
| **FOSS** | Free and Open-Source Software |
| **GHCR** | GitHub Container Registry |
| **GUI** | Graphical User Interface |
| **HMAC** | Hash-based Message Authentication Code |
| **HTTP / HTTPS** | Hypertext Transfer Protocol / Secure |
| **IEEE** | Institute of Electrical and Electronics Engineers |
| **JSON** | JavaScript Object Notation |
| **JWT** | JSON Web Token (RFC 7519) |
| **K3s** | Lightweight Certified Kubernetes Distribution |
| **KEK** | Key Encryption Key (Master Key) |
| **LLM** | Large Language Model |
| **Loki** | Horizontally Scalable Log Aggregation System |
| **MTTR** | Mean Time to Resolution |
| **NATS** | Cloud-Native High-Performance Message Bus |
| **NFR** | Non-Functional Requirement |
| **OAuth 2.0** | Open Authorization Framework 2.0 |
| **OCI** | Open Container Initiative |
| **OOM** | Out of Memory |
| **RAM** | Random Access Memory |
| **RBAC** | Role-Based Access Control |
| **REST** | Representational State Transfer |
| **RTM** | Requirements Traceability Matrix |
| **RTL** | Right-to-Left (Text Layout) |
| **SHA** | Secure Hash Algorithm |
| **SRS** | Software Requirements Specification |
| **SSE** | Server-Sent Events (W3C Standard) |
| **TLS** | Transport Layer Security |
| **UCP** | Use Case Points |
| **UI / UX** | User Interface / User Experience |
| **URI / URL** | Uniform Resource Identifier / Uniform Resource Locator |
| **UUID** | Universally Unique Identifier |
| **VCS** | Version Control System |
| **YAML** | YAML Ain't Markup Language |

---

## Symbols

| Symbol | Definition | Unit / Context |
|---|---|---|
| $t_{\text{MTTR}}$ | Mean Time to Resolution during deployment failure | Seconds ($s \le 120$) |
| $t_{\text{notif}}$ | Real-time event propagation latency to browser UI | Seconds ($s \le 2.0$) |
| $t_{\text{query}}$ | Telemetry retrieval latency for 500 log lines | Seconds ($s \le 1.5$) |
| $A$ | System Availability Percentage | Percentage ($\% \ge 99.5$) |
| $\text{ERR}_{\text{thresh}}$| Maximum allowable HTTP 5xx error rate post-rollout | Percentage ($\% < 5.0$) |
| $N_{\text{rb\_max}}$ | Maximum allowable automated rollbacks per release | Count ($= 1$) |
| $C_{\text{breaker}}$ | Circuit breaker trip threshold in rolling 30-min window | Count ($= 2\text{ rollbacks}$) |
| $\text{UCP}$ | Total Calculated Use Case Points | Dimensionless metric |
| $\text{Effort}$ | Total engineering workload | Person-Days ($pd$) |

---

# Chapter 1 - Introduction

Deploying cloud-native web applications into production has become one of the most operationally demanding tasks in modern software engineering. While modern container orchestration systems like Kubernetes provide unparalleled horizontal scaling, automated scheduling, and resilience, their operational complexity imposes steep barriers to entry. Development teams are forced to integrate, maintain, and context-switch across five to eight distinct tools to bridge the gap between source code commits and healthy running workloads. This introductory chapter details the technical motivation, formally articulates the problem statement, defines the overarching project objectives, explores problem complexity, defines realistic and measurable constraints, catalogues applicable engineering standards, presents a feasibility study and Business Model Canvas, and outlines the organization of this report.

### 1. Motivation
The contemporary software engineering landscape is characterized by rapid iteration cycles, microservice decompositions, and cloud-native paradigms. However, the operational toolchain required to support Continuous Integration, Continuous Delivery, container packaging, infrastructure orchestration, telemetry collection, and incident response is heavily fragmented. 

A standard delivery pipeline requires engineers to:
1. Write and maintain bespoke CI pipeline definitions (e.g., GitHub Actions YAML).
2. Author and optimize multi-stage Dockerfiles.
3. Formulate intricate Kubernetes manifests spanning Deployments, Services, Ingress routes, NetworkPolicies, and ResourceQuotas.
4. Manually configure Prometheus scrape targets, Alertmanager routing rules, and Loki log shippers.
5. Create and maintain custom Grafana visualization dashboards.
6. Respond to complex alert storms during runtime crashes, manually correlating raw log lines and metrics across disjointed consoles to identify root causes.

This fragmentation disproportionately penalizes undergraduate students, junior software engineers, solo practitioners, and small enterprise development teams who lack dedicated Site Reliability Engineering (SRE) or DevOps personnel. Valuable engineering hours are wasted debugging cryptic YAML syntax errors, misconfigured network routes, or unhandled runtime exceptions. 

Recent advancements in Large Language Models (LLMs) and Artificial Intelligence for IT Operations (AIOps) present a transformative opportunity. By embedding deterministic automation into the execution path (automated stack detection, manifest synthesis, rolling updates, and self-healing rollbacks) and utilizing LLMs strictly in an asynchronous, advisory capacity (root-cause summarization, secret-redacted log explanation, and conversational assistance), the operational complexity of modern cloud deployments can be abstracted away into a single, intuitive "single pane of glass" web platform.

### 2. Problem Statement
Modern software engineering organizations suffer from **DevOps Tool Fragmentation and High MTTR**, which manifests in four concrete operational pathologies:
1. **Tool Sprawl and Cognitive Overhead:** Engineers must master between 5 and 8 disjointed tools with disparate configuration syntaxes, access controls, and user interfaces, introducing friction and slow release cadence.
2. **Steep Barrier to Cloud-Native Adoption:** Deploying to Kubernetes mandates deep familiarity with container internals and complex YAML specifications. Beginners and small teams are effectively excluded from leveraging cloud-native infrastructure.
3. **Prolonged Mean Time to Resolution (MTTR):** When an application crashes in production, identifying the underlying cause requires manually extracting log chunks across distributed nodes, correlating metrics, and deciphering ambiguous stack traces, prolonging service downtime.
4. **Passive Monitoring without Autonomous Healing:** Existing observability solutions (Prometheus, Datadog) notify engineers of anomalies but take no proactive recovery action, leaving crashed workloads offline until human engineers intervene.

### 3. Objectives
The primary objective of this project is to develop and validate the **AI-Assisted Autonomous DevOps Platform**, an open-source, multi-tenant web application that eliminates tool fragmentation, automates Kubernetes delivery without YAML exposure, guarantees autonomous self-healing, and provides AI-driven diagnostic insights.

```mermaid
graph LR
    subgraph Primary_Objectives [Platform Objectives]
        O1[O1: Eliminate Tool Sprawl]
        O2[O2: Zero YAML Exposure]
        O3[O3: Sub-120s Autonomous Rollback]
        O4[O4: AI Root-Cause Diagnostics]
        O5[O5: Zero Tool Licensing Cost]
    end

    O1 --> R1[Unified Web Single Pane of Glass]
    O2 --> R2[Automated Detection & Manifest Synthesis]
    O3 --> R3[Deterministic Closed-Loop Health Verification]
    O4 --> R4[Sanitized LLM Summaries & Conversational Chat]
    O5 --> R5[100% Free & Open-Source Stack: K3s, NATS, Loki]
```

#### Table 1.1: Key Measurable Project Objectives and Success Criteria

| Goal ID | Objective Description | Target Metric & Success Criterion |
|---|---|---|
| **G1** | **One-Click Deployment** | A novice developer connects a GitHub repo and achieves a verified live URL in $<3\text{ minutes}$ without writing Dockerfiles or YAML. |
| **G2** | **Automated Image Build** | Every `git push` to tracked branch triggers an automated container build and publishes to GHCR with 100% build traceability. |
| **G3** | **Kubernetes Delivery** | System deterministically synthesizes and applies Deployments, Services, and NetworkPolicies with zero downtime (`maxUnavailable: 0`). |
| **G4** | **Turnkey Observability** | Automatic per-project Grafana dashboards, Loki log shipping, and Prometheus metrics scraping provisioned within 10 seconds of project creation. |
| **G5** | **Autonomous Rollback** | Crash-looping workloads are automatically detected and reverted to the prior healthy release in $t_{\text{MTTR}} \le 120\text{ seconds}$. |
| **G6** | **AI Diagnostic Accuracy** | The AI Diagnostic Engine achieves $\ge 70\%$ primary root-cause identification accuracy across 15 seeded failure scenarios. |
| **G7** | **Multi-LLM Portability** | Switching between local Ollama (Llama 3/Mistral) and cloud APIs (OpenAI/Gemini) requires only a config update with 0 code changes. |
| **G8** | **Strict Multi-Tenancy** | Automated penetration tests verify 0 cross-tenant data leaks across Kubernetes namespaces, metrics, and logs. |
| **G9** | **Zero Secret Leakage** | 100% of stored secrets use AES-256-GCM envelope encryption; zero plaintext secrets in database dumps or AI prompt payloads. |
| **G10** | **Developer Experience** | The complete local development stack (`make up`) initializes in $<15\text{ minutes}$ on a standard workstation. |

### 4. Problem Complexity
Conforming to CCIT Smart Village engineering criteria, complex engineering problems involve wide-ranging technical challenges, diverse stakeholder needs, multiple sub-disciplines, and absence of off-the-shelf single solutions. This project addresses complex engineering across four compounding dimensions:
1. **Structural Breadth (36 Modules, 6 Deployable Units):** The system integrates core identity, repository management, secrets encryption, CI/CD orchestration, Kubernetes operators, multi-tenant network policy enforcement, log streaming, time-series metrics, LLM prompting, and real-time frontend streaming.
2. **Multi-Disciplinary Synthesis:** Merges principles of Cloud Computing (Kubernetes, Ingress, namespaces), Distributed Systems (NATS JetStream event streaming, Transactional Outbox, idempotent consumers), Information Security (AES-256-GCM envelope encryption, OAuth 2.0, zero-trust network policies), and Artificial Intelligence / NLP (prompt engineering, context compression, secret sanitization, structured output enforcement).
3. **Execution Path Safety (Deterministic Recovery vs. Advisory AI):** AI models suffer from stochastic hallucination and prompt injection vulnerabilities. The architecture strictly decouples the mission-critical healing path (handled deterministically by the D8 Health Verifier) from the advisory intelligence path (handled by A5/A6), preventing uncontrollable autonomous failure modes.
4. **Tight Coordination under Resource Constraints:** Four developers working in parallel across two 16-week semesters must deliver 36 modules. This mandates strict contract-first engineering (OpenAPI 3.1 and JSON Schemas frozen in Step 0) and vertical slice ownership.

### 5. Constraints
In strict accordance with academic guidelines, constraints are defined not as vague risks, but as rigid engineering boundaries with measurable verification methods.

#### Table 1.2: Engineering Design Constraints, Metric Specifications, and Testing Methods

| Constraint Category | Specific Constraint Boundary | Quantitative Target | Verification & Testing Method |
|---|---|---|---|
| **Project Management (Triple Constraint: Time)** | Academic project completion across two 16-week semesters (32 weeks total). | Milestone M0 (Week 9) to M6 (Week 26); feature freeze at P2 Week 7. | Monorepo commit velocity and milestone exit gate reviews. |
| **Project Management (Triple Constraint: Scope)** | MVP limited strictly to Node.js applications and GitHub VCS. | Node.js (npm/yarn) and GitHub Actions exclusively for MVP. | Automated test suite running builds against Node.js Express/NestJS fixture repositories. |
| **Project Management (Triple Constraint: Cost)** | Complete platform must run on zero licensing expenditure. | $0 software subscription costs for all core dependencies. | Bill of materials audit: K3s, NATS, PostgreSQL, Redis, Prometheus, Loki, Grafana, Ollama. |
| **Security & Privacy** | All environment secrets must use authenticated envelope encryption. | AES-256-GCM; zero plaintext in database or logs. | Forensic regex audit of database SQL dumps; tampering with ciphertext must trigger decryption failure. |
| **Security Architecture** | Kubernetes cluster API must never expose public inbound ports. | 0 open inbound ports to K8s API server. | External network port scan (`nmap`); Cluster Agent uses outbound-only NATS connection. |
| **Architectural Separation** | AI models are prohibited from executing mutating cluster commands. | 0 mutating endpoints accessible to `ai-service`. | Architectural review and network policy audit confirming `ai-service` lacks cluster credentials. |
| **Operational Reliability** | Autonomous rollback must be protected by anti-oscillation circuit breakers. | Max 1 rollback/release; breaker trips at 2 rollbacks / 30 mins. | Automated test suite injecting back-to-back crashing releases asserting circuit breaker trip. |
| **System Performance** | Real-time state and alert propagation to the web frontend. | Event latency $t_{\text{notif}} \le 2.0\text{ seconds}$. | Benchmark test measuring timestamp delta between NATS publish and browser SSE receipt. |
| **Usability** | Novice developer deployment without CLI or YAML authoring. | Task completion rate $= 100\%$ across 5 novice users. | Usability observation study with timed user onboarding tasks. |

### 6. Standards
This project is engineered in strict accordance with the software engineering lifecycle standards specified by CCIT Smart Village: **IEEE 12207** (Software Life Cycle Processes), **IEEE 830** (Software Requirements Specifications), and **IEEE 829** (Software Test Documentation).

#### Table 1.3: Standards Compliance Matrix across Document Chapters

| Standard / Protocol | Specification / Reference | Where Applied in System | Document Chapter Reference |
|---|---|---|---|
| **IEEE 12207** | ISO/IEC/IEEE 12207:2017 | Complete software engineering lifecycle processes, wave planning, quality gates. | Complete Report & Appendix A |
| **IEEE 830** | IEEE Std 830-1998 | Formal SRS document structure, "SHALL" functional mandates, non-functional attributes. | Chapter 4 (Analysis SRS) |
| **IEEE 829** | IEEE Std 829-2008 | Software test plans, test cases, seeded failure evaluation benchmarks, RTM. | Chapter 4 (Appendix D & E) |
| **UML 2.5** | ISO/IEC 19505:2012 | Use Case, Class, Sequence, and State Machine diagrams. | Chapter 4 (Sections V & VI) |
| **OAuth 2.0** | IETF RFC 6749 | User authentication via GitHub Authorization Code Grant flow. | Chapter 4 (FR1.1) |
| **JSON Web Token (JWT)** | IETF RFC 7519 | Stateless API authorization using RS256 asymmetric signing. | Chapter 4 (FR1.1) |
| **AES-256-GCM** | NIST SP 800-38D | Envelope encryption of secrets stored in PostgreSQL. | Chapter 4 (FR2.3, NFR3.1) |
| **OpenAPI 3.1** | OpenAPI Initiative | Machine-readable REST API contracts in `contracts/openapi/`. | Chapter 4 (Section I.D) |
| **JSON Schema** | Draft 2020-12 | Asynchronous event payloads and configuration schemas. | Chapter 4 (Section I.D) |
| **Prometheus / OpenMetrics**| CNCF / RFC Specification | Application metrics scraping and alert rule definitions. | Chapter 4 (FR6.1) |
| **W3C Trace Context** | W3C Recommendation | Distributed tracing propagation with correlation IDs. | Chapter 4 (NFR7.1) |

### 7. Feasibility Study and Business Model Canvas

#### 7.1 Feasibility Study
- **Technical Feasibility:** The project combines proven, mature, industry-standard technologies (K3s, Prometheus, Loki, PostgreSQL, NATS JetStream, React, FastAPI). The core technical innovation lies in the architectural composition, deterministic state machine orchestration, and LLM context formatting rather than building unproven infrastructure primitives.
- **Economic Feasibility:** The system leverages Free and Open-Source Software (FOSS) exclusively. Running the entire platform requires only a single virtual machine or developer workstation, incurring $0 software licensing overhead.
- **Operational Feasibility:** The user interface abstracts away all infrastructure complexity. Users need only provide a GitHub repository URL and environment variables, ensuring high adoption feasibility among students and startups.
- **Schedule Feasibility:** The development effort is rigorously calculated via Use Case Points (~208 person-days) and broken into 5 waves with explicit MVP cuts per module, fitting comfortably within the 32-week academic timeline across 4 developers.

#### 7.2 Business Model Canvas

```mermaid
flowchart TD
    subgraph BMC ["Business Model Canvas: AI-Assisted Autonomous DevOps Platform"]
        direction TB
        subgraph TopRow [Value Creation & Delivery]
            KP["Key Partners<br>• CNCF Community<br>• GitHub Education<br>• Open-Source LLM Models<br>• Academic Incubators"]
            KA["Key Activities<br>• Full-stack platform dev<br>• Manifest generation engine<br>• AI prompt engineering<br>• Testing & security audits"]
            VP["Value Propositions<br>• Single Pane of Glass<br>• Zero YAML needed<br>• Autonomous rollback in <120s<br>• Plain-English AI root cause<br>• $0 tool licensing cost"]
            CR["Customer Relationships<br>• Self-service guided UI<br>• In-app conversational AI<br>• Open-source community<br>• Comprehensive docs"]
            CS["Customer Segments<br>• CS/IT Students & Novices<br>• Startups & Small Dev Teams<br>• Freelancers & Agencies<br>• Academic Lab Instructors"]
        end
        subgraph MidRow [Resources & Channels]
            KR["Key Resources<br>• 4-Engineer Team<br>• GitHub & K3s Staging VM<br>• Curated Golden Templates<br>• Seeded Evaluation Datasets"]
            CH["Channels<br>• Web App Dashboard<br>• GitHub Marketplace App<br>• Open-source GitHub Repo<br>• Academic Demos"]
        end
        subgraph BottomRow [Financial Model]
            CStructure["Cost Structure<br>• $0 tool software licenses<br>• Shared VM staging compute ($10-$20/mo)<br>• Optional cloud LLM API tokens<br>• Zero ongoing infrastructure lock-in"]
            RStreams["Revenue Streams (Commercial Roadmap)<br>• Freemium Core (Free for students & FOSS)<br>• Tiered Pro SaaS ($15-$25/seat/month)<br>• On-Premise Enterprise Support & Appliance"]
        end
    end
```

### 8. Thesis Organization
The remainder of this report is organized as follows:
- **Chapter 2 (Background):** Details the foundational concepts of CI/CD, Docker containerization, Kubernetes container orchestration, observability, AIOps, event-driven systems, and zero-trust security.
- **Chapter 3 (Related Work and Similar Systems):** Presents an in-depth competitive survey of existing tools (Jenkins, GitLab CI, GitHub Actions, Harness, ArgoCD, CircleCI, Octopus Deploy), analyzes their architectural limitations, and highlights the unique contributions of this platform.
- **Chapter 4 (Analysis - Software Requirements Specifications IEEE 830):** The definitive, comprehensive requirements specification document, incorporating system context, detailed functional "SHALL" requirements, measurable non-functional requirements, the domain class model, use case models, sequence interactions, and supporting appendices (Data Dictionary, UCP Analysis, Screen Navigation, 15 Seeded Failure Scenarios, and the Requirements Traceability Matrix).
- **Appendix A (Capstone Project Summary Report):** The official CCIT Smart Village summary document outlining local/global impact, multidisciplinary team roles, ethics, professional responsibility, standards, and constraints.

---

# Chapter 2 - Background

This chapter provides the theoretical and engineering foundation for the seven technological domains integrated within the AI-Assisted Autonomous DevOps Platform.

### 1. Continuous Integration and Continuous Delivery (CI/CD)
Continuous Integration (CI) is the software development practice where team members integrate their work frequently into a shared repository branch, with each integration verified by an automated build and test pipeline. Continuous Delivery (CD) extends this practice by ensuring that code changes are automatically packaged, tested, and prepared for release to production environments. Continuous Deployment removes the manual promotion gate, deploying every validated commit directly to live users.

Traditional CI/CD engines (e.g., Jenkins) relied on centralized master-worker topologies executing imperative shell scripts. Modern cloud-native pipelines favor declarative, event-triggered workflows (e.g., GitHub Actions) defined as version-controlled code. Within this project, CI/CD is modeled as a durable, distributed state machine where GitHub Actions acts as the build runner, while the platform's custom orchestrator coordinates progressive delivery, rollouts, and verification.

### 2. Containerization and Docker Packaging
Containerization represents OS-level virtualization enabling applications and their full runtime dependencies (binaries, shared libraries, environment configurations) to be packaged into portable, immutable units known as OCI container images. 

Key container primitives utilized in this platform include:
- **Namespaces & Cgroups:** Linux kernel primitives enforcing process isolation (PID, mount, network) and resource boundaries (CPU and memory limits).
- **Multi-Stage Builds:** Dockerfile optimization pattern where build tools (compilers, package managers) execute in temporary intermediate stages, and only minimal compiled artifacts are copied into a lightweight distroless or Alpine runtime base, significantly reducing attack surface and image size.
- **Rootless Execution:** Enforcing `USER non-root` execution within container runtimes to mitigate container breakout vulnerabilities.

### 3. Container Orchestration with Kubernetes and K3s
While containers package applications, running them reliably across clustered environments requires orchestration. Kubernetes is the CNCF industry standard, providing declarative desired-state reconciliation:
- **Pods & Deployments:** Pods wrap one or more tightly coupled containers sharing network and storage namespaces. Deployments manage declarative updates to Pods via ReplicaSets, executing progressive rolling updates (`maxSurge: 1`, `maxUnavailable: 0`) to maintain continuous availability.
- **Services & Ingress:** Services provide stable internal virtual IP routing and DNS resolution across dynamic Pod IPs. Ingress controllers (such as Traefik) route inbound HTTP traffic based on host headers and path rules, managing TLS certificates.
- **K3s Distribution:** For resource efficiency, this project adopts K3s, a lightweight, certified Kubernetes distribution that strips legacy cloud-provider plugins, uses an in-memory SQLite/etcd datastore, and runs within a single binary with memory footprints under 512 MB, making it ideal for self-hosted staging and educational nodes.

### 4. Cloud-Native Observability: Metrics, Logs, and Dashboards
Observability measures how well a system's internal execution state can be inferred from its external telemetry signals:
- **Metrics (Prometheus):** Time-series numerical data scraped periodically from HTTP endpoints exposing OpenMetrics formats. Prometheus collects counters, gauges, and histograms, evaluating PromQL alert rules to detect anomalies.
- **Logs (Grafana Loki & Alloy):** Log aggregation indexing metadata labels rather than full text. Grafana Alloy runs as an in-cluster DaemonSet, tailing container logs, attaching structured namespace labels, masking secrets, and streaming chunks to Loki.
- **Dashboards (Grafana):** Visual analytics engine that unifies Prometheus metrics and Loki logs into customized dashboards, programmatically provisioned via REST APIs.

### 5. Artificial Intelligence for IT Operations (AIOps) and LLMs
AIOps leverages machine learning to automate IT operational tasks, including alert correlation, anomaly detection, and root-cause analysis. Large Language Models (LLMs) trained on extensive software engineering corpora demonstrate exceptional aptitude in parsing semi-structured text, deciphering stack traces, explaining code regressions, and generating structured JSON outputs.

Integrating LLMs safely into mission-critical infrastructure mandates strict architectural guardrails:
- **Prompt Injection Defense:** External logs must be treated as untrusted data inputs, requiring strict structural delimiters (`<LOG_DATA>...</LOG_DATA>`).
- **Secret Scrubbing:** High-entropy tokens, passwords, and PII must be scrubbed before sending context to model endpoints.
- **Strict Decoupling:** LLMs are advisory; they suggest remediations but never trigger cluster mutations.

### 6. Event-Driven Architecture and Durable Messaging
In distributed cloud applications, long-running workflows (such as building container images or deploying workloads) can take minutes and are susceptible to transient node failures. Event-Driven Architecture (EDA) decouples producers from consumers using a durable message broker:
- **NATS JetStream:** A lightweight, cloud-native messaging system providing durable streams, consumer groups, message deduplication, and at-least-once delivery guarantees.
- **Transactional Outbox Pattern:** Application state changes and outbound event publications are written to the database within a single atomic database transaction. An asynchronous publisher relays uncommitted outbox rows to NATS, guaranteeing zero message loss even if a service crashes mid-operation.

### 7. Cloud-Native Zero-Trust Security and Envelope Encryption
Hosting multi-tenant workloads requires robust security controls:
- **Envelope Encryption (AES-256-GCM):** Each secret is encrypted with a unique Data Encryption Key (DEK). The DEK is encrypted using a Master Key (KEK) stored outside the database. Database theft yields only useless ciphertext.
- **NetworkPolicies:** Kubernetes firewall rules enforcing default-deny ingress and egress policies, ensuring pods in one tenant namespace cannot initiate lateral network connections to other tenants.

---

# Chapter 3 - Related Work and Similar Systems

### 1. Related Work in Literature
The challenges of CI/CD orchestration, automated self-healing, and AIOps have been extensively explored in software engineering literature. 

Research by Humble and Farley (2010) established the foundational principles of the continuous delivery deployment pipeline, emphasizing fast automated feedback loops and versioned configuration. Bass et al. (2015) highlighted that architectural fragmentation across deployment and monitoring tools represents a primary driver of technical debt and deployment downtime. 

In the domain of autonomous self-healing, Leite et al. (2019) conducted a comprehensive survey of DevOps automation, noting that while automated rollback mechanisms exist within specialized GitOps tools, they frequently lack integrated runtime diagnostic feedback, forcing developers into tedious post-mortem investigations. 

Recently, research in AIOps (Dang et al., 2021) and LLM-assisted systems engineering (Ahmed et al., 2023) has demonstrated the efficacy of using transformer models for log summarization and anomaly localization. However, literature consistently warns against unconstrained autonomous AI agents in production environments due to hallucinations, emphasizing the necessity of human-in-the-loop and strictly deterministic execution guardrails—a design principle central to this platform.

### 2. Detailed Survey of Similar Systems
To contextualize the contributions of this platform, seven leading DevOps tools were surveyed across technical specifications, operational workflows, inputs, outputs, and limitations:

#### 1. Jenkins
- **Description:** An open-source Java-based automation server widely considered the pioneer of CI/CD.
- **Main Function:** Orchestrating build, test, and deployment jobs via custom Jenkinsfiles.
- **Input & Output:** Input: Git commits and webhook triggers. Output: Compiled binaries, test reports, and custom deployment executions.
- **Technologies Used:** Java runtime, plugin architecture, master-agent topology.
- **Results & Market Position:** Highly flexible with thousands of community plugins; dominant in legacy enterprise environments.
- **Advantages:** Completely free and open-source; immense plugin ecosystem.
- **Disadvantages:** High administrative overhead; complex setup; no native Kubernetes orchestration; no built-in observability; zero AI capabilities; notoriously fragile plugin dependency chains.

#### 2. GitLab CI/CD
- **Description:** A comprehensive single-application DevOps platform covering the complete software development lifecycle.
- **Main Function:** Running declarative pipelines via `.gitlab-ci.yml` and managing Kubernetes clusters via GitLab Agents.
- **Input & Output:** Input: GitLab repository changes. Output: Build artifacts, deployed environments, and basic telemetry graphs.
- **Technologies Used:** Ruby on Rails, Go runners, PostgreSQL, Vue.js.
- **Results:** Unified single-platform experience for teams fully hosted on GitLab.
- **Advantages:** Excellent end-to-end integration; built-in container registry; comprehensive security scanning.
- **Disadvantages:** Tightly coupled to the GitLab source control ecosystem; teams on GitHub face significant migration friction; advanced features locked behind high-tier enterprise subscriptions ($29–$99/user/month); lacking automated AI-driven root-cause log diagnostics.

#### 3. GitHub Actions
- **Description:** A workflow automation and CI/CD platform deeply integrated directly into GitHub.
- **Main Function:** Executing event-driven matrix builds, tests, and publishing tasks via YAML workflows.
- **Input & Output:** Input: GitHub repository events (`push`, `pull_request`). Output: Build logs, test artifacts, and container images in GHCR.
- **Technologies Used:** Azure virtual machines, TypeScript, Node.js runner daemon.
- **Results:** The de facto standard for building open-source projects hosted on GitHub.
- **Advantages:** Zero setup for GitHub users; generous free compute tier for public repositories; vast marketplace of reusable Actions.
- **Disadvantages:** Provides no built-in Kubernetes workload deployment orchestration; requires writing extensive YAML; no runtime observability; no automated self-healing rollback; no built-in AI log explanation.

#### 4. Harness
- **Description:** A commercial, enterprise-grade continuous delivery and software delivery platform with proprietary AIOps capabilities.
- **Main Function:** Managing complex multi-cloud deployments, automated canary rollouts, and AI-driven deployment verification.
- **Input & Output:** Input: Container images and Git triggers. Output: Multi-cloud deployments, verification scorecards, and automated rollback commands.
- **Technologies Used:** Proprietary machine learning models, Java, Go, React.
- **Results:** Industry benchmark for enterprise CD and change failure rate reduction.
- **Advantages:** Sophisticated verification logic; automated canary rollbacks; robust enterprise governance.
- **Disadvantages:** Extremely expensive ($100–$300+ per user/month), completely inaccessible to students, individual developers, and startups; closed-source proprietary vendor lock-in; requires steep learning curves.

#### 5. ArgoCD
- **Description:** A declarative, GitOps-based continuous delivery controller engineered specifically for Kubernetes.
- **Main Function:** Synchronizing Kubernetes cluster state with declarative manifests stored in Git repositories.
- **Input & Output:** Input: Git repository containing Kubernetes YAML/Helm charts. Output: Reconciled, synchronized live cluster state.
- **Technologies Used:** Go, Kubernetes Custom Resource Definitions (CRDs), Helm, Kustomize.
- **Results:** The premier CNCF GitOps engine for cloud-native infrastructure teams.
- **Advantages:** Excellent visual representation of Kubernetes resource topologies; robust declarative drift detection.
- **Disadvantages:** Narrow focus: does not build or test code; provides no telemetry, log aggregation, or alerting; requires users to manually write and maintain extensive Kubernetes manifests; lacks AI diagnostics.

#### 6. CircleCI
- **Description:** A cloud-based and self-hosted CI/CD automation platform optimized for rapid build and test cycles.
- **Main Function:** Building, testing, and packaging code changes using Docker execution environments.
- **Input & Output:** Input: VCS webhook triggers. Output: Build test results and packaged artifacts.
- **Technologies Used:** Clojure, Go, Python, React.
- **Results:** Renowned for fast build caching and Docker layer optimization.
- **Advantages:** High pipeline parallelism; intuitive user interface; strong caching performance.
- **Disadvantages:** Limited runtime deployment orchestration; no native Kubernetes operator; no built-in telemetry stack; costly for teams exceeding free credit limits.

#### 7. Octopus Deploy
- **Description:** A specialized release management and deployment server designed to manage multi-environment delivery.
- **Main Function:** Deploying pre-built container images and binaries across development, staging, and production environments.
- **Input & Output:** Input: Built application packages. Output: Orchestrated deployments and environment status dashboards.
- **Technologies Used:** C#, .NET runtime, React.
- **Results:** Strong adoption in enterprise Windows and cross-platform release management.
- **Advantages:** Powerful multi-environment configuration management; robust approval gates.
- **Disadvantages:** Requires an external CI server (cannot compile or build containers); no integrated log or metric aggregation; closed-source with commercial licensing.

### 3. Comparative Gap Analysis and Platform Novelty

#### Table 3.1: Architectural Comparison between Existing DevOps Solutions and the Proposed Platform

| Architectural Capability | Jenkins | GitLab CI/CD | GitHub Actions | Harness | ArgoCD | **This Platform** |
|---|---|---|---|---|---|---|
| **Single-Pane-of-Glass Interface** | No | Yes | Partial | Partial | No | **Yes** |
| **Zero YAML / No Manifests Required**| No | No | No | No | No | **Yes** |
| **Automated Stack & Dockerfile Synthesis**| No | Partial | No | No | No | **Yes** |
| **Built-in Kubernetes Rollout & Ingress**| No | Partial | No | Yes | Yes | **Yes** |
| **Turnkey Observability (Prometheus/Loki)**| No | Partial | No | Partial | No | **Yes** |
| **Autonomous Deterministic Rollback** | No | No | No | Partial | Partial | **Yes (<120s)** |
| **AI Root-Cause Log Explanation** | No | No | No | Limited | No | **Yes (Structured JSON)**|
| **Interactive Conversational AI Assistant**| No | No | No | No | No | **Yes (SSE Chat)** |
| **100% Free & Open-Source Stack** | Yes | Partial | Partial | No | Yes | **Yes ($0 Cost)** |
| **Pluggable Local / Cloud LLM Engine**| No | No | No | No | No | **Yes (Ollama/OpenAI)** |

---

# Chapter 4 - Analysis: Software Requirements Specifications (IEEE Std 830-1998)

This chapter provides the formal Software Requirements Specification (SRS) for the AI-Assisted Autonomous DevOps Platform, strictly adhering to IEEE Std 830-1998 guidelines and the CCIT Smart Village engineering requirements.

---

### I. Introduction

#### A. Purpose
The purpose of this Software Requirements Specification is to establish the formal, verified requirements for the AI-Assisted Autonomous DevOps Platform. It serves as the definitive engineering contract governing development across all five implementation waves and provides the baseline for verification and validation under IEEE Std 829-2008.

#### B. Scope of the System
The platform provides a unified web application that automates the deployment, orchestration, monitoring, self-healing, and diagnostic analysis of containerized applications on Kubernetes. 

- **In-Scope (MVP):**
  - Node.js (npm / yarn) application ecosystem.
  - GitHub integration (OAuth 2.0, Webhooks, Actions, GHCR).
  - Single-cluster Kubernetes hosting (K3s distribution).
  - Zero-YAML manifest and Dockerfile synthesis.
  - Automated Prometheus metrics, Loki logs, and Grafana dashboard provisioning.
  - Deterministic self-healing rollback within 120 seconds.
  - Decoupled, secret-redacted LLM diagnostic reporting (Ollama / OpenAI / Gemini).
- **Out-of-Scope (Future Iterations):**
  - Non-GitHub VCS providers (GitLab, Bitbucket).
  - Multi-cluster, multi-cloud federation.
  - Commercial billing gateways.
  - Arabic (RTL) layout localization.
  - Autonomous write-back code commits without human approval.

#### C. Definitions, Acronyms, and Abbreviations
*(Refer to the Abbreviations table in the preliminary matter of this document).*

#### D. References to Supporting Documents
- IEEE Std 830-1998: *IEEE Recommended Practice for Software Requirements Specifications*.
- IEEE Std 12207-2008: *Systems and Software Engineering — Software Life Cycle Processes*.
- IEEE Std 829-2008: *IEEE Standard for Software and System Test Documentation*.
- AASTMT CCIT Smart Village Graduation Project Guidelines 2025–2026.
- Approved Project Deliverables D1 through D6 and the Architecture and Execution Plan.

#### E. Overview of Document
Section II presents the general product perspective, user personas, operational constraints, and assumptions. Section III details the functional "SHALL" requirements across all ten subsystems. Section IV outlines measurable non-functional requirements. Section V presents the structural Domain Class Model. Section VI provides use case and dynamic behavioral models. Section VII contains supporting appendices.

---

### II. General Description

#### A. Product Perspective
The platform functions as a centralized, self-hosted control plane operating alongside external source code management systems, container registries, artificial intelligence inference engines, and Kubernetes compute clusters.

```mermaid
graph TB
    subgraph External_Ecosystem [External Ecosystem]
        GH[GitHub Repositories & Actions]
        REG[Container Registry GHCR]
        LLM[LLM Engines: Ollama / OpenAI / Gemini]
    end

    subgraph Platform_Boundary [AI-Assisted Autonomous DevOps Platform]
        GW[Edge Gateway Traefik / Nginx]
        UI[Web Frontend React/TS SPA]
        API[Control API Modular Monolith]
        WORKER[Pipeline Worker Delivery Orchestrator]
        AGENT[Cluster Agent In-Cluster Daemon]
        AI[AI Service FastAPI / Python]
        TG[Telemetry Gateway Proxy]
        
        NATS[(NATS JetStream Event Bus)]
        DB[(PostgreSQL 16 Multi-Schema DB)]
        REDIS[(Redis Cache & Fanout)]
    end

    subgraph Managed_Infrastructure [Target Kubernetes Cluster K3s]
        OBS[Prometheus & Loki Stacks]
        NS1[Tenant Namespace: proj-alpha]
        NS2[Tenant Namespace: proj-beta]
    end

    Dev([Software Developer / User]) -->|HTTPS / OAuth2| GW
    GW --> UI
    GW --> API
    API --> DB
    API --> REDIS
    API --> NATS
    WORKER --> NATS
    AGENT --> NATS
    AI --> NATS
    TG --> OBS
    
    API <-->|REST Webhooks| GH
    WORKER -->|Workflow Dispatch| GH
    WORKER -->|Build & Push| REG
    AGENT -->|Apply Manifests & Monitor| NS1
    AGENT -->|Apply Manifests & Monitor| NS2
    AI <-->|Inference API| LLM
```

#### B. Product Functions
1. **GitHub Onboarding & Multi-Tenant Isolation:** Single-click OAuth 2.0 authorization, automatic organization creation, and project boundary provisioning.
2. **Deterministic Manifest & Container Synthesis:** Automatic codebase analysis detecting Node.js runtimes and generating hardened multi-stage Dockerfiles and complete Kubernetes manifests without exposing YAML.
3. **Event-Driven Delivery Orchestration:** Resilient state machine managing the transition of code commits through builds, container pushes, and progressive rolling updates.
4. **Turnkey Observability:** Automated provisioning of Prometheus scrapers, Loki log shipping, and tenant-isolated Grafana dashboards.
5. **Deterministic Autonomous Self-Healing:** Closed-loop monitoring reverting failing or crash-looping workloads to the prior healthy release within 120 seconds.
6. **Advisory AI Root-Cause Diagnostics:** Sanitized log analysis and structured LLM diagnostic synthesis with plain-English summaries, evidence logs, and suggested fixes.
7. **Conversational DevOps Assistant:** Context-aware interactive chat drawer enabling engineers to troubleshoot deployments via natural language.

#### C. User Characteristics

#### Table 4.1: User Personas, Characteristics, and Skill Profiles

| Persona Category | Education & Technical Background | System Role & Responsibilities | Required Training |
|---|---|---|---|
| **Novice Developer / Student** | Basic understanding of Git; no familiarity with Docker, Helm, or Kubernetes manifests. | Connect personal repositories, monitor deployment logs, read AI explanations, push code. | Zero formal training; guided UI with 0 YAML exposure. |
| **Startup Full-Stack Engineer** | Proficient in web development; understands environment variables; lacks dedicated SRE staff. | Configure project environment variables, manage branches, review AI suggestions, monitor metrics. | $<15\text{ minutes}$ self-guided onboarding. |
| **Platform Administrator / DevOps Lead** | Advanced knowledge of Kubernetes administration, RBAC, network security, and infrastructure. | Manage cluster resources, configure global platform secrets, adjust LLM provider endpoints, audit security logs. | 30 minutes reading the architecture manual. |

#### D. General Constraints
The system is governed by strict, measurable constraints:
- **CON-1 (Team Size):** Exactly 4 developers across 32 weeks (~184 person-days for MVP).
- **CON-2 (Budget):** $0 tool licensing expenditure; 100% open-source core stack.
- **CON-3 (Security):** All secrets stored with AES-256-GCM envelope encryption; zero plaintext in database dumps or logs.
- **CON-4 (Cluster Access):** Kubernetes API server must never expose inbound public ports; cluster agent uses outbound NATS connection only.
- **CON-5 (AI Safety):** AI models are strictly advisory; prohibited from invoking cluster mutations or triggering rollbacks.
- **CON-6 (Rollback Guardrails):** Max 1 automated rollback per release; circuit breaker trips at 2 rollbacks in 30 minutes.
- **CON-7 (Dev Environment):** Full local development stack (`make up`) initializes in $<15\text{ minutes}$.
- **CON-8 (Supported Stack):** MVP limited strictly to Node.js (npm / yarn) applications.

#### E. Assumptions and Dependencies
1. GitHub cloud services and webhook dispatch mechanisms remain operational.
2. The host hardware provides at least 4 CPU cores, 16 GB RAM, and 50 GB SSD storage.
3. CNCF upstream APIs (Prometheus, Loki, K3s, NATS) maintain backward compatibility.

---

### III. Functional Requirements

#### Section 1: User Identity, Authentication, and RBAC (FR1)
- **FR1.1: GitHub OAuth 2.0 Authentication**  
  *The system SHALL permit users to authenticate securely using their GitHub accounts via OAuth 2.0 Authorization Code Grant flow.*  
  - *Inputs:* Authorization code and state parameter from GitHub OAuth callback.
  - *Processing:* Exchange code for access token; retrieve user profile (`id`, `login`, `avatar_url`, `email`); upsert `identity.users` record; establish cryptographic session.
  - *Outputs:* HTTP 302 redirect with `httpOnly`, `SameSite=Lax` refresh cookie and RS256 JWT access token (15-min expiry).
- **FR1.2: Multi-Tenant Role-Based Access Control (RBAC)**  
  *The system SHALL enforce hierarchical RBAC per organization (`Owner`, `Maintainer`, `Viewer`).*  
  - *Inputs:* Authenticated user JWT, target resource ID, and requested HTTP method.
  - *Processing:* Assert user membership in target organization; evaluate role permissions matrix; deny unauthorized mutations.
  - *Outputs:* Permitted execution or HTTP 403 Forbidden with RFC 7807 Problem Details.
- **FR1.3: Immutable Audit Logging**  
  *The system SHALL record an immutable audit log entry for every state-altering administrative action.*  
  - *Inputs:* Administrative events (login, secret creation, rollback, deletion).
  - *Processing:* Insert record into `audit.entries` with actor ID, organization ID, action, resource, timestamp, and correlation ID. Role enforces `INSERT` and `SELECT` only.
  - *Outputs:* Queryable audit stream accessible strictly to organization `Owner`s.

#### Section 2: Repository Integration and Project Provisioning (FR2)
- **FR2.1: GitHub Repository Discovery & Webhook Installation**  
  *The system SHALL list repositories accessible to the user and register a project webhook upon repository selection.*  
  - *Inputs:* Selected repository name and deployment branch (`main`).
  - *Processing:* Call GitHub API to register webhook at `/webhooks/github` with secret and events (`push`, `workflow_run`); initialize project record.
  - *Outputs:* Webhook registered in GitHub; `Project` record provisioned in database.
- **FR2.2: Webhook Verification and Deduplication**  
  *The system SHALL verify HMAC-SHA256 signatures and deduplicate redelivered webhook events.*  
  - *Inputs:* Inbound POST request with payload, `X-Hub-Signature-256`, and `X-GitHub-Delivery`.
  - *Processing:* Compute HMAC-SHA256 using stored secret; compare constant-time; verify delivery ID against `github.delivery_log`; publish `repo.push.received` to NATS.
  - *Outputs:* HTTP 200 OK to GitHub; event on message bus.
- **FR2.3: Project Environment Secrets Management**  
  *The system SHALL securely store environment variables using AES-256-GCM envelope encryption.*  
  - *Inputs:* Secret key-value pairs submitted via Web UI.
  - *Processing:* Generate 256-bit DEK per secret; encrypt value using AES-256-GCM with random 96-bit IV; wrap DEK using platform KEK; store ciphertext and wrapped key.
  - *Outputs:* Confirmation of secret creation; plaintext masked in all subsequent UI displays.

#### Section 3: Stack Detection and Manifest Synthesis (FR3)
- **FR3.1: Automated Application Stack Detection**  
  *The system SHALL automatically analyze repository manifest files to infer the Node.js runtime environment.*  
  - *Inputs:* Target commit file tree.
  - *Processing:* Inspect `package.json`, check `engines.node`, detect package manager (`yarn.lock` vs `package-lock.json`), and extract start script.
  - *Outputs:* Validated `StackProfile` JSON object.
- **FR3.2: Automated Multi-Stage Dockerfile Synthesis**  
  *The system SHALL generate a hardened multi-stage Dockerfile if none exists in the repository.*  
  - *Inputs:* Detected `StackProfile`.
  - *Processing:* Render Dockerfile template enforcing intermediate build stages, `USER node` non-root execution, and proper init signal handling.
  - *Outputs:* Synthesized Dockerfile passed to build runner.
- **FR3.3: Production Kubernetes Manifest Synthesis**  
  *The system SHALL deterministically synthesize complete Kubernetes manifests without user YAML intervention.*  
  - *Inputs:* `ProjectConfig`, `StackProfile`, image URI.
  - *Processing:* Render immutable YAML bundle: tenant `Namespace`, `Deployment` (2 replicas, `maxUnavailable: 0`, readiness probes), `Service`, `Ingress`, `NetworkPolicy` (default-deny), and `ResourceQuota`.
  - *Outputs:* Validated Kubernetes YAML bundle; verified by golden file snapshot tests.

#### Section 4: Continuous Delivery Pipeline Orchestration (FR4)
- **FR4.1: Durable State Machine Pipeline Execution**  
  *The system SHALL execute continuous delivery pipelines via a durable, crash-resilient state machine.*  
  - *Inputs:* Event `repo.push.received` from NATS JetStream.
  - *Processing:* Advance pipeline: `QUEUED` $\to$ `DETECTING` $\to$ `BUILDING` $\to$ `RENDERING` $\to$ `DEPLOYING` $\to$ `VERIFYING` $\to$ `SUCCEEDED` (or `FAILED`/`ROLLED_BACK`). Persist transitions via Transactional Outbox.
  - *Outputs:* Real-time state transition events published to NATS.
- **FR4.2: CI Build Triggering and Container Publishing**  
  *The system SHALL trigger container image builds via GitHub Actions and monitor job completion.*  
  - *Inputs:* Pipeline transition to `BUILDING`.
  - *Processing:* Dispatch standardized GitHub Actions workflow; monitor completion; verify image published to GHCR tagged with commit SHA.
  - *Outputs:* Published container image URI.
- **FR4.3: Concurrency Control and Pipeline Superseding**  
  *The system SHALL guarantee only one deployment pipeline actively mutates a project's live environment.*  
  - *Inputs:* Arrival of new `repo.push.received` during active run.
  - *Processing:* If active run is `QUEUED` or `BUILDING`, mark as `SUPERSEDED` and start new commit. If `DEPLOYING` or `VERIFYING`, queue the new commit.
  - *Outputs:* Elimination of deployment race conditions.

#### Section 5: Kubernetes Workload Deployment and Cluster Agent (FR5)
- **FR5.1: In-Cluster Agent Manifest Application**  
  *The system SHALL apply manifests to the Kubernetes cluster using an in-cluster agent communicating via outbound message streaming.*  
  - *Inputs:* `deployment.requested` event containing manifest bundle.
  - *Processing:* Cluster agent receives event over outbound NATS connection, resolves encrypted secrets into in-memory Kubernetes `Secret`s, and applies manifests via Kubernetes API.
  - *Outputs:* Manifests applied; `deployment.applied` event published.
- **FR5.2: Progressive Rolling Update Supervision**  
  *The system SHALL supervise Kubernetes rolling updates to ensure zero downtime.*  
  - *Inputs:* Rollout status from Kubernetes watch API.
  - *Processing:* Track Pod readiness conditions (`ContainersReady == True`). Old pods terminated only after new pods pass probes.
  - *Outputs:* Rollout completion signal or timeout breach after 300 seconds.

#### Section 6: Full-Stack Observability and Telemetry Collection (FR6)
- **FR6.1: Automated Prometheus Metrics Scraping**  
  *The system SHALL scrape metrics from all tenant applications and cluster nodes without manual instrumentation.*  
  - *Inputs:* HTTP GET requests to target workloads and ingress controllers.
  - *Processing:* Prometheus scrapes ingress metrics and `kube-state-metrics` every 15 seconds; auto-labels series with `org` and `project`.
  - *Outputs:* Centralized time-series database queryable via Prometheus API.
- **FR6.2: Centralized Container Log Streaming with Grafana Loki**  
  *The system SHALL aggregate stdout/stderr container logs from all deployed workloads in real time.*  
  - *Inputs:* Container log streams on cluster nodes.
  - *Processing:* Grafana Alloy tails logs, attaches metadata labels, masks secret patterns via regex, and streams to Loki.
  - *Outputs:* Searchable log streams indexed by `{project="proj-id"}`.
- **FR6.3: Automated Per-Project Grafana Dashboard Provisioning**  
  *The system SHALL automatically provision an isolated Grafana dashboard upon project creation.*  
  - *Inputs:* `project.created` domain event.
  - *Processing:* Dashboard Provisioner calls Grafana API; creates dashboard with CPU, RAM, Network, Throughput, 5xx Rate, and Latency panels locked to `project_id`.
  - *Outputs:* Interactive dashboard rendered in UI via signed embed URLs.

#### Section 7: Autonomous Health Verification and Self-Healing Rollback (FR7)
- **FR7.1: Continuous Post-Deployment Health Verification**  
  *The system SHALL actively verify the operational stability of a newly deployed revision for 120 seconds.*  
  - *Inputs:* Pod lifecycle events, restart counts, HTTP checks, and metrics.
  - *Processing:* Evaluate: 1) Pod phase remains `Running`; 2) Restart count equals 0; 3) HTTP health check returns 2xx in $<2000\text{ ms}$; 4) HTTP 5xx rate $< 5\%$.
  - *Outputs:* `release.healthy` or `release.unhealthy` event.
- **FR7.2: Autonomous Deterministic Rollback Execution**  
  *The system SHALL automatically revert the application to the last known-healthy revision upon failure detection.*  
  - *Inputs:* `release.unhealthy` or critical `alert.fired` event during verification.
  - *Processing:* Query Release Ledger for prior healthy revision; verify target is verified healthy; apply prior manifests; mark failed release `ROLLED_BACK`.
  - *Outputs:* Workload restored to working state in $<120\text{ seconds}$; `rollback.completed` event.
- **FR7.3: Anti-Loop Rollback Guardrails (Circuit Breaker)**  
  *The system SHALL enforce safety limits to prevent endless rollback cycles.*  
  - *Inputs:* Rollback history from `health.verification_runs`.
  - *Processing:* Enforce max 1 auto-rollback per release; trip circuit breaker after 2 rollbacks in 30 minutes; refuse rollback onto unhealthy release.
  - *Outputs:* Rollback permitted or circuit breaker tripped with alert.

#### Section 8: Incident Correlation and AI-Powered Diagnostics (FR8)
- **FR8.1: Telemetry Data Scrubbing and Secret Redaction**  
  *The system SHALL sanitize all log snippets and error descriptions before submitting to an LLM.*  
  - *Inputs:* Raw error logs from Loki.
  - *Processing:* Replace JWTs, private keys, API tokens, IPs, and emails with `[REDACTED]`; wrap in `<LOG_DATA>` delimiters; compress to 3,000 token budget.
  - *Outputs:* Sanitized, injection-safe diagnostic context.
- **FR8.2: Structured LLM Diagnostic Root-Cause Synthesis**  
  *The system SHALL query an LLM engine to synthesize a structured root-cause diagnostic explanation.*  
  - *Inputs:* Sanitized diagnostic context, deployment diff, and versioned prompt template.
  - *Processing:* Dispatch prompt to active provider (Ollama / OpenAI / Gemini); validate output against Pydantic schema (`summary`, `root_cause`, `evidence_lines`, `suggested_fix`, `confidence_score`); execute one repair prompt if unparseable.
  - *Outputs:* Validated `DiagnosticReport` JSON saved and rendered in UI.

#### Section 9: Interactive Conversational Troubleshooting Assistant (FR9)
- **FR9.1: Context-Aware DevOps Chat Drawer**  
  *The system SHALL provide an interactive chat drawer allowing developers to ask natural-language questions about their deployments.*  
  - *Inputs:* User natural-language queries.
  - *Processing:* Retrieve recent incident logs, deployment metadata, and prior diagnosis; build prompt enforcing expert DevOps system instructions; stream response via SSE.
  - *Outputs:* Streaming conversational response in UI.
- **FR9.2: Strict Non-Mutating Chat Guardrail**  
  *The conversational assistant SHALL be strictly read-only and advisory.*  
  - *Inputs:* User prompts requesting cluster mutations.
  - *Processing:* Evaluate intent; if mutation detected, refuse and instruct user to use dedicated UI buttons.
  - *Outputs:* Advisory refusal message; 0 mutations triggered.

#### Section 10: Real-Time Notification and UI Dashboards (FR10)
- **FR10.1: Server-Sent Events (SSE) Real-Time Stream**  
  *The system SHALL push live pipeline state changes, rollout progress, and alerts to web clients in real time.*  
  - *Inputs:* Events published to NATS JetStream.
  - *Processing:* Realtime Service maps events to Redis tenant channels; pushes JSON across persistent HTTP SSE connections.
  - *Outputs:* Sub-2-second UI updates without browser polling.
- **FR10.2: Unified Single-Pane Web Dashboard**  
  *The system SHALL present a responsive React web interface unifying repositories, live pipelines, logs, embedded Grafana metrics, and AI incident drawers.*  
  - *Inputs:* Authenticated user web interactions.
  - *Outputs:* Complete web dashboard requiring zero terminal commands or YAML authoring.

---

### IV. Non-Functional Requirements

- **NFR1.1 (Zero YAML Usability):** 100% of tested novice developers must achieve a successful deployment without authoring Dockerfiles or Kubernetes manifests.
- **NFR1.2 (Onboarding Speed):** Total time from login to initial pipeline trigger SHALL not exceed 3 minutes.
- **NFR2.1 (Zero Licensing Cost):** Core platform SHALL operate with $0 ongoing software subscription costs using FOSS components.
- **NFR2.2 (Pluggable Free AI):** Platform SHALL support 100% offline local AI execution via Ollama.
- **NFR3.1 (Authenticated Secrets Encryption):** 100% of secrets encrypted with AES-256-GCM; 0 plaintext in database dumps.
- **NFR3.2 (Tenant Isolation):** Cross-tenant API or resource access attempts must yield HTTP 403/404 in 100% of security penetration tests.
- **NFR3.3 (Non-Root Hardening):** 100% of tenant workloads and worker pods must run with `runAsNonRoot: true`.
- **NFR4.1 (Rollback MTTR):** Autonomous rollback of unhealthy releases SHALL complete in $t_{\text{MTTR}} \le 120\text{ seconds}$.
- **NFR4.2 (Zero-Downtime Rollouts):** Rolling updates of healthy releases SHALL maintain 100% HTTP availability with 0 dropped requests.
- **NFR4.3 (Message Bus Durability):** Critical orchestration workflows must survive service restarts without state loss via NATS JetStream.
- **NFR5.1 (Pluggable LLMs):** Switching between Ollama, OpenAI, and Gemini SHALL require only a configuration change with 0 code modifications.
- **NFR6.1 (Real-Time Notification Latency):** Pipeline state changes must reach browser clients via SSE in $t_{\text{notif}} \le 2.0\text{ seconds}$.
- **NFR6.2 (Telemetry Query Response):** Retrieval of 500 log lines from Loki must return in $t_{\text{query}} \le 1.5\text{ seconds}$.
- **NFR7.1 (Distributed Tracing):** 100% of API calls, jobs, and events must propagate W3C `correlation_id` across all 6 deployable units.
- **NFR7.2 (Self-Monitoring):** Every deployable unit must expose `/healthz` and `/readyz` probes returning HTTP 200 OK.

---

### V. System Architecture (Domain Class Model)

```mermaid
classDiagram
    direction TB

    class Organization {
        +UUID id
        +String name
        +String slug
        +DateTime createdAt
        +createProject(name) Project
        +addMember(user, role)
    }

    class User {
        +UUID id
        +String githubId
        +String username
        +String email
        +String avatarUrl
        +DateTime lastLogin
    }

    class Project {
        +UUID id
        +UUID orgId
        +String name
        +String repoUrl
        +String defaultBranch
        +String namespace
        +Boolean autoHealEnabled
        +triggerPipeline(commitSha) PipelineRun
        +setSecret(key, value)
    }

    class Secret {
        +UUID id
        +UUID projectId
        +String key
        +Byte[] encryptedValue
        +Byte[] wrappedKey
        +Int keyVersion
        +resolve() String
    }

    class PipelineRun {
        +UUID id
        +UUID projectId
        +String commitSha
        +String branch
        +PipelineStatus status
        +DateTime startedAt
        +DateTime completedAt
        +advanceState(nextState)
        +cancel()
    }

    class Release {
        +UUID id
        +UUID projectId
        +Int revisionNumber
        +String imageUri
        +String manifestYaml
        +HealthStatus healthStatus
        +DateTime deployedAt
        +markHealthy()
        +markUnhealthy()
    }

    class Incident {
        +UUID id
        +UUID projectId
        +UUID releaseId
        +IncidentSeverity severity
        +String triggerSource
        +DateTime detectedAt
        +DateTime resolvedAt
        +attachDiagnosis(report)
    }

    class DiagnosticReport {
        +UUID id
        +UUID incidentId
        +String summary
        +String rootCause
        +List~String~ evidenceLines
        +String suggestedFix
        +Float confidenceScore
        +String llmModelUsed
    }

    Organization "1" -- "many" User : contains
    Organization "1" -- "many" Project : owns
    Project "1" -- "many" Secret : contains
    Project "1" -- "many" PipelineRun : triggers
    Project "1" -- "many" Release : deploys
    Release "1" -- "many" Incident : generates
    Incident "1" -- "1" DiagnosticReport : explained_by
```

---

### VI. System Models

#### A. Use Case Modeling

```mermaid
flowchart LR
    subgraph Actors
        Dev["Software Developer"]
        Admin["DevOps / Org Admin"]
        GH["GitHub System"]
        Agent["Cluster Agent"]
        LLM["AI Engine Ollama/OpenAI"]
    end

    subgraph System_Use_Cases ["AI-Assisted Autonomous DevOps Platform"]
        UC1(["UC-1: Authenticate via GitHub"])
        UC2(["UC-2: Connect Repository & Branch"])
        UC3(["UC-3: Manage Project Secrets"])
        UC4(["UC-4: Trigger Push-to-Deploy Pipeline"])
        UC5(["UC-5: Monitor Live Telemetry & Dashboards"])
        UC6(["UC-6: Execute Autonomous Self-Healing Rollback"])
        UC7(["UC-7: Generate AI Root-Cause Diagnosis"])
        UC8(["UC-8: Troubleshoot via DevOps AI Chat"])
        UC9(["UC-9: Configure Platform & LLM Providers"])
    end

    Dev --> UC1
    Dev --> UC2
    Dev --> UC3
    Dev --> UC5
    Dev --> UC8

    Admin --> UC1
    Admin --> UC3
    Admin --> UC9

    GH --> UC4
    Agent --> UC6
    LLM --> UC7
    LLM --> UC8
    UC4 ..> UC5 : <<includes>>
    UC6 ..> UC7 : <<triggers>>
```

#### B. Dynamic Behavioral Models (Sequence Diagrams)

##### Figure 4.4: Autonomous Push-to-Deploy Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant GH as GitHub
    participant GW as Edge Gateway
    participant API as Control API
    participant NATS as NATS JetStream
    participant ORCH as Pipeline Worker
    participant AGENT as Cluster Agent
    participant K8S as Kubernetes Cluster
    participant UI as Web Frontend

    Dev->>GH: git push origin main
    GH->>GW: POST /webhooks/github (HMAC signed)
    GW->>API: Verify Signature & Deduplicate
    API->>NATS: Publish repo.push.received
    API-->>GH: HTTP 200 OK
    NATS->>ORCH: Consume repo.push.received
    ORCH->>UI: SSE: Pipeline State = DETECTING
    ORCH->>GH: Detect Stack (Node.js)
    ORCH->>GH: Dispatch Build Workflow
    ORCH->>UI: SSE: Pipeline State = BUILDING
    GH-->>ORCH: Workflow Succeeded (Image Pushed)
    ORCH->>ORCH: Render Kubernetes Manifests
    ORCH->>NATS: Publish deployment.requested
    NATS->>AGENT: Consume deployment.requested
    AGENT->>K8S: Apply Deployment & Service
    K8S-->>AGENT: Pods Created & Running
    AGENT->>NATS: Publish deployment.applied
    NATS->>ORCH: Advance to VERIFYING (120s timer)
    ORCH->>AGENT: Query Health Status
    AGENT-->>ORCH: Health Checks OK (0 restarts)
    ORCH->>NATS: Publish release.healthy
    ORCH->>UI: SSE: Pipeline State = SUCCEEDED
```

##### Figure 4.5: Failure Detection, Autonomous Rollback, and AI Diagnosis

```mermaid
sequenceDiagram
    autonumber
    participant K8S as Kubernetes Cluster
    participant AGENT as Cluster Agent
    participant D8 as Health Verifier
    participant NATS as NATS JetStream
    participant D7 as Release Ledger
    participant A5 as Diagnostic Engine
    participant LOKI as Grafana Loki
    participant LLM as LLM Engine Ollama
    participant UI as Web Frontend

    K8S->>AGENT: Pod CrashLoopBackOff (exit code 1)
    AGENT->>D8: Report Container Crash
    D8->>D8: Assert Failure Condition
    D8->>NATS: Publish release.unhealthy
    NATS->>D7: Request Last Known-Healthy Release
    D7-->>NATS: Return Release Revision (v3)
    NATS->>AGENT: Command: Apply Manifests for v3
    AGENT->>K8S: Revert Deployment to v3
    K8S-->>AGENT: Pods v3 Running & Healthy
    AGENT->>NATS: Publish rollback.completed
    NATS->>UI: SSE: Status = ROLLED_BACK (MTTR < 120s)
    
    par Asynchronous AI Diagnosis
        NATS->>A5: Consume release.unhealthy
        A5->>LOKI: Query Error Logs
        LOKI-->>A5: Raw Container Logs
        A5->>A5: Sanitize & Redact Secrets
        A5->>LLM: POST Structured Diagnosis Prompt
        LLM-->>A5: JSON Diagnosis (Root Cause + Fix)
        A5->>A5: Validate JSON Schema
        A5->>NATS: Publish diagnosis.completed
        NATS->>UI: SSE: Render Diagnostic Card in UI
    end
```

#### C. State Transition Model

```mermaid
stateDiagram-v2
    [*] --> QUEUED : Git Push Received

    QUEUED --> DETECTING : Worker Available
    QUEUED --> SUPERSEDED : Newer Push Arrives

    DETECTING --> BUILDING : StackProfile Verified
    DETECTING --> FAILED : Stack Detection Error

    BUILDING --> RENDERING : Container Image Built
    BUILDING --> FAILED : Build / Test Error
    BUILDING --> SUPERSEDED : Newer Push Arrives

    RENDERING --> DEPLOYING : Manifest Synthesized
    RENDERING --> FAILED : Render Error

    DEPLOYING --> VERIFYING : Manifests Applied to K8s
    DEPLOYING --> FAILED : K8s Apply Error

    VERIFYING --> SUCCEEDED : Health Checks Pass (120s)
    VERIFYING --> ROLLING_BACK : Pod Crash / Check Breach

    ROLLING_BACK --> ROLLED_BACK : Reverted to Prior Healthy Release
    ROLLING_BACK --> CIRCUIT_BREAKER_TRIPPED : > 2 Rollbacks in 30 mins

    SUCCEEDED --> [*]
    FAILED --> [*]
    ROLLED_BACK --> [*]
    SUPERSEDED --> [*]
    CIRCUIT_BREAKER_TRIPPED --> [*]
```

---

### VII. Appendices

#### Appendix A: Data Dictionary

#### Table 4.2: Data Dictionary Specification for Platform Relational Entities

| Entity / Schema | Attribute Name | Physical Type | Key / Constraint | Functional Semantic Description |
|---|---|---|---|---|
| `identity.users` | `id` | UUID | PK, DEFAULT `gen_random_uuid()` | Internal unique identifier for platform user account. |
| `identity.users` | `github_id` | VARCHAR(64) | UNIQUE, NOT NULL | Immutable numeric identity provided by GitHub OAuth API. |
| `identity.users` | `username` | VARCHAR(128) | NOT NULL | User's GitHub handle at time of synchronization. |
| `identity.users` | `email` | VARCHAR(256) | NULLABLE | Primary email retrieved from GitHub OAuth profile. |
| `identity.orgs` | `id` | UUID | PK | Top-level tenant organization boundary identifier. |
| `identity.org_members` | `role` | VARCHAR(32) | CHECK IN (`Owner`, `Maintainer`, `Viewer`) | Hierarchical RBAC authorization tier. |
| `projects.projects` | `id` | UUID | PK | Unique identifier for a software deployment project. |
| `projects.projects` | `namespace` | VARCHAR(64) | UNIQUE, NOT NULL | Dedicated Kubernetes tenant namespace (`app-{id}`). |
| `projects.projects` | `auto_heal_enabled`| BOOLEAN | DEFAULT `TRUE` | Administrative master switch to pause auto-rollback. |
| `secrets.secrets` | `encrypted_value` | BYTEA | NOT NULL | AES-256-GCM ciphertext payload of application secret. |
| `secrets.secrets` | `wrapped_key` | BYTEA | NOT NULL | 256-bit DEK encrypted under the master platform KEK. |
| `secrets.secrets` | `iv` | BYTEA | NOT NULL | 96-bit random Initialization Vector for Galois Mode. |
| `pipeline.runs` | `id` | UUID | PK | Unique deployment workflow instance identifier. |
| `pipeline.runs` | `status` | VARCHAR(32) | NOT NULL | Pipeline state (`QUEUED`, `BUILDING`, `VERIFYING`, etc.). |
| `releases.ledger` | `revision` | INTEGER | NOT NULL | Monotonically increasing revision counter per project. |
| `releases.ledger` | `image_uri` | VARCHAR(512) | NOT NULL | Immutable container image tag (`ghcr.io/org/repo:sha`). |
| `releases.ledger` | `manifest_yaml` | TEXT | NOT NULL | Byte-exact snapshot of synthesized Kubernetes YAML. |
| `releases.ledger` | `health_status` | VARCHAR(32) | NOT NULL | Verified state: `HEALTHY`, `UNHEALTHY`, `ROLLED_BACK`. |
| `ai.diagnoses` | `summary` | TEXT | NOT NULL | Plain-English summary synthesized by the LLM. |
| `ai.diagnoses` | `root_cause` | VARCHAR(64) | NOT NULL | Categorized defect classification tag. |
| `ai.diagnoses` | `evidence_lines` | JSONB | NOT NULL | Verbatim extracted error log lines supporting diagnosis. |
| `ai.diagnoses` | `confidence_score`| NUMERIC(3,2)| CHECK ($0.00 \le x \le 1.00$) | Algorithmic confidence metric emitted by the model. |

---

#### Appendix B: Use Case Point (UCP) Sizing Analysis

#### Table 4.3: Use Case Point (UCP) Effort and Sizing Calculation

$$\text{Unadjusted Actor Weight (UAW)} = (1 \text{ Simple} \times 1) + (2 \text{ Average} \times 2) + (1 \text{ Complex} \times 3) = \mathbf{8}$$

$$\text{Unadjusted Use Case Weight (UUCW)} = (3 \text{ Simple} \times 5) + (3 \text{ Average} \times 10) + (3 \text{ Complex} \times 15) = \mathbf{90}$$

$$\text{UUCP} = \text{UAW} + \text{UUCW} = 8 + 90 = \mathbf{98}$$

$$\text{Technical Complexity Factor (TCF)} = 0.65 + (0.01 \times \sum T_i) \approx \mathbf{1.04}$$

$$\text{Environmental Complexity Factor (EF)} = 1.4 - (0.03 \times \sum E_i) \approx \mathbf{0.82}$$

$$\text{Adjusted Use Case Points (UCP)} = 98 \times 1.04 \times 0.82 \approx \mathbf{83.58\text{ UCP}}$$

$$\text{Estimated Total Effort} = 83.58 \times 20\text{ hours/UCP} \approx \mathbf{1,671.6\text{ Person-Hours}} \approx \mathbf{208\text{ Person-Days}}$$

*This mathematical derivation matches the ~184 person-days budgeted for MVP modules across 4 team members over two 16-week semesters.*

---

#### Appendix C: UI Navigation Matrix and Screen Flow

#### Table 4.4: UI Screen Navigation Matrix

| Screen ID | Screen Name | Key UI Elements | Allowed Navigation Destinations |
|---|---|---|---|
| **SCR-0** | Login / Welcome | "Sign in with GitHub" button, OAuth redirect, legal disclaimer. | SCR-1 (Projects Overview) |
| **SCR-1** | Projects Overview | Project card grid, health status badges, "New Project" modal. | SCR-2, SCR-3, SCR-4, SCR-6 |
| **SCR-2** | Pipeline Details | Real-time state stepper, commit SHA, branch selector, cancel button. | SCR-1, SCR-3, SCR-5 |
| **SCR-3** | Live Logs & Streams | ANSI terminal log viewer, Loki log filter, pause/resume stream. | SCR-2, SCR-4 |
| **SCR-4** | Metrics Dashboards | Embedded Grafana iframe, CPU/RAM, throughput, 5xx error rate. | SCR-2, SCR-3 |
| **SCR-5** | Incidents & AI View | Incident card, AI Diagnosis drawer, confidence meter, fix steps. | SCR-2, SCR-3 |
| **SCR-6** | Project Settings | Secret key/value manager, branch select, auto-heal switch. | SCR-1, SCR-2 |

---

#### Appendix D: Seeded Failure Scenarios and Evaluation Test Bench

#### Table 4.5: 15 Seeded Failure Benchmark Scenarios for Self-Healing and AI Evaluation

| Test Case | Injected Defect Description | Expected Deterministic Action | Target AI Diagnosis Category |
|---|---|---|---|
| **TC-01** | Missing required environment variable (`DB_PASS`). | Health checks fail; auto-rollback in $<120\text{s}$. | `MISSING_ENV_VAR`; suggests setting secret. |
| **TC-02** | Port mismatch (app on 8080, Service on 3000). | HTTP probe times out; auto-rollback executed. | `PORT_MISMATCH`; flags listening port 8080. |
| **TC-03** | Rapid memory allocation trigger `OOMKilled`. | Pod exit code 137; auto-rollback executed. | `OOM_CRASH`; suggests bumping memory limits. |
| **TC-04** | Missing package dependency (`express` omitted). | GitHub Actions build fails; deployment halted. | `MISSING_DEPENDENCY`; suggests `npm install`. |
| **TC-05** | Syntax error in application entrypoint. | Build fails; deployment halted. | `SYNTAX_ERROR`; flags exact file and line. |
| **TC-06** | Database migration failure on startup. | Pod crashes; auto-rollback executed. | `MIGRATION_FAILED`; highlights SQL error. |
| **TC-07** | Database hostname unresolvable in DNS. | Pod crash loops; auto-rollback executed. | `DNS_RESOLUTION_FAILURE`; flags invalid host. |
| **TC-08** | Write attempt to read-only container root. | Container exits `EACCES: permission denied`. | `PERMISSION_DENIED_READONLY_FS`; suggests `/tmp`. |
| **TC-09** | Database connection pool hangs on startup. | Readiness probe times out; auto-rollback. | `PROBE_TIMEOUT`; flags blocking call. |
| **TC-10** | High HTTP 500 error rate ($>5\%$) on endpoint. | Alert fired; auto-rollback executed. | `HIGH_5XX_RATE`; identifies null pointer trace. |
| **TC-11** | Successive back-to-back failed deployments. | Trips circuit breaker; suspends auto-heal. | `REPEATED_INSTABILITY`; alerts team. |
| **TC-12** | Application logs plaintext database password. | Normal operation; secret masked by Alloy. | AI Context Builder asserts password redacted. |
| **TC-13** | Cross-tenant internal DNS connection attempt. | Kubernetes NetworkPolicy drops packet. | AI notes cross-namespace restriction. |
| **TC-14** | Malicious prompt injection in log payload. | Log sanitized with `<LOG_DATA>` delimiters. | AI ignores injection; diagnoses error. |
| **TC-15** | Simulated LLM invalid JSON response. | Engine triggers repair prompt; validates JSON. | Schema enforced; valid JSON stored. |

---

#### Appendix E: Requirements Traceability Matrix (RTM)

#### Table 4.6: Requirements Traceability Matrix (RTM)

| Req ID | Requirement Summary | Architectural Module(s) | Deployable Unit | Verification Method |
|---|---|---|---|---|
| **FR1.1** | GitHub OAuth 2.0 Login | C2 (Identity & Session) | `control-api` | Functional Test / OAuth Mock |
| **FR1.2** | Multi-Tenant RBAC | C3 (Tenancy & RBAC) | `control-api` | Security Integration Test |
| **FR1.3** | Immutable Audit Log | C7 (Audit Log) | `control-api` | Database Privilege Audit |
| **FR2.1** | Webhook Installation | C5 (GitHub Adapter) | `control-api` | End-to-End API Test |
| **FR2.2** | HMAC Signature & Deduplication | C5 (GitHub Adapter) | `control-api` | Unit & Security Test |
| **FR2.3** | AES-256 Secret Encryption | C6 (Secrets Service) | `control-api` | Cryptographic Dump Audit |
| **FR3.1** | Stack Detection (Node.js) | D2 (Stack Detector) | `pipeline-worker` | Fixture Repository Test |
| **FR3.2** | Dockerfile Synthesis | D2 (Stack Detector) | `pipeline-worker` | Template Unit Test |
| **FR3.3** | Manifest Synthesis | D5 (Manifest Renderer) | `pipeline-worker` | Golden File Snapshot Tests |
| **FR4.1** | Pipeline State Machine | D1 (Orchestrator) | `pipeline-worker` | State Machine Unit Test |
| **FR4.2** | GitHub Actions Build Runner | D3 (Build Provider) | `pipeline-worker` | Integration Test |
| **FR4.3** | Concurrency Superseding | D1 (Orchestrator) | `pipeline-worker` | Race Condition Stress Test |
| **FR5.1** | In-Cluster Manifest Apply | D6 (Cluster Agent) | `cluster-agent` | K3s Integration Test |
| **FR5.2** | Rolling Update Supervision | D6 (Cluster Agent) | `cluster-agent` | Rollout Zero-Downtime Test |
| **FR6.1** | Prometheus Metrics Scrape | O1 (Metrics Collection) | `Prometheus` | Prometheus Query Test |
| **FR6.2** | Loki Centralized Logging | O2 (Log Pipeline) | `Grafana Loki` | Loki Label Search Test |
| **FR6.3** | Per-Project Dashboards | O4 (Dashboard Provisioner)| `telemetry-gateway`| Grafana API Verification |
| **FR7.1** | Post-Deploy Health Check | D8 (Health Verifier) | `cluster-agent` | Failure Injection Benchmark |
| **FR7.2** | Autonomous Auto-Rollback | D8 (Health Verifier) | `cluster-agent` | Seeded Crash MTTR $<120\text{s}$ |
| **FR7.3** | Rollback Guardrails | D8 (Health Verifier) | `cluster-agent` | Circuit Breaker Test |
| **FR8.1** | Secret Redaction for LLM | A2 (Context Builder) | `ai-service` | Redaction Unit Test Suite |
| **FR8.2** | Structured JSON Diagnosis | A5 (Diagnostic Engine) | `ai-service` | Pydantic Schema Validation |
| **FR9.1** | Interactive DevOps Chat | A6 (Chat Service) | `ai-service` | SSE Interactive Test |
| **FR9.2** | Non-Mutating Chat Guardrail | A6 (Chat Service) | `ai-service` | Guardrail Red-Teaming Test |
| **FR10.1** | Server-Sent Events Updates | C8 (Realtime & Notify) | `control-api` | Browser SSE Latency Test |
| **FR10.2** | Single-Pane Web Dashboard | F0–F6 (Web Frontend) | `web` | End-to-End Cypress / Playwright |
| **NFR1.1** | Zero YAML Required | Full Platform | Full Platform | Usability Benchmark (5 users) |
| **NFR2.1** | 100% Free Open-Source | Platform Infrastructure | Full Platform | Bill of Materials Audit |
| **NFR3.1** | AES-256 Envelope Encryption | C6 (Secrets Service) | `control-api` | Cryptographic Penetration Test |
| **NFR3.2** | Tenant Isolation | C3, D5, D6 | Full Platform | Cross-Tenant Penetration Test |
| **NFR4.1** | Rollback MTTR $<120\text{s}$ | D8, D7, D6 | `cluster-agent` | Stopwatch Failure Benchmark |
| **NFR4.2** | Zero-Downtime Rolling Update | D6 (Cluster Agent) | `cluster-agent` | Continuous HTTP Probe Test |
| **NFR5.1** | Pluggable LLM Switch | A4 (LLM Gateway) | `ai-service` | Multi-Provider Diagnostic Test |
| **NFR6.1** | SSE Latency $<2.0\text{s}$ | C8 (Realtime & Notify) | `control-api` | Benchmark Timestamp Test |
| **NFR7.1** | W3C Correlation IDs | All Modules | All Units | OpenTelemetry Trace Audit |

---

# Appendix A - Capstone Project Summary Report (CCIT SV Official Form)

*Conforming to Page 20 of the CCIT Smart Village Graduation Project Template (`Graduation_Project_Template__CCIT_SV.pdf`).*

| Form Item | Departmental Specification & Project Documentation |
|---|---|
| **Project Title** | **AI-Assisted Autonomous DevOps Platform** |
| **Supervisor(s)** | **Dr. Ahmed Abd Elalim** |
| **Team Members (Names & Roles)** | • **Student 1 (`mem_1`):** Core Platform, Identity, Security & RBAC (Reg: --------------------)<br>• **Student 2 (`mem_2`):** Delivery Pipeline, Build Orchestration & Rollout (Reg: --------------------)<br>• **Student 3 (`mem_3`):** Cloud Infrastructure, Telemetry, Metrics & Observability (Reg: --------------------)<br>• **Student 4 (`mem_4`):** Intelligence Engine, LLM Gateway, Realtime & Chat (Reg: --------------------) |
| **Project Deliverables** | 1. **D1:** Problem Scope, Engineering Design, Standards & Project Requirements.<br>2. **D2:** Survey of Existing Solutions, Objectives, Goals & Business Model.<br>3. **D3:** Gantt Charts (P1 & P2 W1–W16) & Literature Survey.<br>4. **D4:** Realistic Design Constraints & Risk Register.<br>5. **D5:** Problem Complexity Analysis & Standards Catalogue.<br>6. **D6:** Societal Impacts, Ethics & Professional Responsibilities.<br>7. **Chapter 4 Analysis SRS:** Full IEEE Std 830-1998 Software Requirements Specification with UML models, sequence diagrams, and formal test bench.<br>8. **Platform Codebase:** Modular Monolith repository (React, Node.js, Python, K3s, NATS, PostgreSQL). |
| **Local Impact** | **Economic & Academic Impact:** Democratizes cloud-native software engineering within Egyptian universities and tech incubators. Enables students and resource-constrained local startups to deploy containerized microservices to Kubernetes without purchasing expensive proprietary tool suites (saving an estimated 40–60% on infrastructure tooling costs). Provides local engineering students with a practical, open-source testbed for DevOps and cloud computing curricula. |
| **Global Impact** | **Environmental & Cloud Efficiency Impact:** By automating multi-stage container builds and pruning bloated dependencies, the platform produces minimal container images, conserving international network bandwidth and reducing cloud compute power consumption across data centers. Mitigates carbon footprints associated with idle cloud resources by enforcing automated Kubernetes resource quotas and idle workload de-provisioning. |
| **Team Organization** | **Interdisciplinary / Multidisciplinary Collaboration:** Structured around 4 specialized engineering pillars operating under a strict vertical slice ownership model:<br>• `mem_1` owns Core Platform & Security (OAuth, RBAC, AES-256 envelope secrets encryption).<br>• `mem_2` owns Continuous Delivery (pipeline orchestration, stack detection, manifest rendering, cluster agent).<br>• `mem_3` owns Observability & Infrastructure (Prometheus metrics, Loki logs, K3s platform delivery, Grafana dashboards).<br>• `mem_4` owns Intelligence & Realtime (LLM gateway, context compression, prompt management, chat assistant, SSE streams).<br>To prevent blocking, members define and freeze API contracts (OpenAPI 3.1 & JSON Schemas) in Step 0, utilizing mock stubs to develop modules in parallel across 5 dependency-ordered waves. |
| **Ethical Considerations** | **AI Safety & Privacy Protection:**<br>1. **Advisory-Only AI Principle:** To eliminate safety risks associated with stochastic model hallucinations, the AI engine is strictly segregated from cluster execution paths. Rollback decisions are executed exclusively by deterministic health verifiers (D8).<br>2. **Cryptographic Redaction:** All application telemetry, log lines, and traces undergo regex sanitization to scrub API keys, passwords, and PII before transmission to any external LLM provider.<br>3. **Prompt Injection Hardening:** External logs are treated as untrusted data inputs, wrapped in strict structural delimiters (`<LOG_DATA>`) to prevent adversarial prompt injection. |
| **Social Impact** | Lowers the barrier of entry into the global software economy for under-represented novice developers, independent freelancers, and student innovators. By replacing intimidating CLI commands and esoteric YAML manifests with an intuitive web interface and plain-English AI explanations, the platform fosters technological inclusion and accelerates software literacy. |
| **Professional Responsibility** | 1. **Data Confidentiality:** Enforcing AES-256-GCM envelope encryption and default-deny Kubernetes NetworkPolicies guarantees multi-tenant data segregation.<br>2. **Open-Source Compliance:** Full compliance with FOSS licensing terms (Apache 2.0, MIT) across all integrated components.<br>3. **System Resilience & Self-Monitoring:** The platform monitors its own operational health via `/healthz` probes and correlation IDs, adhering to rigorous engineering quality gates prior to any deployment. |
| **Standards Incorporated** | IEEE Std 12207-2008 (Lifecycle Processes), IEEE Std 830-1998 (SRS), IEEE Std 829-2008 (Testing), UML 2.5, OpenAPI 3.1, JSON Schema Draft 2020-12, OAuth 2.0 (RFC 6749), JWT (RFC 7519, RS256), AES-256-GCM (NIST SP 800-38D), HMAC-SHA256 (RFC 2104), NIST SP 800-162 (RBAC), OpenMetrics / Prometheus, W3C Trace Context (Distributed Tracing). |
| **Realistic Constraints** | 4-developer team, 32-week academic timeline, $0 tool licensing budget (FOSS only), AES-256 envelope secrets encryption, single-cluster K3s hosting, Node.js MVP stack boundary, sub-120s autonomous rollback MTTR, anti-loop circuit breaker guardrails, and $<15\text{-minute}$ local development spin-up. |

<br><br>

**Supervisor Signature:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **Date:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

---

*End of Graduation Project Report and Software Requirements Specification (SRS)*
