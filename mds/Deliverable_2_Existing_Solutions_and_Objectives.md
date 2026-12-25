# Deliverable 2: Determine Existing Solutions, Set Objectives and Goals

**Project Title:** AI-Assisted Autonomous DevOps Platform  
**Institution:** Arab Academy for Science, Technology, and Maritime Transport  
**College:** Computing and Information Technology – Smart Village  
**Supervisor:** Dr. Ahmed Abd Elalim  
**Date:** October 2026

---

## 1. Survey of Existing Solutions (Competitive Analysis)

### 1.1 Current Landscape of DevOps Tools

The modern DevOps ecosystem consists of many specialized tools, each covering only one segment of the software delivery lifecycle. Teams typically assemble a chain of five to eight tools — resulting in high setup friction, steep learning curves, and fragmented workflows. The table below surveys the most prominent tools and their key limitations:

| Tool | Description | Key Limitation |
|---|---|---|
| **Jenkins** | An older open-source tool for automating builds and tests | Requires heavy manual setup and ongoing maintenance; no built-in deployment orchestration or monitoring |
| **GitLab CI/CD** | A platform covering the full development cycle | Tightly coupled to GitLab's own ecosystem; teams using GitHub face friction |
| **GitHub Actions** | Automates tasks triggered by code changes on GitHub | Suitable for simple CI workflows but limited in deployment orchestration and offers no monitoring or AI features |
| **Harness** | An enterprise-grade platform with some AI features | Very expensive (hundreds of dollars per user per month); inaccessible to students and small teams |
| **CircleCI** | A cloud service focused on fast building and testing | Offers only limited deployment support and no monitoring or log aggregation |
| **Octopus Deploy** | Specializes in release management | Does not build, test, or monitor software; requires a separate CI tool |
| **ArgoCD** | Handles automated Kubernetes deployment (GitOps) | Provides no building, testing, monitoring, or AI features; requires many companion tools |

### 1.2 Common Gaps Identified

After analyzing the landscape, four systemic gaps emerge:

1. **No End-to-End Integration in a Single Tool** — Every existing solution requires at least two to five companion tools. No single platform covers build → test → deploy → monitor → heal in one interface.

2. **No AI-Assisted Diagnostics** — None of the surveyed tools include a built-in AI assistant that reads logs, explains failures in plain English, and suggests fixes. Harness has limited AI features, but at prohibitive cost.

3. **High Cost and Complexity for Small Teams** — Enterprise platforms (Harness, GitLab Ultimate) cost $100–$300+ per user per month. Students, startups, and freelancers are effectively excluded.

4. **Passive Monitoring, No Self-Healing** — Existing observability tools (Prometheus, Grafana, Datadog) alert teams when something breaks, but do not automatically roll back or remediate failures.

### 1.3 Techniques Identified in Related Literature

| Technique | Method / Technology |
|---|---|
| Continuous Integration & Delivery (CI/CD) | Automated workflow execution via GitHub Actions |
| Containerization | Standardized application packaging with Docker |
| Container Orchestration | Scalable deployment and automated rollout/rollback using Kubernetes |
| Observability & Logging | Real-time metric scraping via Prometheus, centralized log streaming via Grafana Loki, visual analytics via Grafana dashboards |
| AIOps & LLM Integration | Automated log interpretation and natural-language prompt engineering using Ollama (local Llama 3/Mistral models) or external LLM APIs (OpenAI/Gemini) |

---

## 2. Project Objectives and Goals

### 2.1 Primary Objectives

Based on the identified gaps, this project establishes the following primary objectives:

1. **Eliminate DevOps tool fragmentation** — Provide a single "pane of glass" interface that replaces five to eight separate tools with one unified web application.

2. **Reduce Mean Time to Resolution (MTTR)** — Use AI-driven log analysis to explain failures in plain English and suggest actionable fixes, shortening incident response time.

3. **Automate continuous deployment and self-healing** — Implement auto-rollback logic (deterministic, not AI-driven) that reverts to the last known-good release without human intervention when health checks fail.

4. **Make DevOps accessible to non-experts** — Enable students, small teams, and freelancers to deploy cloud-native applications without writing Dockerfiles, YAML manifests, or configuring infrastructure.

5. **Maintain zero tool subscription costs** — Use only free and open-source technologies (Kubernetes, Prometheus, Loki, Grafana, NATS, PostgreSQL) so the platform is economically viable for the target audience.

### 2.2 Specific Goals and Success Criteria

| Goal | Success Criterion |
|---|---|
| **G1: One-Click Deployment** | A new user with no DevOps knowledge connects a GitHub repository and triggers a first successful deployment without touching any YAML or CLI |
| **G2: Automated Image Build** | Every `git push` to the tracked branch automatically triggers a Docker build and publishes the image to the container registry |
| **G3: Kubernetes Deployment** | After a successful build, the platform automatically applies manifests and verifies the rollout in a Kubernetes cluster |
| **G4: 24/7 Health Monitoring** | The platform continuously scrapes metrics and logs; Grafana dashboards are provisioned automatically per project |
| **G5: Automated Rollback** | A crash-looping or unhealthy release is automatically rolled back to the previous healthy version within 2 minutes |
| **G6: AI Diagnosis** | On at least 70% of seeded failure scenarios, the AI correctly identifies the primary root cause and produces a structured explanation (summary, evidence, fix steps) |
| **G7: Multi-LLM Support** | Switching between Ollama (local), OpenAI, and Gemini requires only a configuration change — no code change |
| **G8: Tenant Isolation** | An automated test proves that a user from one organization cannot access any data or resources belonging to another organization |
| **G9: Security Compliance** | All secrets stored in the database are AES-256-GCM encrypted; no plaintext appears in any log; all traffic is encrypted via HTTPS |
| **G10: Developer Experience** | The platform's local stack (`make up`) starts in under 15 minutes on a fresh laptop |

### 2.3 Business Model (Context)

The platform is designed with the following commercial trajectory in mind:

- **Freemium core** for students and open-source projects (free).
- **Tiered SaaS subscription** ($15–$25 per user/month) for commercial teams — significantly undercuts Harness and similar tools.
- **Self-hosted enterprise licensing** for organizations requiring custom infrastructure deployments.

---

## 3. How This Project Improves Upon Existing Solutions

| Capability | Jenkins | GitLab CI/CD | GitHub Actions | Harness | **This Platform** |
|---|---|---|---|---|---|
| One-click deployment | No | Partial | No | Yes | **Yes** |
| Built-in Kubernetes management | No | Partial | No | Yes | **Yes** |
| Automated self-healing / rollback | No | No | No | Partial | **Yes** |
| AI log diagnosis | No | No | No | Limited | **Yes** |
| Conversational AI troubleshooting | No | No | No | No | **Yes** |
| Built-in monitoring & dashboards | No | No | No | Partial | **Yes** |
| Open-source, zero subscription cost | Yes | Partial | Partial | No | **Yes** |
| No YAML/manifest required by user | No | No | No | No | **Yes** |

---

*End of Deliverable 2*
