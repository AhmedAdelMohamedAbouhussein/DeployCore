/**
 * O5 — Telemetry Query Service (Wave 2)
 * Enforces server-side `org` and `project` label injection for Loki (LogQL)
 * and Prometheus (PromQL) queries so tenants can NEVER read another tenant's data.
 */

const ALLOWED_METRICS = new Map([
  ["cpu", (s) => `sum(rate(container_cpu_usage_seconds_total{${s}}[5m]))`],
  ["memory", (s) => `sum(container_memory_working_set_bytes{${s}})`],
  ["restarts", (s) => `sum(increase(kube_pod_container_status_restarts_total{${s}}[5m]))`],
  ["request_rate", (s) => `sum(rate(traefik_service_requests_total{${s}}[1m]))`],
  [
    "error_rate",
    (s) =>
      `sum(rate(traefik_service_requests_total{${s},code=~"5.."}[2m])) / clamp_min(sum(rate(traefik_service_requests_total{${s}}[2m])), 0.001)`,
  ],
  [
    "latency_p95",
    (s) =>
      `histogram_quantile(0.95, sum by (le) (rate(traefik_service_request_duration_seconds_bucket{${s}}[5m])))`,
  ],
]);

function escapeLabelValue(val, field) {
  if (typeof val !== "string" || !/^[a-zA-Z0-9_-]+$/.test(val)) {
    throw new Error(`Invalid ${field} label value`);
  }
  return val;
}

export function buildTenantLogQL({ orgId, projectId, release = null, contains = null }) {
  const org = escapeLabelValue(orgId, "orgId");
  const project = escapeLabelValue(projectId, "projectId");
  const parts = [`org="${org}"`, `project="${project}"`];
  if (release) {
    parts.push(`release="${escapeLabelValue(release, "release")}"`);
  }
  let query = `{${parts.join(",")}}`;
  if (contains && typeof contains === "string") {
    const safeText = contains.replace(/["\\]/g, "\\$&");
    query += ` |= "${safeText}"`;
  }
  return query;
}

export function buildTenantPromQL({ orgId, projectId, metric }) {
  const org = escapeLabelValue(orgId, "orgId");
  const project = escapeLabelValue(projectId, "projectId");
  const builder = ALLOWED_METRICS.get(metric);
  if (!builder) {
    throw new Error(`Unsupported metric: ${metric}`);
  }
  const selector = `org="${org}",project="${project}"`;
  return builder(selector);
}
