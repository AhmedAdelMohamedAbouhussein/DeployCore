/**
 * D6 — Cluster Agent Applier (Wave 2)
 * Consumes `deployment.requested` and `rollback.requested` events over an outbound
 * NATS connection (cluster API is NEVER exposed publicly).
 * Uses an injectable K8s client so unit tests run without a live cluster.
 */
import crypto from "node:crypto";

export class ClusterAgentApplier {
  constructor({ k8sClient }) {
    if (!k8sClient || typeof k8sClient.applyManifests !== "function") {
      throw new Error("k8sClient with applyManifests() is required");
    }
    this.k8sClient = k8sClient;
  }

  async handleDeploymentRequested(event) {
    const { project_id, org_id, correlation_id, data } = event;
    const now = () => new Date().toISOString();

    try {
      await this.k8sClient.applyManifests({
        namespace: data.namespace,
        manifestYaml: data.manifest_yaml,
      });
      return {
        id: crypto.randomUUID(),
        type: "deployment.applied",
        version: "1.0",
        occurred_at: now(),
        correlation_id,
        project_id,
        org_id,
        data: {
          pipeline_run_id: data.pipeline_run_id,
          revision: data.revision,
          namespace: data.namespace,
          image_digest: data.image_digest || "",
        },
      };
    } catch (err) {
      return {
        id: crypto.randomUUID(),
        type: "deployment.failed",
        version: "1.0",
        occurred_at: now(),
        correlation_id,
        project_id,
        org_id,
        data: {
          pipeline_run_id: data.pipeline_run_id,
          revision: data.revision,
          reason: err.message,
        },
      };
    }
  }

  async handleRollbackRequested(event) {
    const start = Date.now();
    const { project_id, org_id, correlation_id, data } = event;
    try {
      await this.k8sClient.applyManifests({
        namespace: data.namespace,
        manifestYaml: data.target_manifest_yaml,
      });
      return {
        id: crypto.randomUUID(),
        type: "rollback.completed",
        version: "1.0",
        occurred_at: new Date().toISOString(),
        correlation_id,
        project_id,
        org_id,
        data: {
          from_revision: data.from_revision,
          to_revision: data.to_revision,
          duration_ms: Date.now() - start,
        },
      };
    } catch (err) {
      return {
        id: crypto.randomUUID(),
        type: "rollback.failed",
        version: "1.0",
        occurred_at: new Date().toISOString(),
        correlation_id,
        project_id,
        org_id,
        data: {
          from_revision: data.from_revision,
          to_revision: data.to_revision,
          reason: err.message,
        },
      };
    }
  }
}
