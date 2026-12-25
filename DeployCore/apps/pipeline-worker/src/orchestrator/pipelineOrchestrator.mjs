/**
 * D1 — Pipeline Orchestrator (Wave 4)
 * Durable state machine carrying one deployment from `repo.push.received`
 * to `SUCCEEDED`, `FAILED`, `ROLLED_BACK`, or `SUPERSEDED`.
 * Enforces one active mutating run per project (SRS FR4.1 & FR4.3).
 */
import crypto from "node:crypto";

export const STATES = Object.freeze({
  QUEUED: "QUEUED",
  DETECTING: "DETECTING",
  BUILDING: "BUILDING",
  RENDERING: "RENDERING",
  DEPLOYING: "DEPLOYING",
  VERIFYING: "VERIFYING",
  SUCCEEDED: "SUCCEEDED",
  FAILED: "FAILED",
  ROLLED_BACK: "ROLLED_BACK",
  SUPERSEDED: "SUPERSEDED",
});

const TERMINAL_STATES = new Set([
  STATES.SUCCEEDED,
  STATES.FAILED,
  STATES.ROLLED_BACK,
  STATES.SUPERSEDED,
]);

const SUPERSEDABLE_STATES = new Set([STATES.QUEUED, STATES.BUILDING]);

const VALID_TRANSITIONS = Object.freeze({
  [STATES.QUEUED]: new Set([STATES.DETECTING, STATES.SUPERSEDED, STATES.FAILED]),
  [STATES.DETECTING]: new Set([STATES.BUILDING, STATES.FAILED, STATES.SUPERSEDED]),
  [STATES.BUILDING]: new Set([STATES.RENDERING, STATES.FAILED, STATES.SUPERSEDED]),
  [STATES.RENDERING]: new Set([STATES.DEPLOYING, STATES.FAILED]),
  [STATES.DEPLOYING]: new Set([STATES.VERIFYING, STATES.FAILED]),
  [STATES.VERIFYING]: new Set([STATES.SUCCEEDED, STATES.ROLLED_BACK, STATES.FAILED]),
  [STATES.SUCCEEDED]: new Set(),
  [STATES.FAILED]: new Set(),
  [STATES.ROLLED_BACK]: new Set(),
  [STATES.SUPERSEDED]: new Set(),
});

export class PipelineOrchestrator {
  constructor() {
    this.runs = [];
    this.seenDeliveryIds = new Set();
  }

  /**
   * Starts a pipeline run from a `repo.push.received` event (idempotent on delivery_id).
   */
  handlePushEvent(event) {
    const deliveryId = event?.data?.delivery_id;
    if (deliveryId && this.seenDeliveryIds.has(deliveryId)) {
      return { duplicate: true, run: null, superseded: null, queuedBehind: null };
    }
    if (deliveryId) {
      this.seenDeliveryIds.add(deliveryId);
    }

    const projectId = event.project_id;
    const active = this.runs.find(
      (r) => r.project_id === projectId && !TERMINAL_STATES.has(r.status)
    );

    let superseded = null;
    let queuedBehind = null;
    if (active) {
      if (SUPERSEDABLE_STATES.has(active.status)) {
        this.transition(active.id, STATES.SUPERSEDED, "Superseded by newer push");
        superseded = active.id;
      } else {
        queuedBehind = active.id;
      }
    }

    const now = event.occurred_at || new Date().toISOString();
    const run = {
      id: crypto.randomUUID(),
      project_id: projectId,
      org_id: event.org_id,
      correlation_id: event.correlation_id || crypto.randomUUID(),
      commit_sha: event.data?.commit_sha || "",
      branch: event.data?.branch || "main",
      status: STATES.QUEUED,
      queued_behind: queuedBehind,
      reason: null,
      history: [{ state: STATES.QUEUED, at: now }],
      started_at: now,
      completed_at: null,
    };
    this.runs.push(run);
    return { duplicate: false, run: { ...run }, superseded, queuedBehind };
  }

  transition(runId, nextState, reason = null) {
    const run = this.runs.find((r) => r.id === runId);
    if (!run) {
      throw new Error(`Pipeline run not found: ${runId}`);
    }
    const allowed = VALID_TRANSITIONS[run.status];
    if (!allowed || !allowed.has(nextState)) {
      throw new Error(`Invalid transition: ${run.status} -> ${nextState}`);
    }
    const now = new Date().toISOString();
    run.status = nextState;
    run.reason = reason;
    run.history.push({ state: nextState, at: now, ...(reason ? { reason } : {}) });
    if (TERMINAL_STATES.has(nextState)) {
      run.completed_at = now;
    }
    return { ...run };
  }

  cancel(runId, reason = "Cancelled by user") {
    const run = this.runs.find((r) => r.id === runId);
    if (!run) {
      throw new Error(`Pipeline run not found: ${runId}`);
    }
    if (TERMINAL_STATES.has(run.status)) {
      throw new Error(`Cannot cancel terminal run in state ${run.status}`);
    }
    return this.transition(runId, STATES.FAILED, reason);
  }

  listByProject(projectId) {
    return this.runs.filter((r) => r.project_id === projectId).map((r) => ({ ...r }));
  }
}
