import test from "node:test";
import assert from "node:assert/strict";
import crypto from "node:crypto";

import { ROLES, isAuthorized, assertAuthorized } from "../apps/control-api/src/tenancy/rbac.mjs";
import { GitHubWebhookHandler } from "../apps/control-api/src/github/webhook.mjs";
import { ReleaseLedger } from "../apps/control-api/src/ledger/releaseLedger.mjs";
import { ClusterAgentApplier } from "../apps/cluster-agent/src/applier/applier.mjs";
import { AlertReceiver } from "../apps/control-api/src/alerts-receiver/alertReceiver.mjs";
import { buildTenantLogQL, buildTenantPromQL } from "../apps/telemetry-gateway/src/query/queryBuilder.mjs";
import { RealtimeBroker } from "../apps/control-api/src/notify/realtimeBroker.mjs";
import { IncidentService } from "../apps/control-api/src/incidents/incidentService.mjs";

const ORG_A = "aaaa1111-1111-1111-1111-111111111111";
const ORG_B = "bbbb2222-2222-2222-2222-222222222222";
const PROJ_1 = "11111111-1111-1111-1111-111111111111";

test("C3 enforces RBAC and blocks cross-tenant access", () => {
  assert.equal(
    isAuthorized({ userOrgId: ORG_A, targetOrgId: ORG_A, role: ROLES.OWNER, permission: "secrets:write" }),
    true
  );
  assert.equal(
    isAuthorized({ userOrgId: ORG_A, targetOrgId: ORG_A, role: ROLES.VIEWER, permission: "secrets:write" }),
    false
  );
  assert.equal(
    isAuthorized({ userOrgId: ORG_A, targetOrgId: ORG_B, role: ROLES.OWNER, permission: "project:read" }),
    false
  );
  assert.throws(
    () => assertAuthorized({ userOrgId: ORG_A, targetOrgId: ORG_B, role: ROLES.OWNER, permission: "project:read" }),
    /Forbidden/
  );
});

test("C5 verifies HMAC signature, deduplicates delivery ID, and emits repo.push.received", () => {
  const secret = "test-webhook-secret";
  const handler = new GitHubWebhookHandler({ webhookSecret: secret });
  const body = JSON.stringify({
    ref: "refs/heads/main",
    after: "abc123def456",
    repository: { full_name: "acme/demo" },
    pusher: { name: "ahmed" },
  });
  const sig = "sha256=" + crypto.createHmac("sha256", secret).update(body).digest("hex");

  const first = handler.handle({
    rawBody: body,
    headers: {
      "x-hub-signature-256": sig,
      "x-github-delivery": "deliv-1",
      "x-github-event": "push",
    },
    projectId: PROJ_1,
    orgId: ORG_A,
  });
  assert.equal(first.duplicate, false);
  assert.equal(first.event.type, "repo.push.received");
  assert.equal(first.event.data.branch, "main");

  const dup = handler.handle({
    rawBody: body,
    headers: {
      "x-hub-signature-256": sig,
      "x-github-delivery": "deliv-1",
      "x-github-event": "push",
    },
    projectId: PROJ_1,
    orgId: ORG_A,
  });
  assert.equal(dup.duplicate, true);
  assert.equal(dup.event, null);

  assert.throws(
    () =>
      handler.handle({
        rawBody: body,
        headers: {
          "x-hub-signature-256": "sha256=deadbeef",
          "x-github-delivery": "deliv-2",
          "x-github-event": "push",
        },
        projectId: PROJ_1,
        orgId: ORG_A,
      }),
    /Invalid GitHub webhook/
  );
});

test("D7 never returns unhealthy or rolled-back releases from getLastKnownGood", () => {
  const ledger = new ReleaseLedger();
  const r1 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v1", manifestYaml: "v1" });
  ledger.markStatus(r1.id, "HEALTHY");
  const r2 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v2", manifestYaml: "v2" });
  ledger.markStatus(r2.id, "UNHEALTHY");
  const r3 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v3", manifestYaml: "v3" });
  ledger.markStatus(r3.id, "ROLLED_BACK");

  const lkg = ledger.getLastKnownGood(PROJ_1);
  assert.equal(lkg.id, r1.id);
  assert.equal(lkg.revision, 1);
});

