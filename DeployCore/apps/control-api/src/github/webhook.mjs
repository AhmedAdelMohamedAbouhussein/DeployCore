/**
 * C5 — GitHub Adapter (Wave 2)
 * Verifies HMAC-SHA256 webhook signatures (constant-time), deduplicates deliveries
 * using X-GitHub-Delivery, and translates push/workflow_run webhooks into the
 * frozen DeployCore event envelope (contracts/events/envelope.schema.json).
 */
import crypto from "node:crypto";

export function verifyWebhookSignature(rawBody, signatureHeader, webhookSecret) {
  if (typeof signatureHeader !== "string" || !signatureHeader.startsWith("sha256=")) {
    return false;
  }
  if (!webhookSecret) {
    return false;
  }
  const expected =
    "sha256=" +
    crypto.createHmac("sha256", webhookSecret).update(rawBody).digest("hex");

  const a = Buffer.from(signatureHeader, "utf8");
  const b = Buffer.from(expected, "utf8");
  if (a.length !== b.length) {
    return false;
  }
  return crypto.timingSafeEqual(a, b);
}

export class GitHubWebhookHandler {
  constructor({ webhookSecret, seenDeliveries = new Set() }) {
    this.webhookSecret = webhookSecret;
    this.seenDeliveries = seenDeliveries;
  }

  /**
   * Returns { status, duplicate, event }.
   */
  handle({ rawBody, headers, projectId, orgId, correlationId }) {
    const signature = headers["x-hub-signature-256"] || headers["X-Hub-Signature-256"];
    const deliveryId = headers["x-github-delivery"] || headers["X-GitHub-Delivery"];
    const githubEvent = headers["x-github-event"] || headers["X-GitHub-Event"];

    if (!verifyWebhookSignature(rawBody, signature, this.webhookSecret)) {
      const err = new Error("Invalid GitHub webhook HMAC-SHA256 signature");
      err.status = 401;
      throw err;
    }

    if (!deliveryId) {
      const err = new Error("Missing X-GitHub-Delivery header");
      err.status = 400;
      throw err;
    }

    if (this.seenDeliveries.has(deliveryId)) {
      return { status: 200, duplicate: true, event: null };
    }
    this.seenDeliveries.add(deliveryId);

    const payload = typeof rawBody === "string" ? JSON.parse(rawBody) : JSON.parse(rawBody.toString("utf8"));
    const now = new Date().toISOString();
    const corrId = correlationId || crypto.randomUUID();

    if (githubEvent === "push") {
      const branch = String(payload.ref || "").replace(/^refs\/heads\//, "");
      return {
        status: 200,
        duplicate: false,
        event: {
          id: crypto.randomUUID(),
          type: "repo.push.received",
          version: "1.0",
          occurred_at: now,
          correlation_id: corrId,
          project_id: projectId,
          org_id: orgId,
          data: {
            repository: payload.repository?.full_name || "",
            branch,
            commit_sha: payload.after || "",
            delivery_id: deliveryId,
            pusher: payload.pusher?.name || "",
          },
        },
      };
    }

    if (githubEvent === "workflow_run" && payload.action === "completed") {
      const run = payload.workflow_run || {};
      return {
        status: 200,
        duplicate: false,
        event: {
          id: crypto.randomUUID(),
          type: "workflow.completed",
          version: "1.0",
          occurred_at: now,
          correlation_id: corrId,
          project_id: projectId,
          org_id: orgId,
          data: {
            workflow_run_id: String(run.id || ""),
            repository: payload.repository?.full_name || "",
            commit_sha: run.head_sha || "",
            conclusion: run.conclusion || "unknown",
            log_url: run.html_url || "",
          },
        },
      };
    }

    return { status: 200, duplicate: false, event: null };
  }
}
