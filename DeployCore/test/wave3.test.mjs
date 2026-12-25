import test from "node:test";
import assert from "node:assert/strict";

import { detectNodeStack, generateDockerfile } from "../apps/pipeline-worker/src/detector/stackDetector.mjs";
import { ReleaseLedger } from "../apps/control-api/src/ledger/releaseLedger.mjs";
import { HealthVerifier } from "../apps/cluster-agent/src/health-verifier/healthVerifier.mjs";

const ORG_A = "aaaa1111-1111-1111-1111-111111111111";
const PROJ_1 = "11111111-1111-1111-1111-111111111111";

test("D2 detects Node.js npm project and generates hardened non-root Dockerfile", () => {
  const profile = detectNodeStack({
    files: ["package.json", "package-lock.json", "src/index.js"],
    packageJson: {
      name: "demo",
      engines: { node: ">=18" },
      scripts: { build: "tsc", start: "node dist/index.js" },
    },
  });
  assert.equal(profile.runtime, "nodejs");
  assert.equal(profile.runtime_version, "18-alpine");
  assert.equal(profile.package_manager, "npm");
  assert.equal(profile.has_dockerfile, false);

  const dockerfile = generateDockerfile(profile);
  assert.match(dockerfile, /FROM node:18-alpine AS builder/);
  assert.match(dockerfile, /FROM node:18-alpine AS runner/);
  assert.match(dockerfile, /USER node/);
});

test("D2 detects yarn lockfile and rejects non-Node repos in MVP", () => {
  const profile = detectNodeStack({
    files: ["package.json", "yarn.lock"],
    packageJson: { scripts: { start: "node server.js" } },
  });
  assert.equal(profile.package_manager, "yarn");
  assert.throws(() => detectNodeStack({ files: ["requirements.txt"], packageJson: {} }), /Unsupported stack/);
});

test("D8 triggers auto-rollback on unhealthy release and enforces circuit breaker after 2 rollbacks", () => {
  const ledger = new ReleaseLedger();
  const r1 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v1", manifestYaml: "yaml-v1" });
  ledger.markStatus(r1.id, "HEALTHY");

  const verifier = new HealthVerifier({ releaseLedger: ledger, maxRollbacksPerWindow: 2 });
  const badChecks = { podPhase: "Running", restartCount: 3, httpStatus: 500, probeLatencyMs: 2500, errorRate: 0.4 };
  const t0 = Date.now();

  // Rollback 1 (allowed)
  const r2 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v2", manifestYaml: "yaml-v2" });
  const res2 = verifier.verifyRelease({ release: r2, checks: badChecks, nowMs: t0 });
  assert.equal(res2.healthy, false);
  assert.equal(res2.rollbackTarget.id, r1.id);
  assert.equal(res2.eventsOut[1].type, "rollback.requested");

  // Guardrail 1: second rollback on the same release is blocked
  const res2Again = verifier.verifyRelease({ release: r2, checks: badChecks, nowMs: t0 + 1000 });
  assert.equal(res2Again.rollbackSkipped, "already_rolled_back");

  // Rollback 2 (allowed)
  const r3 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v3", manifestYaml: "yaml-v3" });
  const res3 = verifier.verifyRelease({ release: r3, checks: badChecks, nowMs: t0 + 2000 });
  assert.equal(res3.eventsOut[1].type, "rollback.requested");

  // Guardrail 2: 3rd rollback within 30 minutes trips circuit breaker
  const r4 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v4", manifestYaml: "yaml-v4" });
  const res4 = verifier.verifyRelease({ release: r4, checks: badChecks, nowMs: t0 + 3000 });
  assert.equal(res4.circuitBreakerTripped, true);
  assert.equal(res4.rollbackSkipped, "circuit_breaker_tripped");
});

test("D8 respects per-project autoHealEnabled pause switch", () => {
  const ledger = new ReleaseLedger();
  const r1 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v1", manifestYaml: "yaml-v1" });
  ledger.markStatus(r1.id, "HEALTHY");
  const r2 = ledger.record({ projectId: PROJ_1, orgId: ORG_A, imageUri: "img:v2", manifestYaml: "yaml-v2" });

  const verifier = new HealthVerifier({ releaseLedger: ledger });
  const res = verifier.verifyRelease({
    release: r2,
    autoHealEnabled: false,
    checks: { podPhase: "CrashLoopBackOff", restartCount: 2, httpStatus: 503, probeLatencyMs: 100, errorRate: 1 },
  });
  assert.equal(res.rollbackSkipped, "auto_heal_paused");
});
