# AI-Powered Predictive Auto-Scaling System

A production-oriented system that monitors host and container resource utilization via Prometheus, predicts future CPU and RAM demand using Machine Learning, detects anomalies, and automatically scales Docker Swarm services before resource overload occurs.

---

## Key Architectural Principles

1. **Docker Socket Isolation**: The Django API container never mounts `/var/run/docker.sock`. Only a dedicated `celery_scaling_worker` (listening on an isolated `scaling` queue) accesses the Docker socket, validating service names against registered applications and enforcing `min_replicas` / `max_replicas` bounds.
2. **Host vs. Container Metrics Separation**:
   - **Host-level metrics** (`metric_scope="host"`) are collected via **Node Exporter** (`node_cpu_seconds_total`, `node_memory_*`, `node_network_*`).
   - **Container-level metrics** (`metric_scope="container"`) are collected via **cAdvisor** (`container_cpu_usage_seconds_total`, `container_memory_working_set_bytes`, `container_network_*`).
   - **Application Mapping**: cAdvisor container metrics map to registered `ManagedApplication` records via the Docker Swarm label `container_label_com_docker_swarm_service_name` (or `container_label_com_docker_compose_service` in local Compose testing).
3. **ML Forecasting & Cold-Start Fallback**: Models are trained on historical metrics (augmented with realistic workload simulation for testing) using chronological train/validation splits and evaluated with **MAE** and **RMSE**. When insufficient history exists, the scaling engine falls back to rule-based thresholds.
4. **Anti-Thrashing Auto-Scaling**: Combines cooldown periods, hysteresis (separate scale-up/scale-down thresholds), consecutive breach checks, hard min/max replica bounds, and full audit logging.
5. **Environment Separation**: Local infrastructure runs via Docker Compose (compatible with Windows Docker Desktop / WSL2 and Linux), while Docker Swarm auto-scaling targets a Linux environment with separate dev/prod settings.

---

## Phase 1: Local Infrastructure Setup

### Prerequisites
- Git
- Docker & Docker Compose v2+

### Quick Start
1. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
2. Validate the Compose configuration:
   ```bash
   docker compose config
   ```
3. Start the Phase 1 infrastructure stack:
   ```bash
   docker compose up -d
   ```
4. Verify endpoints:
   - **Prometheus**: http://localhost:9090 (check **Status $\rightarrow$ Targets**)
   - **cAdvisor**: http://localhost:8080
   - **Node Exporter**: http://localhost:9100/metrics
   - **PostgreSQL**: `localhost:5432`
   - **Redis**: `localhost:6379`

---

## Project Structure

- `backend/` — Modular Django + DRF + Celery + ML engine (upcoming phases)
- `frontend/` — React + Vite + Tailwind + TanStack Query + Recharts dashboard (upcoming phases)
- `monitoring/prometheus/` — Prometheus scrape configurations
- `nginx/` — Reverse proxy configuration (upcoming phases)
- `scripts/` — Swarm & load-testing helper scripts (upcoming phases)