test("D6 applies deployment and rollback events cleanly", async () => {
  const applied = [];
  const agent = new ClusterAgentApplier({
    k8sClient: {
      applyManifests: async (args) => applied.push(args),
    },
  });

  const out = await agent.handleDeploymentRequested({
    project_id: PROJ_1,
    org_id: ORG_A,
    correlation_id: "corr-1",
    data: { pipeline_run_id: "run-1", revision: 1, namespace: "app-demo", manifest_yaml: "kind: Deployment" },
  });
  assert.equal(out.type, "deployment.applied");
  assert.equal(applied.length, 1);

  const rb = await agent.handleRollbackRequested({
    project_id: PROJ_1,
    org_id: ORG_A,
    correlation_id: "corr-1",
    data: { from_revision: 2, to_revision: 1, namespace: "app-demo", target_manifest_yaml: "kind: Deployment" },
  });
  assert.equal(rb.type, "rollback.completed");
  assert.equal(rb.data.to_revision, 1);
});

test("O3 authenticates Alertmanager webhooks and deduplicates firing alerts", () => {
  const receiver = new AlertReceiver();
  const payload = {
    alerts: [
      {
        status: "firing",
        fingerprint: "fp-1",
        labels: { alertname: "DeployCoreCrashLoop", org: ORG_A, project: PROJ_1, release: "v2", severity: "critical" },
        annotations: { summary: "CrashLoopBackOff" },
      },
    ],
  };

  assert.throws(() => receiver.receive(payload, "bad-token", "good-token"), /Unauthorized/);
  const first = receiver.receive(payload, "good-token", "good-token");
  assert.equal(first.length, 1);
  assert.equal(first[0].type, "alert.fired");

  const second = receiver.receive(payload, "good-token", "good-token");
  assert.equal(second.length, 0);
});

test("O5 enforces server-side org and project labels", () => {
  const logql = buildTenantLogQL({ orgId: ORG_A, projectId: PROJ_1, release: "v1", contains: "error" });
  assert.equal(logql, `{org="${ORG_A}",project="${PROJ_1}",release="v1"} |= "error"`);
  const promql = buildTenantPromQL({ orgId: ORG_A, projectId: PROJ_1, metric: "error_rate" });
  assert.match(promql, new RegExp(`org="${ORG_A}",project="${PROJ_1}"`));
  assert.throws(() => buildTenantLogQL({ orgId: 'a",b="c', projectId: PROJ_1 }), /Invalid orgId/);
});

test("C8 isolates SSE events by org and project", () => {
  const broker = new RealtimeBroker();
  const gotA = [];
  const gotB = [];
  broker.subscribe({ orgId: ORG_A, projectId: PROJ_1 }, (frame) => gotA.push(frame));
  broker.subscribe({ orgId: ORG_B, projectId: PROJ_1 }, (frame) => gotB.push(frame));

  const count = broker.publish({
    id: "e1",
    type: "deployment.applied",
    org_id: ORG_A,
    project_id: PROJ_1,
  });
  assert.equal(count, 1);
  assert.equal(gotA.length, 1);
  assert.equal(gotB.length, 0);
});

test("A1 correlates repeated failures into one incident", () => {
  const svc = new IncidentService();
  const t0 = "2026-12-25T19:00:00.000Z";
  const t1 = "2026-12-25T19:01:00.000Z";

  const first = svc.ingest({
    id: "ev-1",
    type: "alert.fired",
    occurred_at: t0,
    correlation_id: "c1",
    project_id: PROJ_1,
    org_id: ORG_A,
    data: { severity: "critical", summary: "CrashLoopBackOff" },
  });
  assert.equal(first.eventsOut.length, 2);
  assert.equal(first.eventsOut[0].type, "incident.opened");
  assert.equal(first.eventsOut[1].type, "diagnosis.requested");

  const second = svc.ingest({
    id: "ev-2",
    type: "release.unhealthy",
    occurred_at: t1,
    correlation_id: "c1",
    project_id: PROJ_1,
    org_id: ORG_A,
    data: { reason: "HTTP probe failed" },
  });
  assert.equal(second.incident.id, first.incident.id);
  assert.equal(second.incident.signals.length, 2);
  assert.equal(second.eventsOut.length, 0);
});
