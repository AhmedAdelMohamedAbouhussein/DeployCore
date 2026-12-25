/**
 * D8 — Health Verifier & Rollback Controller (Wave 3)
 * Strictly DETERMINISTIC (zero AI dependency).
 * Enforces all safety guardrails (SRS FR7.3):
 *   1. At most one automatic rollback per release.
 *   2. Loop breaker: stops auto-rollback after 2 rollbacks in 30 minutes.
 *   3. Never roll back to a release that was itself marked unhealthy.
 *   4. Per-project autoHealEnabled override switch.
 */
import crypto from "node:crypto";

export class HealthVerifier {
  constructor({
    releaseLedger,
    maxRollbacksPerWindow = 2,
    windowMs = 30 * 60 * 1000,
    maxErrorRate = 0.05,
    maxProbeLatencyMs = 2000,
  }) {
    this.releaseLedger = releaseLedger;
    this.maxRollbacksPerWindow = maxRollbacksPerWindow;
    this.windowMs = windowMs;
    this.maxErrorRate = maxErrorRate;
    this.maxProbeLatencyMs = maxProbeLatencyMs;
    this.rolledBackReleaseIds = new Set();
    this.rollbackHistory = new Map(); // projectId -> Array<timestampMs>
  }

  evaluateChecks({ podPhase, restartCount, httpStatus, probeLatencyMs, errorRate }) {
    const reasons = [];
    if (podPhase !== "Running") reasons.push(`podPhase=${podPhase}`);
    if (restartCount > 0) reasons.push(`restartCount=${restartCount}`);
    if (httpStatus < 200 || httpStatus >= 300) reasons.push(`httpStatus=${httpStatus}`);
    if (probeLatencyMs > this.maxProbeLatencyMs) reasons.push(`probeLatencyMs=${probeLatencyMs}`);
    if (typeof errorRate === "number" && errorRate >= this.maxErrorRate) {
      reasons.push(`errorRate=${errorRate}`);
    }
    return { healthy: reasons.length === 0, reasons };
  }

  verifyRelease({
    release,
    checks,
    autoHealEnabled = true,
    correlationId = crypto.randomUUID(),
    nowMs = Date.now(),
  }) {
    const nowIso = new Date(nowMs).toISOString();
    const result = this.evaluateChecks(checks);

    if (result.healthy) {
      this.releaseLedger.markStatus(release.id, "HEALTHY");
      return {
        healthy: true,
        circuitBreakerTripped: false,
        eventsOut: [
          {
            id: crypto.randomUUID(),
            type: "release.healthy",
            version: "1.0",
            occurred_at: nowIso,
            correlation_id: correlationId,
            project_id: release.project_id,
            org_id: release.org_id,
            data: { release_id: release.id, revision: release.revision, checks },
          },
        ],
      };
    }

    this.releaseLedger.markStatus(release.id, "UNHEALTHY");
    const reasonText = result.reasons.join(", ");
    const eventsOut = [
      {
        id: crypto.randomUUID(),
        type: "release.unhealthy",
        version: "1.0",
        occurred_at: nowIso,
        correlation_id: correlationId,
        project_id: release.project_id,
        org_id: release.org_id,
        data: {
          release_id: release.id,
          revision: release.revision,
          reason: reasonText,
          checks,
        },
      },
    ];

    if (!autoHealEnabled) {
      return { healthy: false, rollbackSkipped: "auto_heal_paused", circuitBreakerTripped: false, eventsOut };
    }

    // Guardrail 1: max 1 automatic rollback per release
    if (this.rolledBackReleaseIds.has(release.id)) {
      return { healthy: false, rollbackSkipped: "already_rolled_back", circuitBreakerTripped: false, eventsOut };
    }

    // Guardrail 2: circuit breaker (max N rollbacks per window)
    const history = (this.rollbackHistory.get(release.project_id) || []).filter(
      (ts) => nowMs - ts <= this.windowMs
    );
    if (history.length >= this.maxRollbacksPerWindow) {
      this.rollbackHistory.set(release.project_id, history);
      return { healthy: false, rollbackSkipped: "circuit_breaker_tripped", circuitBreakerTripped: true, eventsOut };
    }

    // Guardrail 3: never roll back to an unhealthy release
    const target = this.releaseLedger.getLastKnownGood(release.project_id, release.revision);
    if (!target) {
      return { healthy: false, rollbackSkipped: "no_healthy_release", circuitBreakerTripped: false, eventsOut };
    }

    this.rolledBackReleaseIds.add(release.id);
    history.push(nowMs);
    this.rollbackHistory.set(release.project_id, history);
    this.releaseLedger.markStatus(release.id, "ROLLED_BACK");

    eventsOut.push({
      id: crypto.randomUUID(),
      type: "rollback.requested",
      version: "1.0",
      occurred_at: nowIso,
      correlation_id: correlationId,
      project_id: release.project_id,
      org_id: release.org_id,
      data: {
        from_revision: release.revision,
        to_revision: target.revision,
        target_manifest_yaml: target.manifest_yaml,
        reason: reasonText,
        source: "auto",
      },
    });

    return {
      healthy: false,
      circuitBreakerTripped: false,
      rollbackTarget: target,
      eventsOut,
    };
  }
}
