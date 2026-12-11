# Service Blueprint — Sample Two-Tier API

## 1. Scope and operating assumptions
A small JSON API with a stateless Flask/Gunicorn web tier and PostgreSQL data tier. One region, one application instance for the low tier, and a managed/replicated database plus horizontally scalable app instances at higher tiers. Public traffic reaches the API through HTTPS ingress/load balancer. Monthly cost estimates are planning envelopes, not vendor quotes.

## 2. Logical architecture

```mermaid
flowchart LR
  U[Client] -->|HTTPS request| E[DNS + TLS Ingress / Load Balancer]
  E -->|HTTP to app| W[Web/API tier: Flask + Gunicorn]
  W -->|SQL over private network| D[(PostgreSQL)]
  W -->|stdout / metrics| O[Central logs + monitoring]
  D -->|scheduled snapshots| B[Encrypted backup storage]
  CI[Git repository + CI] -->|build image| R[Container registry]
  R -->|deploy versioned image| W
```

## 3. Request path
1. Client resolves DNS and establishes HTTPS to ingress.
2. Ingress terminates TLS, applies basic request-size/rate controls, and forwards to the web tier.
3. Gunicorn accepts the request; Flask validates input and runs business logic.
4. API opens a database connection over a private network and executes parameterized SQL.
5. API returns JSON; ingress returns the response to the client.
6. Request status, duration and correlation ID are emitted to logs/metrics.

## 4. Dependency path
- Critical runtime dependency: PostgreSQL. If unavailable, database-backed endpoints return 503; readiness is degraded.
- Supporting dependencies: DNS, ingress/load balancer, container registry (deployment time), logging/metrics service.
- Registry and CI are not on the synchronous request path.
- Health endpoint checks DB connectivity; liveness should remain separate in a larger production design.

## 5. Deployment path
Developer commit → CI tests/lint → build multi-stage image → vulnerability scan → push immutable image tag to registry → deploy to staging → smoke test `/health` → production rollout → monitor SLO/error budget → rollback to previous image on failed health checks or elevated errors.

## 6. Data path
- PostgreSQL stores application records on persistent encrypted disk.
- Backups: daily automated snapshot, 7-day retention in this sample envelope; production retention must follow business/legal requirements.
- Recovery: provision database from latest valid snapshot, validate integrity, then reconnect web tier.
- No personal or regulated data is intended in this demo.

## 7. Failure paths and mitigations
| Failure | User impact | Detection | Response |
|---|---|---|---|
| PostgreSQL unavailable | DB-backed requests fail with 503 | DB health check, connection errors, availability SLI | Page on-call if sustained; restore/fail over DB; keep ingress alive |
| Web container crash | Requests return 5xx until restart/healthy replica | Container health + 5xx rate | Automatic restart; replace instance; rollback bad release |
| Slow database | Latency SLI breaches | p95 latency, DB connection/query metrics | Inspect slow queries/connections; scale DB; add indexes/cache only after evidence |
| Bad deployment | Elevated errors or latency | Canary/smoke tests, SLO burn alerts | Stop rollout and rollback to last known-good image |
| Zone/region outage | Service unavailable | Synthetic checks and provider status | Multi-zone recovery; restore in alternate zone/region according to RTO |
| Logging outage | Reduced diagnosis, service may continue | Missing telemetry heartbeat | Buffer locally where possible; restore pipeline; never block requests on logging |

## 8. SLI/SLO contract
- Availability SLI = eligible successful HTTP requests (2xx/3xx) ÷ total eligible requests. Exclude intentional 4xx client errors and health-check traffic; include 5xx and timeouts.
- Availability SLO = 99.9% per calendar month.
- Latency SLI = percentage of eligible API requests completed in ≤300 ms, measured at ingress.
- Latency SLO = 95% of eligible requests ≤300 ms per calendar month.
- Availability error budget at 99.9% = 0.1% of eligible requests, or approximately 43.8 minutes of downtime in a 30-day month if expressed as time.
- Latency budget = up to 5% of eligible requests may exceed 300 ms.

## 9. Paging and response thresholds
- Page immediately: availability below 99.0% over a rolling 5-minute window with at least 100 requests, or sustained total request failure for 2 minutes.
- Page: 5xx rate >5% for 5 minutes and at least 100 requests.
- Page: p95 latency >600 ms for 10 minutes, with meaningful traffic.
- Ticket/warning: p95 >300 ms for 30 minutes, or monthly error-budget burn >50%.
- Page on-call for fast burn: >2% of monthly availability budget consumed in 1 hour; investigate and consider release freeze.
- Avoid paging on single failures or low-volume windows; use minimum traffic thresholds.

## 10. Recovery objectives (proposed)
- RTO: 4 hours for regional recovery.
- RPO: 24 hours for daily-backup-only baseline. A production system requiring lower data loss must use point-in-time recovery and/or replication.
