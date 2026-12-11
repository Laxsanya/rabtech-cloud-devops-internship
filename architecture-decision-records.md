# Architecture Decision Records

## ADR-001 — Use a two-tier web/API and relational database architecture
**Status:** Accepted  
**Context:** The exercise needs a simple service with an explicit request path, dependency boundary and persistent data store.  
**Decision:** Use a stateless Flask/Gunicorn API tier and PostgreSQL data tier.  
**Consequences:** The web tier can be replaced/scaled independently; database availability is a critical dependency. A relational database adds operational responsibilities for backups, migrations and connection management.

## ADR-002 — Containerize with a multi-stage Python build
**Status:** Accepted  
**Context:** Build tools and wheel caches should not be shipped in the production image.  
**Decision:** Build dependency wheels in a builder stage, then install only wheels in `python:3.12-slim` runtime stage.  
**Consequences:** Smaller attack surface and image size; image still needs scanning and regular base-image updates. Actual image size must be measured on the target architecture.

## ADR-003 — Run the application as a non-root user
**Status:** Accepted  
**Context:** A compromised process should have reduced privileges.  
**Decision:** Create a system `app` user and set `USER app`; add read-only root filesystem and `no-new-privileges` in Compose.  
**Consequences:** Runtime writes must use explicit writable volumes/tmpfs. Debugging may require a separate development profile.

## ADR-004 — PostgreSQL in Compose for local integration
**Status:** Accepted  
**Context:** The application needs a reproducible local dependency.  
**Decision:** Use PostgreSQL 16 Alpine with a named persistent volume and health check; gate web startup on DB health.  
**Consequences:** Suitable for local development/demo, not a recommendation to self-host production databases without backups, patching, monitoring and failover.

## ADR-005 — Start with a 99.9% availability objective
**Status:** Proposed baseline  
**Context:** A small internal or early-stage web service needs a measurable target without assuming high-availability infrastructure.  
**Decision:** Set 99.9% monthly availability and 95% of requests ≤300 ms.  
**Consequences:** A 43.8-minute monthly availability budget at 30 days. If business impact requires stronger guarantees, add multi-zone redundancy and revisit cost envelope.
