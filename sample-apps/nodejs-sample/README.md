# Node.js & Express.js Monitoring Integration

Collects host CPU & RAM metrics via `node:os` and sends them directly to `POST /api/v1/monitoring/metrics/` using native `fetch` with `X-Application-ID` and `X-API-Key` headers.

## Setup
```bash
npm install
export MONITOR_APP_ID="<your-app-uuid>"
export MONITOR_API_KEY="<your-api-key>"
export MONITOR_API_URL="http://localhost:8000"
```

## Run Standalone Reporter
```bash
npm start
```

## Run Express.js Sample Server (Port 3001)
```bash
npm run server
```

## Run Tests (Mocked HTTP)
```bash
npm test
```
