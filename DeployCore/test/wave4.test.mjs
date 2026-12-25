import test from "node:test";
import assert from "node:assert/strict";

import { PipelineOrchestrator, STATES } from "../apps/pipeline-worker/src/orchestrator/pipelineOrchestrator.mjs";
import { detectNodeStack, generateDockerfile } from "../apps/pipeline-worker/src/detector/stackDetector.mjs";
import { renderManifests } from "../apps/pipeline-worker/src/renderer/manifestRenderer.mjs";
import { ReleaseLedger } from "../apps/control-api/src/ledger/releaseLedger.mjs";
import { ClusterAgentApplier } from "../apps/cluster-agent/src/applier/applier.mjs";
import { HealthVerifier } from "../apps/cluster-agent/src/health-verifier/healthVerifier.mjs";
import { IncidentService } from "../apps/control-api/src/incidents/incidentService.mjs";

const ORG = "aaaa1111-1111-1111-1111-111111111111";
const PROJ = "11111111-1111-1111-1111-111111111111";

const projectConfig = {
  version: "1.0",
  project_id: PROJ,
  org_id: ORG,
  name: "demo-app",
  namespace: "app-demo",
  repository: { full_name: "acme/demo-app", url: "https://github.com/acme/demo-app", default_branch: "main" },
  runtime: { port: 3000, env_keys: ["DB_PASS"] },
  scaling: { replicas: 2, cpu_request: "100m", cpu_limit: "500m", memory_request: "128Mi", memory_limit: "512Mi" },
  health_check: { path: "/healthz", initial_delay_seconds: 10, timeout_seconds: 2 },
  auto_heal: { enabled: true, verification_window_seconds: 120, max_rollbacks_per_window: 2, window_minutes: 30 },
};

test("D1 supersedes queued/building runs on newer push and deduplicates delivery_id", () => {
  const orch = new PipelineOrchestrator();
  const r1 = orch.handlePushEvent({
    project_id: PROJ,
    org_id: ORG,
    correlation_id: "c1",
    data: { delivery_id: "d1", branch: "main", commit_sha: "aaa" },
  });
  orch.transition(r1.run.id, STATES.DETECTING);
  orch.transition(r1.run.id, STATES.BUILDING);

  // Duplicate delivery ignored
  const dup = orch.handlePushEvent({
    project_id: PROJ,
    org_id: ORG,
    correlation_id: "c1",
    data: { delivery_id: "d1", branch: "main", commit_sha: "aaa" },
  });
  assert.equal(dup.duplicate, true);

  // Newer push supersedes BUILDING run
  const r2 = orch.handlePushEvent({
    project_id: PROJ,
    org_id: ORG,
    correlation_id: "c2",
    data: { delivery_id: "d2", branch: "main", commit_sha: "bbb" },
  });
  assert.equal(r2.superseded, r1.run.id);
  const list = orch.listByProject(PROJ);
  assert.equal(list.find((r) => r.id === r1.run.id).status, STATES.SUPERSEDED);
});

test("D1 end-to-end push -> deploy -> crash -> auto-rollback -> incident opened", async () => {
  const orch = new PipelineOrchestrator();
  const ledger = new ReleaseLedger();
  const applied = [];
  const agent = new ClusterAgentApplier({ k8sClient: { applyManifests: async (a) => applied.push(a) } });
  const verifier = new HealthVerifier({ releaseLedger: ledger });
  const incidents = new IncidentService();

  // 1. Healthy release v1
  const profile = detectNodeStack({ files: ["package.json"], packageJson: { scripts: { start: "node index.js" } } });
  assert.match(generateDockerfile(profile), /USER node/);
  const yamlV1 = renderManifests(projectConfig, "ghcr.io/acme/demo:v1", { release: "v1" });
  const rel1 = ledger.record({ projectId: PROJ, orgId: ORG, imageUri: "ghcr.io/acme/demo:v1", manifestYaml: yamlV1 });
  const v1Result = verifier.verifyRelease({
    release: rel1,
    checks: { podPhase: "Running", restartCount: 0, httpStatus: 200, probeLatencyMs: 120, errorRate: 0 },
  });
  assert.equal(v1Result.healthy, true);

  // 2. Bad push v2
  const { run } = orch.handlePushEvent({
    project_id: PROJ,
    org_id: ORG,
    correlation_id: "corr-bad",
    data: { delivery_id: "d-v2", branch: "main", commit_sha: "badsha" },
  });
  orch.transition(run.id, STATES.DETECTING);
  orch.transition(run.id, STATES.BUILDING);
  orch.transition(run.id, STATES.RENDERING);
  const yamlV2 = renderManifests(projectConfig, "ghcr.io/acme/demo:v2", { release: "v2" });
  const rel2 = ledger.record({ projectId: PROJ, orgId: ORG, imageUri: "ghcr.io/acme/demo:v2", manifestYaml: yamlV2 });
  orch.transition(run.id, STATES.DEPLOYING);
  await agent.handleDeploymentRequested({
    project_id: PROJ,
    org_id: ORG,
    correlation_id: "corr-bad",
    data: { pipeline_run_id: run.id, revision: rel2.revision, namespace: "app-demo", manifest_yaml: yamlV2 },
  });
  orch.transition(run.id, STATES.VERIFYING);

  // 3. Health check fails -> deterministic rollback + incident
  const v2Result = verifier.verifyRelease({
    release: rel2,
    correlationId: "corr-bad",
    checks: { podPhase: "CrashLoopBackOff", restartCount: 2, httpStatus: 500, probeLatencyMs: 5000, errorRate: 0.9 },
  });
  assert.equal(v2Result.healthy, false);
  const rbReq = v2Result.eventsOut.find((e) => e.type === "rollback.requested");
  assert.ok(rbReq);
  const rbDone = await agent.handleRollbackRequested(rbReq);
  assert.equal(rbDone.type, "rollback.completed");
  assert.equal(rbDone.data.to_revision, 1);
  orch.transition(run.id, STATES.ROLLED_BACK, rbReq.data.reason);

  const unhealthyEvt = v2Result.eventsOut.find((e) => e.type === "release.unhealthy");
  const inc = incidents.ingest(unhealthyEvt);
  assert.equal(inc.eventsOut[0].type, "incident.opened");
  assert.equal(inc.eventsOut[1].type, "diagnosis.requested");
});
