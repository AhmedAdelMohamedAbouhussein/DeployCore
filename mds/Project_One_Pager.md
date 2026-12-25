# Project Overview — DeployCore

**Proposed Project Name:** DeployCore *(AI-Assisted Autonomous DevOps Platform)*  
**Institution:** Arab Academy for Science, Technology, and Maritime Transport (AASTMT) — CCIT, Smart Village  
**Supervisor:** Dr. Ahmed Abd Elalim  
**Team:** Ahmed Adel (ID: `________`), Omar Wael (ID: `________`), Mohamed El Hosany (ID: `________`), Ahmed Tarek (ID: `________`)  

---

## What Is DeployCore?

When a software team finishes writing an application, getting it online so real users can access it—and keeping it running smoothly—is surprisingly hard. Today, teams have to connect **five to eight different tools** just to publish updates, check if the app is healthy, and figure out why it crashed when something goes wrong. Setting up and maintaining these tools takes specialized experts, costs a lot of money, and slows teams down.

**DeployCore** solves this by putting everything into **one simple web platform**. Instead of managing complex technical tools, a developer simply connects their code project to DeployCore. From there, DeployCore automatically publishes the application online, watches over it 24/7, fixes crashes on its own, and uses AI to explain any problem in plain English.

---

## How It Helps (Key Features)

- **Publish in One Click:** Developers connect their **GitHub** repository and launch their app online without writing complicated setup files or learning server commands. Whenever they push new code, **GitHub Actions** and **Docker** automatically package the app, and **Kubernetes (K3s)** runs it reliably in the cloud.
- **Always-On Health Watching:** DeployCore keeps an eye on the live application around the clock using **Prometheus** (for performance tracking), **Grafana Loki** (for collecting system logs), and **Grafana** (for easy-to-read visual dashboards)—all set up automatically for every project.
- **Automatic Self-Recovery:** If a new update breaks the app or causes it to crash, DeployCore notices right away and automatically switches back to the last working version within minutes—so users barely experience any downtime.
- **Plain-English AI Assistant:** When something goes wrong, DeployCore's built-in AI assistant reads what happened (while keeping private passwords and sensitive data hidden) and explains the issue clearly: *what broke, why it happened, and how to fix it*. Developers can also chat with the assistant to ask follow-up questions.
- **Flexible AI Support (Local & Cloud):** DeployCore works with **Ollama** (running open-source AI models like **Llama 3** and **Mistral** locally at zero cost and full privacy) and can also connect to cloud AI providers such as **OpenAI** and **Google Gemini**.
- **Safe & Private by Default:** Every project runs in its own isolated space with locked-down access, **PostgreSQL** and **Redis** for reliable data handling, **NATS JetStream** for smooth background workflows, and encrypted passwords and keys.

---

## Technology Summary & Who It Is For

- **Built 100% on Free, Open-Source Tools:** **React** & **TypeScript** (Web Interface), **Node.js** & **Python (FastAPI)** (Backend & AI Service), **GitHub Actions**, **Docker**, **Kubernetes (K3s)**, **Prometheus**, **Grafana Loki**, **Grafana**, **NATS JetStream**, **PostgreSQL**, **Redis**, and **Ollama (Llama 3 / Mistral)** / **OpenAI** / **Gemini**.
- **Who Benefits:** **Students & new developers** (launch apps without server expertise), **startups & small teams** (enterprise-grade reliability at \$0 tool cost), and **freelancers** (manage multiple client projects from one dashboard).

In short, **DeployCore** takes the hardest, most expensive part of launching and running software—and makes it **automatic, self-healing, and easy to understand**.
