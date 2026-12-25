# DeployCore Observability Label Contract (O1 / O2 / O5)

Every metric time series (Prometheus) and every log stream (Loki) **must** carry the tenant isolation labels below:

| Label | Source | Example | Purpose |
|---|---|---|---|
| `org` | Namespace label `deploycore.io/org` | `22222222-2222-2222-2222-222222222222` | Top-level tenant isolation |
| `project` | Namespace / pod label `deploycore.io/project` | `11111111-1111-1111-1111-111111111111` | Per-project dashboard & query filter |
| `release` | Pod label `deploycore.io/release` | `v1` | Correlates crashes/alerts to a specific release |
| `pod` | Kubernetes pod name (logs only) | `demo-node-app-7d4b9c-abc12` | Pod-level debugging |

## Retention Targets
- **Prometheus (O1):** 15 days (reduce to 7 days on small staging VMs)
- **Grafana Loki (O2):** 7 days per tenant

## Security Rule
The **Telemetry Gateway (O5)** injects `org` and `project` labels **server-side** from the authenticated user's JWT/membership. User-supplied label overrides are rejected.
