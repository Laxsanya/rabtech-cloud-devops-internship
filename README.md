# Task 2 — Multi-Stage Docker Containerization

This folder contains a small Flask API and PostgreSQL service configured with Docker Compose.

## Included
- Multi-stage Dockerfile: dependency-wheel builder and slim runtime stage
- Non-root application user
- Docker Compose services for the API and PostgreSQL
- Health checks, read-only application filesystem, temporary `/tmp`, and `no-new-privileges`

## Run and verify locally
1. Install Docker with the Compose plugin.
2. Open a terminal in this folder.
3. Run `docker compose up --build -d`.
4. Check services with `docker compose ps`.
5. Test the API with `curl http://localhost:8000/health`.
6. Check the built image size with `docker image ls sample-two-tier-api:1.0`.
7. Capture genuine build output with `docker compose build 2>&1 | tee build.log`.

The actual build log and measured image size must be generated on a machine with Docker. They are not included as fabricated evidence. Confirm whether the final image is below the requested 150 MB target after building.
