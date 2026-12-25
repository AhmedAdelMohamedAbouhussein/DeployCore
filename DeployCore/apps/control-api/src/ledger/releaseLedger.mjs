/**
 * D7 — Release Ledger (Wave 2)
 * Immutable in-memory ledger contract implementation (maps to PostgreSQL `releases` schema).
 * Guarantees getLastKnownGood() NEVER returns an unhealthy or rolled-back release.
 */
import crypto from "node:crypto";

export class ReleaseLedger {
  constructor() {
    this.releases = [];
    this.nextRevByProject = new Map();
  }

  record({ projectId, orgId, imageUri, imageDigest, manifestYaml, commitSha }) {
    const rev = (this.nextRevByProject.get(projectId) || 0) + 1;
    this.nextRevByProject.set(projectId, rev);

    const entry = {
      id: crypto.randomUUID(),
      project_id: projectId,
      org_id: orgId,
      revision: rev,
      image_uri: imageUri,
      image_digest: imageDigest || "",
      manifest_yaml: manifestYaml,
      commit_sha: commitSha || "",
      health_status: "PENDING",
      created_at: new Date().toISOString(),
    };
    this.releases.push(entry);
    return { ...entry };
  }

  markStatus(releaseId, status) {
    const allowed = new Set(["PENDING", "HEALTHY", "UNHEALTHY", "ROLLED_BACK"]);
    if (!allowed.has(status)) {
      throw new Error(`Invalid health status: ${status}`);
    }
    const found = this.releases.find((r) => r.id === releaseId);
    if (!found) {
      throw new Error(`Release not found: ${releaseId}`);
    }
    found.health_status = status;
    return { ...found };
  }

  getLastKnownGood(projectId, excludeRevision = null) {
    const candidates = this.releases
      .filter(
        (r) =>
          r.project_id === projectId &&
          r.health_status === "HEALTHY" &&
          (excludeRevision === null || r.revision !== excludeRevision)
      )
      .sort((a, b) => b.revision - a.revision);
    return candidates[0] ? { ...candidates[0] } : null;
  }

  listByProject(projectId) {
    return this.releases
      .filter((r) => r.project_id === projectId)
      .sort((a, b) => b.revision - a.revision)
      .map((r) => ({ ...r }));
  }
}
