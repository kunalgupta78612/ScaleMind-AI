# AI-Powered Predictive Auto-Scaling System

A web-based intelligent application monitoring and traffic prediction platform. Users can register and log in, connect multiple external applications using unique **Application IDs** and **API Keys**, monitor real-time and historical CPU, RAM, API request counts, and response times, predict future application traffic using **Machine Learning (Linear Regression)**, and receive intelligent scaling recommendations and alerts through an interactive dashboard.

---

## Version 1 & Version 2 Objectives (Current Scope)

### Version 1: Basic Server & Application Monitoring System
- User authentication and role-based authorization (`ADMIN`, `OPERATOR`, `VIEWER`) via JWT.
- External application registration with unique `Application ID` and `API Key` generation.
- Real-time and historical collection of CPU %, RAM %, API request counts, and API response times.
- Integration via our custom Python SDK (`server-monitor-sdk` for Django, Flask, FastAPI) and standardized REST APIs (for Node.js, Java, PHP, .NET).
- Basic alerts and interactive monitoring dashboard.

### Version 2: AI-Based Application Monitoring & Traffic Prediction
- Historical telemetry aggregation and preprocessing with Pandas and NumPy.
- Traffic forecasting using **Scikit-learn Linear Regression** persisted with Joblib.
- Intelligent scaling recommendation engine outputting:
  - `Increase Server Capacity`
  - `Reduce Server Capacity`
  - `Current Capacity Sufficient`
- Predictive charts (actual vs. predicted traffic) and predictive alerts in the dashboard.

> **Note:** Actual automatic server/container scaling is **not** part of Version 1 or Version 2.

---

## Technology Stack

- **Backend**: Python, Django 5.2 LTS, Django REST Framework, SimpleJWT
- **Database & Caching**: PostgreSQL, Redis
- **Machine Learning**: Scikit-learn (Linear Regression), Pandas, NumPy, Joblib
- **Monitoring**: `psutil`, Custom Python SDK (`server-monitor-sdk`), Standardized REST API
- **Frontend**: React.js, JavaScript, Vite, Bootstrap, TanStack Query, React Router, Chart.js
- **Tools & Infrastructure**: Docker Compose, Postman, Git, GitHub

---

## Final Folder Structure

```text
Ai-Auto_scaling/
├── backend/
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── dev.py
│   │   │   └── prod.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── apps/
│   │   ├── accounts/          # Custom User model, JWT auth & RBAC (reused)
│   │   ├── core/              # TimeStampedModel, permissions, pagination, errors (reused)
│   │   ├── infrastructure/    # ServerNode & ManagedApplication models/APIs (reused)
│   │   ├── applications/      # Application ID & API Key management (upcoming)
│   │   ├── monitoring/        # SDK/REST metric ingestion & history (upcoming)
│   │   ├── predictions/       # Linear Regression traffic forecasting (upcoming)
│   │   ├── recommendations/   # Capacity scaling recommendations (upcoming)
│   │   └── alerts/            # Monitoring & predictive alerts (upcoming)
│   ├── ml_models/             # Serialized .joblib ML models
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   └── src/
│       ├── api/
│       ├── auth/
│       ├── components/
│       ├── hooks/
│       ├── layouts/
│       ├── pages/
│       ├── router/
│       ├── services/
│       └── utils/
├── server-monitor-sdk/
│   ├── server_monitor/
│   │   ├── __init__.py
│   │   ├── client.py
│   │   ├── collector.py
│   │   ├── middleware.py
│   │   ├── transport.py
│   │   └── config.py
│   ├── tests/
│   ├── examples/
│   ├── setup.py
│   └── README.md
├── monitoring/prometheus/     # Future-version infrastructure (preserved)
├── nginx/                     # Reverse proxy config (future)
├── scripts/                   # Helper scripts
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Future Development Roadmap (Out of Current Scope)

- **Version 3: Advanced Automatic Server Scaling** — Automated container/server scaling execution (e.g., Docker Swarm integration using the preserved Prometheus/Swarm infrastructure).
- **Version 4: Intelligent AI Infrastructure Management** — Multi-node autonomous orchestration, anomaly-driven self-healing, and advanced forecasting models.

---

## Local Infrastructure & Backend Setup (Existing Phase 1 & 2)

### 1. Local Infrastructure (Docker Compose)
```bash
cp .env.example .env
docker compose config
docker compose up -d
```
*(When running Django on your host machine against Dockerized PostgreSQL, set `POSTGRES_HOST=localhost` in `.env`.)*

### 2. Backend Setup & Migrations
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

### 3. Existing API Endpoints (v1)

#### Authentication (`/api/v1/auth/`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register/` | Public | Register a new user (`VIEWER` role) |
| `POST` | `/api/v1/auth/login/` | Public | Obtain JWT `access` + `refresh` tokens |
| `POST` | `/api/v1/auth/token/refresh/` | Public | Refresh `access` token (rotates & blacklists old) |
| `GET` / `PATCH` | `/api/v1/auth/me/` | Authenticated | Retrieve or update current user profile |
| `POST` | `/api/v1/auth/logout/` | Authenticated | Blacklist refresh token |

#### Infrastructure (`/api/v1/infrastructure/`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET`, `POST` | `/api/v1/infrastructure/servers/` | Auth (`VIEWER` read-only) | List or register `ServerNode` |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/v1/infrastructure/servers/{id}/` | Auth (`ADMIN`/`OPERATOR` write) | Retrieve, update, or delete a `ServerNode` |
| `GET`, `POST` | `/api/v1/infrastructure/applications/` | Auth (`VIEWER` read-only) | List or register `ManagedApplication` |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/v1/infrastructure/applications/{id}/` | Auth (`ADMIN`/`OPERATOR` write) | Retrieve, update, or delete a `ManagedApplication` |
