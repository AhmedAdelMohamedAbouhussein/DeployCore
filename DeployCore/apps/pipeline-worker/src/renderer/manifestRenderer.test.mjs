import test from "node:test";
import assert from "node:assert/strict";
import { renderManifests } from "./manifestRenderer.mjs";

const sampleConfig = {
  version: "1.0",
  project_id: "11111111-1111-1111-1111-111111111111",
  org_id: "22222222-2222-2222-2222-222222222222",
  name: "demo-node-app",
  namespace: "app-demo-node",
  repository: {
    full_name: "acme/demo-node-app",
    url: "https://github.com/acme/demo-node-app",
    default_branch: "main",
  },
  runtime: {
    port: 3000,
    env_keys: ["REDIS_URL", "DATABASE_URL"],
  },
  scaling: {
    replicas: 2,
    cpu_request: "100m",
    cpu_limit: "500m",
    memory_request: "128Mi",
    memory_limit: "512Mi",
  },
  health_check: {
    path: "/healthz",
    initial_delay_seconds: 10,
    timeout_seconds: 2,
  },
  auto_heal: {
    enabled: true,
    verification_window_seconds: 120,
    max_rollbacks_per_window: 2,
    window_minutes: 30,
  },
  ingress: {
    host: "demo.deploycore.local",
    tls: true,
  },
};

test("D5 renders deterministic byte-identical manifests", () => {
  const image = "ghcr.io/acme/demo-node-app:sha-abcdef1";
  const out1 = renderManifests(sampleConfig, image, { release: "v1" });
  const out2 = renderManifests(sampleConfig, image, { release: "v1" });
  assert.equal(out1, out2);
});

test("D5 enforces security hardening, zero-downtime rollout, and sorted env keys", () => {
  const yaml = renderManifests(sampleConfig, "ghcr.io/acme/demo-node-app:v1", { release: "v1" });
  assert.match(yaml, /kind: Namespace/);
  assert.match(yaml, /pod-security\.kubernetes\.io\/enforce: restricted/);
  assert.match(yaml, /kind: ResourceQuota/);
  assert.match(yaml, /kind: NetworkPolicy/);
  assert.match(yaml, /kind: Deployment/);
  assert.match(yaml, /maxUnavailable: 0/);
  assert.match(yaml, /runAsNonRoot: true/);
  assert.match(yaml, /allowPrivilegeEscalation: false/);
  assert.match(yaml, /readOnlyRootFilesystem: true/);
  assert.match(yaml, /kind: Service/);
  assert.match(yaml, /kind: Ingress/);
  // Env keys sorted alphabetically (DATABASE_URL before REDIS_URL)
  assert.ok(yaml.indexOf("name: DATABASE_URL") < yaml.indexOf("name: REDIS_URL"));
});

test("D5 rejects invalid namespace outside app-* prefix", () => {
  const bad = { ...sampleConfig, namespace: "default" };
  assert.throws(() => renderManifests(bad, "ghcr.io/acme/app:v1"), /Namespace must match/);
});
