# DeployCore Event Catalog (`v0.1`)

All asynchronous workflows run over **NATS JetStream** using the common envelope defined in [`envelope.schema.json`](./envelope.schema.json).

## Common Envelope
```json
{
  "id": "uuid",
  "type": "repo.push.received",
  "version": "1.0",
  "occurred_at": "2026-12-25T19:00:00Z",
  "correlation_id": "uuid",
  "project_id": "uuid | null",
  "org_id": "uuid",
  "data": {}
}
```

## Streams
| Stream | Subjects | Retention | Notes |
|---|---|---|---|
| `DEPLOYCORE_REPO` | `repo.>`, `workflow.>` | Limits (7d) | GitHub webhooks & CI status |
| `DEPLOYCORE_PIPELINE` | `pipeline.>`, `build.>`, `deployment.>`, `release.>`, `rollback.>` | Limits (14d) | Delivery lifecycle |
| `DEPLOYCORE_PLATFORM` | `project.>` | Limits (30d) | Project lifecycle events |
| `DEPLOYCORE_OBS` | `alert.>`, `incident.>`, `diagnosis.>` | Limits (14d) | Alerting, incidents & AI |

## Event Definitions
| Event (`type`) | Producer | Consumers | Key `data` fields |
|---|---|---|---|
| `repo.push.received` | C5 | D1, C7 | `repository`, `branch`, `commit_sha`, `delivery_id`, `pusher` |
| `workflow.completed` | C5 | D3 | `workflow_run_id`, `repository`, `commit_sha`, `conclusion`, `image_digest`, `log_url` |
| `pipeline.requested` | C4 | D1 | `trigger` (`manual` \| `rollback`), `target_revision`, `commit_sha`, `requested_by` |
| `build.started` | D3 | D1, C8, C7 | `pipeline_run_id`, `workflow_run_id`, `commit_sha` |
| `build.succeeded` | D3 | D1, C8, C7 | `pipeline_run_id`, `image_uri`, `image_digest`, `log_url` |
| `build.failed` | D3 | D1, C8, A1, C7 | `pipeline_run_id`, `reason`, `log_url` |
| `deployment.requested` | D1 | D6, C7 | `pipeline_run_id`, `revision`, `image_digest`, `config_hash`, `manifest_ref` |
| `deployment.applied` | D6 | D1, D7, D8, C8, C7 | `pipeline_run_id`, `revision`, `namespace`, `image_digest` |
| `deployment.failed` | D6 | D1, D7, D8, C8, A1, C7 | `pipeline_run_id`, `revision`, `reason` |
| `release.healthy` | D8 | D7, D1, C8, C7 | `release_id`, `revision`, `checks` |
| `release.unhealthy` | D8 | D7, D1, C8, A1, C7 | `release_id`, `revision`, `reason`, `checks` |
| `rollback.requested` | D8 | D6, D7, C8, A1, C7 | `from_revision`, `to_revision`, `reason`, `source` (`auto` \| `manual`) |
| `rollback.triggered` | D8 | D6, D7, C8, A1, C7 | `from_revision`, `to_revision`, `reason`, `source` (`auto` \| `manual`) |
| `rollback.completed` | D6 | D7, D1, C8, A1, C7 | `from_revision`, `to_revision`, `duration_ms` |
| `rollback.failed` | D6 | D7, D1, C8, A1, C7 | `from_revision`, `to_revision`, `reason` |
| `alert.fired` | O3 | D8, A1, C8, C7 | `alert_name`, `severity`, `release_id`, `summary`, `labels` |
| `alert.resolved` | O3 | A1, C8, C7 | `alert_name`, `release_id`, `resolved_at` |
| `project.created` | C4 | D6, O3, O4, C7 | `name`, `repo_url`, `default_branch`, `namespace`, `settings` |
| `project.updated` | C4 | D6, O3, O4, C7 | `changed_fields`, `settings` |
| `project.deleted` | C4 | D6, O3, O4, C7 | `namespace` |
| `incident.opened` | A1 | A5, C8, C7 | `incident_id`, `severity`, `trigger_source`, `summary` |
| `diagnosis.requested` | A1 | A5 | `incident_id`, `release_id`, `window_start`, `window_end` |
| `diagnosis.completed` | A5 | A1, C8, C7 | `incident_id`, `diagnosis_id`, `summary`, `root_cause`, `confidence` |
| `diagnosis.failed` | A5 | A1, C8, C7 | `incident_id`, `reason` |

## Delivery Rules
- **Transactional Outbox:** State updates and event publications must be written in the same PostgreSQL transaction.
- **Idempotency:** Every consumer must deduplicate on envelope `id` (or domain key such as `delivery_id`).
- **Correlation:** Propagate `correlation_id` across every event in the same workflow.
