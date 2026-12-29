# External Sample Applications (`server-monitor-sdk` Integration)

These three standalone sample applications demonstrate how external **Django**, **Flask**, and **FastAPI** services connect to the **AI-Powered Predictive Auto-Scaling System** using `server-monitor-sdk`.

---

## 1. Prerequisites & SDK Installation

1. Install the custom SDK in editable mode from the repository root:
   ```powershell
   pip install -e ./server-monitor-sdk
   pip install -r ./sample-apps/requirements.txt
   ```
2. Register your application on the platform dashboard (`/applications/new`) or via `POST /api/v1/applications/`:
   - Copy the generated **Application ID (`app_id` UUID)**.
   - Copy the one-time **API Key (`api_key`)**.

---

## 2. Configure Each Sample Application

Copy `.env.example` to `.env` inside the sample app folder you want to run and set:
```env
MONITOR_APP_ID=<your-application-uuid>
MONITOR_API_KEY=<your-one-time-api-key>
MONITOR_API_URL=http://localhost:8000
MONITOR_INTERVAL_SECONDS=15
MONITOR_METRIC_SCOPE=APPLICATION
MONITOR_ENABLED=True
```

### Django (`sample-apps/django-sample/`)
- Defines `SERVER_MONITOR_CONFIG` in `sample_project/settings.py`.
- Adds `"server_monitor.middleware.DjangoMonitorMiddleware"` to `MIDDLEWARE`.
- Run: `python sample-apps/django-sample/manage.py runserver 8001`

### Flask (`sample-apps/flask-sample/`)
- Builds `MonitorConfig` from `.env` and calls `init_flask_monitoring(app, config)`.
- Stops the worker safely in a `finally` block (`client.stop()`).
- Run: `python sample-apps/flask-sample/app.py` (port `5001`)

### FastAPI (`sample-apps/fastapi-sample/`)
- Builds `MonitorConfig` from `.env` and calls `register_fastapi_monitoring(app, config)`.
- Uses FastAPI `startup` / `shutdown` events to start and stop the worker cleanly.
- Run: `uvicorn app:app --app-dir sample-apps/fastapi-sample --port 8002`

### Direct REST API Integration (JavaScript — Node.js & Express.js)
For JavaScript services, applications post directly to `POST /api/v1/monitoring/metrics/` with `X-Application-ID` and `X-API-Key` headers:
- **Node.js & Express.js** (`sample-apps/nodejs-sample/`): `node:os` + native `fetch` + Express.js (`npm install`, `npm start` or `npm run server`, `npm test`)

---

## 3. End-to-End Metric Flow

```text
External App (Django / Flask / FastAPI)
  -> server-monitor-sdk (ServerMonitorClient)
  -> MetricCollector (psutil CPU & RAM)
  -> HttpTransport (POST /api/v1/monitoring/metrics/ with X-Application-ID & X-API-Key)
  -> Main Django Monitoring API
  -> ApplicationApiKeyAuthentication (SHA-256 + hmac.compare_digest)
  -> MetricIngestSerializer validation
  -> PostgreSQL (ApplicationMetric)
```

---

## 4. Troubleshooting

- **401 Unauthorized**: Verify `MONITOR_APP_ID` and `MONITOR_API_KEY` in `.env` and ensure the application is **ACTIVE** in the dashboard.
- **Connection refused**: Ensure the main Django backend is running on `MONITOR_API_URL`.
- **No metrics visible**: Check that `MONITOR_ENABLED=True` and wait one `MONITOR_INTERVAL_SECONDS` cycle.
