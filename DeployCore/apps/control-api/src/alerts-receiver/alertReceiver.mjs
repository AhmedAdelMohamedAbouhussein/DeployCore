/**
 * O3 — Alertmanager Webhook Receiver (Wave 2)
 * Translates incoming Alertmanager payloads into deduplicated DeployCore
 * `alert.fired` / `alert.resolved` events.
 */
import crypto from "node:crypto";

export class AlertReceiver {
  constructor() {
    this.activeFingerprints = new Set();
  }

  receive(payload, serviceToken, expectedToken) {
    if (!expectedToken || serviceToken !== expectedToken) {
      const err = new Error("Unauthorized alert webhook caller");
      err.status = 401;
      throw err;
    }

    const alerts = Array.isArray(payload?.alerts) ? payload.alerts : [];
    const events = [];

    for (const alert of alerts) {
      const labels = alert.labels || {};
      const fp = alert.fingerprint || `${labels.alertname}:${labels.project}:${labels.release}`;
      const status = alert.status || "firing";

      if (status === "firing") {
        if (this.activeFingerprints.has(fp)) {
          continue; // deduplicate repeated firing notifications
        }
        this.activeFingerprints.add(fp);
        events.push({
          id: crypto.randomUUID(),
          type: "alert.fired",
          version: "1.0",
          occurred_at: new Date().toISOString(),
          correlation_id: crypto.randomUUID(),
          project_id: labels.project || null,
          org_id: labels.org || "",
          data: {
            alert_name: labels.alertname || "UnknownAlert",
            severity: labels.severity || "critical",
            release_id: labels.release || null,
            summary: alert.annotations?.summary || "",
            labels,
          },
        });
      } else if (status === "resolved") {
        this.activeFingerprints.delete(fp);
        events.push({
          id: crypto.randomUUID(),
          type: "alert.resolved",
          version: "1.0",
          occurred_at: new Date().toISOString(),
          correlation_id: crypto.randomUUID(),
          project_id: labels.project || null,
          org_id: labels.org || "",
          data: {
            alert_name: labels.alertname || "UnknownAlert",
            release_id: labels.release || null,
            resolved_at: new Date().toISOString(),
          },
        });
      }
    }

    return events;
  }
}
