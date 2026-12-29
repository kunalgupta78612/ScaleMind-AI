import assert from "node:assert/strict";
import test from "node:test";
import { collectMetrics, loadConfig, sendMetrics, sendTrafficMetrics, TrafficAggregator } from "./monitor.mjs";
import { createExpressApp } from "./server.mjs";

const VALID_ENV = {
  MONITOR_APP_ID: "44444444-4444-4444-4444-444444444444",
  MONITOR_API_KEY: "sm_node1234.secret_value",
  MONITOR_API_URL: "http://localhost:8000/",
  MONITOR_TIMEOUT_MS: "2000",
  MONITOR_METRIC_SCOPE: "HOST",
};

test("loadConfig validates env vars and builds ingestUrl", () => {
  const cfg = loadConfig(VALID_ENV);
  assert.equal(cfg.applicationId, VALID_ENV.MONITOR_APP_ID);
  assert.equal(cfg.ingestUrl, "http://localhost:8000/api/v1/monitoring/metrics/");
  assert.equal(cfg.metricScope, "HOST");

  assert.throws(() => loadConfig({ ...VALID_ENV, MONITOR_APP_ID: "bad-uuid" }));
  assert.throws(() => loadConfig({ ...VALID_ENV, MONITOR_API_KEY: "" }));
});

test("collectMetrics returns MetricIngestSerializer-compatible payload", async () => {
  const payload = await collectMetrics("HOST", 20);
  assert.equal(payload.metric_scope, "HOST");
  assert.ok(payload.cpu_percent >= 0 && payload.cpu_percent <= 100);
  assert.ok(payload.ram_percent >= 0 && payload.ram_percent <= 100);
  assert.ok(payload.ram_total_mb > 0);
  assert.ok(payload.ram_used_mb >= 0);
  assert.ok(payload.ram_available_mb >= 0);
  assert.ok(Date.parse(payload.timestamp));
});

test("sendMetrics sends required headers and handles success, 401, timeout, and network error", async () => {
  const cfg = loadConfig(VALID_ENV);
  const payload = await collectMetrics("HOST", 10);

  let capturedUrl = "";
  let capturedOpts = null;
  const okFetch = async (url, opts) => {
    capturedUrl = url;
    capturedOpts = opts;
    return { ok: true, status: 201 };
  };

  const okRes = await sendMetrics(cfg, payload, okFetch);
  assert.equal(okRes.success, true);
  assert.equal(okRes.statusCode, 201);
  assert.equal(capturedUrl, "http://localhost:8000/api/v1/monitoring/metrics/");
  assert.equal(capturedOpts.headers["X-Application-ID"], VALID_ENV.MONITOR_APP_ID);
  assert.equal(capturedOpts.headers["X-API-Key"], VALID_ENV.MONITOR_API_KEY);

  const authFailRes = await sendMetrics(cfg, payload, async () => ({ ok: false, status: 401 }));
  assert.equal(authFailRes.success, false);
  assert.equal(authFailRes.statusCode, 401);
  

  const timeoutFetch = async () => {
    const err = new Error("aborted");
    err.name = "AbortError";
    throw err;
  };
  const timeoutRes = await sendMetrics(cfg, payload, timeoutFetch);
  assert.equal(timeoutRes.success, false);
  assert.equal(timeoutRes.error, "Request timed out");

  const connRes = await sendMetrics(cfg, payload, async () => {
    throw new Error("ECONNREFUSED");
  });
  assert.equal(connRes.success, false);
  assert.equal(connRes.error, "ECONNREFUSED");
});

test("Express.js app exposes /health, /api/work, and reports metrics with mocked fetch", async () => {
  const cfg = loadConfig(VALID_ENV);
  const app = createExpressApp(cfg, {
    startReporter: false,
    fetchImpl: async () => ({ ok: true, status: 201 }),
  });

  const server = app.listen(0, "127.0.0.1");
  await new Promise((resolve) => server.once("listening", resolve));
  try {
    const { port } = server.address();
    const healthRes = await fetch(`http://127.0.0.1:${port}/health`);
    assert.equal(healthRes.status, 200);
    const healthJson = await healthRes.json();
    assert.equal(healthJson.service, "nodejs-express-sample");

    const workRes = await fetch(`http://127.0.0.1:${port}/api/work`);
    assert.equal(workRes.status, 200);

    const errRes = await fetch(`http://127.0.0.1:${port}/api/error-demo`);
    assert.equal(errRes.status, 400);

    const reportRes = await app.reportOnce();
    assert.equal(reportRes.success, true);
    assert.equal(reportRes.statusCode, 201);
    assert.equal(reportRes.traffic.success, true);
  } finally {
    app.stopMonitoring();
    server.close();
  }
});

test("TrafficAggregator classifies status codes, calculates latency, and skips /health", () => {
  const agg = new TrafficAggregator();
  assert.equal(agg.recordRequest("GET", "/health", 200, 1.2), false);
  assert.equal(agg.recordRequest("GET", "/api/work", 200, 10), true);
  assert.equal(agg.recordRequest("GET", "/api/work", 404, 30), true);
  assert.equal(agg.recordRequest("POST", "/api/work", 500, 50), true);

  const buckets = agg.flush();
  assert.equal(buckets.length, 2);
  const getBucket = buckets.find((b) => b.http_method === "GET");
  assert.equal(getBucket.total_requests, 2);
  assert.equal(getBucket.success_2xx, 1);
  assert.equal(getBucket.error_4xx, 1);
  assert.equal(getBucket.avg_response_time_ms, 20);
  assert.equal(getBucket.min_response_time_ms, 10);
  assert.equal(getBucket.max_response_time_ms, 30);
  assert.equal(agg.flush().length, 0);
});
