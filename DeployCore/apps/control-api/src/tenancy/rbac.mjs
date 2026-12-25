/**
 * C3 — Tenancy & RBAC (Wave 2)
 * Enforces Owner / Maintainer / Viewer permissions and strict org isolation.
 */

export const ROLES = Object.freeze({
  OWNER: "Owner",
  MAINTAINER: "Maintainer",
  VIEWER: "Viewer",
});

const ROLE_PERMISSIONS = Object.freeze({
  [ROLES.OWNER]: new Set([
    "org:manage",
    "members:manage",
    "project:read",
    "project:write",
    "project:delete",
    "secrets:read_names",
    "secrets:write",
    "pipeline:read",
    "pipeline:trigger",
    "pipeline:cancel",
    "rollback:manual",
    "autoheal:toggle",
    "telemetry:read",
    "incidents:read",
    "audit:read",
  ]),
  [ROLES.MAINTAINER]: new Set([
    "project:read",
    "project:write",
    "secrets:read_names",
    "pipeline:read",
    "pipeline:trigger",
    "pipeline:cancel",
    "telemetry:read",
    "incidents:read",
  ]),
  [ROLES.VIEWER]: new Set([
    "project:read",
    "pipeline:read",
    "telemetry:read",
    "incidents:read",
  ]),
});

/**
 * Checks whether a user JWT/context is allowed to perform `permission` on `targetOrgId`.
 */
export function isAuthorized({ userOrgId, targetOrgId, role, permission }) {
  if (!userOrgId || !targetOrgId || userOrgId !== targetOrgId) {
    return false;
  }
  const perms = ROLE_PERMISSIONS[role];
  if (!perms) {
    return false;
  }
  return perms.has(permission);
}

export function assertAuthorized(ctx) {
  if (!isAuthorized(ctx)) {
    const err = new Error(
      `Forbidden: role '${ctx?.role}' cannot perform '${ctx?.permission}' on org '${ctx?.targetOrgId}'`
    );
    err.status = 403;
    throw err;
  }
}
