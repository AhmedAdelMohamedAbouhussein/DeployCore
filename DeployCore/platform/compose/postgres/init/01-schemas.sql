-- DeployCore PostgreSQL multi-schema initialization
-- Architecture rule: One schema per module; no cross-schema JOINs.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Core platform (C)
CREATE SCHEMA IF NOT EXISTS identity;
CREATE SCHEMA IF NOT EXISTS tenancy;
CREATE SCHEMA IF NOT EXISTS projects;
CREATE SCHEMA IF NOT EXISTS github;
CREATE SCHEMA IF NOT EXISTS secrets;
CREATE SCHEMA IF NOT EXISTS audit;
CREATE SCHEMA IF NOT EXISTS notify;

-- Delivery (D)
CREATE SCHEMA IF NOT EXISTS pipeline;
CREATE SCHEMA IF NOT EXISTS releases;
CREATE SCHEMA IF NOT EXISTS health;

-- Observability (O)
CREATE SCHEMA IF NOT EXISTS alerts;

-- Intelligence (A)
CREATE SCHEMA IF NOT EXISTS incidents;
CREATE SCHEMA IF NOT EXISTS ai;

-- Immutable role example for audit log (FR1.3 / C7: INSERT & SELECT only)
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'audit_writer') THEN
    CREATE ROLE audit_writer NOLOGIN;
  END IF;
END
$$;

GRANT USAGE ON SCHEMA audit TO audit_writer;
ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT INSERT, SELECT ON TABLES TO audit_writer;
REVOKE UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA audit FROM audit_writer;
