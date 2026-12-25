/**
 * A1 — Incident Service (Wave 2)
 * Correlates related failure signals (alert.fired, build.failed, deployment.failed,
 * release.unhealthy) within a project time window into a single incident record
 * to prevent alert storms, then emits `incident.opened` + `diagnosis.requested`.
 */
import crypto from "node:crypto";

const CORRELATABLE_EVENTS = new Set([
  "alert.fired",
  "build.failed",
  "deployment.failed",
  "release.unhealthy",
]);

export class IncidentService {
  constructor({ correlationWindowMs = 5 * 60 * 1000 } = {}) {
    this.correlationWindowMs = correlationWindowMs;
    this.incidents = [];
  }

  /**
   * Processes a domain event. Returns { incident, eventsOut }.
   */
  ingest(event) {
    if (!CORRELATABLE_EVENTS.has(event?.type)) {
      return { incident: null, eventsOut: [] };
    }

    const eventTime = Date.parse(event.occurred_at || new Date().toISOString());
    const existing = this.incidents.find(
      (inc) =>
        inc.project_id === event.project_id &&
        inc.status === "OPEN" &&
        eventTime - Date.parse(inc.last_seen_at) <= this.correlationWindowMs
    );

    if (existing) {
      existing.signals.push({ type: event.type, event_id: event.id, at: event.occurred_at });
      existing.last_seen_at = event.occurred_at || new Date().toISOString();
      return { incident: { ...existing }, eventsOut: [] };
    }

    const now = event.occurred_at || new Date().toISOString();
    const incident = {
      id: crypto.randomUUID(),
      project_id: event.project_id,
      org_id: event.org_id,
      release_id: event.data?.release_id || null,
      severity: event.data?.severity || "critical",
      trigger_source: event.type,
      summary: event.data?.summary || event.data?.reason || `Failure detected (${event.type})`,
      status: "OPEN",
      opened_at: now,
      last_seen_at: now,
      signals: [{ type: event.type, event_id: event.id, at: now }],
    };
    this.incidents.push(incident);

    const eventsOut = [
      {
        id: crypto.randomUUID(),
        type: "incident.opened",
        version: "1.0",
        occurred_at: now,
        correlation_id: event.correlation_id,
        project_id: event.project_id,
        org_id: event.org_id,
        data: {
          incident_id: incident.id,
          severity: incident.severity,
          trigger_source: incident.trigger_source,
          summary: incident.summary,
        },
      },
      {
        id: crypto.randomUUID(),
        type: "diagnosis.requested",
        version: "1.0",
        occurred_at: now,
        correlation_id: event.correlation_id,
        project_id: event.project_id,
        org_id: event.org_id,
        data: {
          incident_id: incident.id,
          release_id: incident.release_id,
          window_start: new Date(eventTime - 5 * 60 * 1000).toISOString(),
          window_end: now,
        },
      },
    ];

    return { incident: { ...incident }, eventsOut };
  }
}
