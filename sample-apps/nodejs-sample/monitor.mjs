import os from "node:os";

const BYTES_PER_MB = 1024 * 1024;
const UUID_REGEX = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export function loadConfig(env = process.env) {
  const applicationId = (env.MONITOR_APP_ID || "").trim();
  const apiKey = (env.MONITOR_API_KEY || "").trim();
  const apiBaseUrl = (env.MONITOR_API_URL || "http://localhost:8000").trim().replace(/\/+$/, "");
  const intervalMs = Number(env.MONITOR_INTERVAL_MS || 15000);
  const timeoutMs = Number(env.MONITOR_TIMEOUT_MS || 5000);
  const metricScope = (env.MONITOR_METRIC_SCOPE || "HOST").trim().toUpperCase();

  if (!UUID_REGEX.test(applicationId)) {
    throw new Error("MONITOR_APP_ID must be a valid UUID.");
  }
  if (!apiKey) {
    throw new Error("MONITOR_API_KEY is required.");
  }
  if (!apiBaseUrl.startsWith("http://") && !apiBaseUrl.startsWith("https://")) {
    throw new Error("MONITOR_API_URL must start with http:// or https://.");
  }
  if (!["HOST", "APPLICATION"].includes(metricScope)) {
    throw new Error("MONITOR_METRIC_SCOPE must be HOST or APPLICATION.");
  }

  const ingestUrl = apiBaseUrl.endsWith("/api/v1")
    ? `${apiBaseUrl}/monitoring/metrics/`
    : `${apiBaseUrl}/api/v1/monitoring/metrics/`;

  const trafficIngestUrl = apiBaseUrl.endsWith("/api/v1")
    ? `${apiBaseUrl}/monitoring/traffic/`
    : `${apiBaseUrl}/api/v1/monitoring/traffic/`;

  return {
    applicationId,
    apiKey,
    ingestUrl,
    trafficIngestUrl,
    intervalMs: Number.isFinite(intervalMs) && intervalMs >= 1000 ? intervalMs : 15000,
    timeoutMs: Number.isFinite(timeoutMs) && timeoutMs > 0 ? timeoutMs : 5000,
    metricScope,
  };
}

export class TrafficAggregator {
  constructor(excludedPaths = ["/health", "/health/", "/metrics"]) {
    this.excludedPaths = new Set(excludedPaths);
    this.buckets = new Map();
  }

  recordRequest(method, path, statusCode, durationMs) {
    const cleanPath = (String(path || "/").split("?")[0] || "/").slice(0, 255);
    if (this.excludedPaths.has(cleanPath)) return false;

    const cleanMethod = String(method || "GET").trim().toUpperCase().slice(0, 10);
    const latency = Math.max(Number(durationMs) || 0, 0);
    const code = Number(statusCode) || 200;
    const key = `${cleanMethod}::${cleanPath}`;

    let bucket = this.buckets.get(key);
    if (!bucket) {
      bucket = {
        http_method: cleanMethod,
        endpoint: cleanPath,
        total_requests: 0,
        success_2xx: 0,
        error_4xx: 0,
        error_5xx: 0,
        sum_ms: 0,
        min_ms: latency,
        max_ms: latency,
      };
      this.buckets.set(key, bucket);
    }

    bucket.total_requests += 1;
    if (code >= 200 && code < 300) bucket.success_2xx += 1;
    else if (code >= 400 && code < 500) bucket.error_4xx += 1;
    else if (code >= 500 && code < 600) bucket.error_5xx += 1;

    bucket.sum_ms += latency;
    if (latency < bucket.min_ms) bucket.min_ms = latency;
    if (latency > bucket.max_ms) bucket.max_ms = latency;
    return true;
  }

  flush() {
    if (this.buckets.size === 0) return [];
    const nowIso = new Date().toISOString();
    const results = [];
    for (const b of this.buckets.values()) {
      const avgMs = b.total_requests > 0 ? b.sum_ms / b.total_requests : 0;
      results.push({
        http_method: b.http_method,
        endpoint: b.endpoint,
        total_requests: b.total_requests,
        success_2xx: b.success_2xx,
        error_4xx: b.error_4xx,
        error_5xx: b.error_5xx,
        avg_response_time_ms: Number(avgMs.toFixed(2)),
        min_response_time_ms: Number(b.min_ms.toFixed(2)),
        max_response_time_ms: Number(b.max_ms.toFixed(2)),
        timestamp: nowIso,
      });
    }
    this.buckets.clear();
    return results;
  }
}

function sampleCpuPercent(sampleDelayMs = 100) {
  return new Promise((resolve) => {
    const start = os.cpus();
    setTimeout(() => {
      const end = os.cpus();
      let idleDelta = 0;
      let totalDelta = 0;

      for (let i = 0; i < start.length; i += 1) {
        const s = start[i].times;
        const e = end[i].times;
        const sTotal = s.user + s.nice + s.sys + s.idle + s.irq;
        const eTotal = e.user + e.nice + e.sys + e.idle + e.irq;
        idleDelta += e.idle - s.idle;
        totalDelta += eTotal - sTotal;
      }

      const pct = totalDelta > 0 ? ((totalDelta - idleDelta) / totalDelta) * 100 : 0;
      resolve(Number(Math.min(Math.max(pct, 0), 100).toFixed(2)));
    }, sampleDelayMs);
  });
}

export async function collectMetrics(scope = "HOST", sampleDelayMs = 100) {
  const cpuPercent = await sampleCpuPercent(sampleDelayMs);
  const totalBytes = os.totalmem();
  const freeBytes = os.freemem();
  const usedBytes = Math.max(totalBytes - freeBytes, 0);

  const ramTotalMb = Number((totalBytes / BYTES_PER_MB).toFixed(2));
  const ramAvailableMb = Number((freeBytes / BYTES_PER_MB).toFixed(2));
  const ramUsedMb = Number((usedBytes / BYTES_PER_MB).toFixed(2));
  const ramPercent =
    totalBytes > 0
      ? Number(Math.min(Math.max((usedBytes / totalBytes) * 100, 0), 100).toFixed(2))
      : 0;

  return {
    metric_scope: scope,
    cpu_percent: cpuPercent,
    ram_used_mb: ramUsedMb,
    ram_percent: ramPercent,
    ram_available_mb: ramAvailableMb,
    ram_total_mb: ramTotalMb,
    timestamp: new Date().toISOString(),
  };
}

export async function sendMetrics(config, payload, fetchImpl = fetch) {
  return postMonitoringJson(config, config.ingestUrl, payload, fetchImpl);
}

export async function sendTrafficMetrics(config, buckets, fetchImpl = fetch) {
  if (!Array.isArray(buckets) || buckets.length === 0) {
    return { success: true, statusCode: null, error: null, skipped: true };
  }
  return postMonitoringJson(config, config.trafficIngestUrl, { metrics: buckets }, fetchImpl);
}

async function postMonitoringJson(config, url, bodyPayload, fetchImpl = fetch) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), config.timeoutMs);

  try {
    const response = await fetchImpl(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Application-ID": config.applicationId,
        "X-API-Key": config.apiKey,
      },
      body: JSON.stringify(bodyPayload),
      signal: controller.signal,
    });

    if (response.ok) {
      return { success: true, statusCode: response.status, error: null };
    }

    if (response.status === 401 || response.status === 403) {
      console.warn(
        `[monitor] Authentication rejected (HTTP ${response.status}). Check MONITOR_APP_ID, MONITOR_API_KEY, and app status.`
      );
    } else {
      console.warn(`[monitor] Ingestion failed with HTTP ${response.status}.`);
    }
    return { success: false, statusCode: response.status, error: `HTTP ${response.status}` };
  } catch (err) {
    if (err?.name === "AbortError") {
      console.warn(`[monitor] Request timed out after ${config.timeoutMs}ms.`);
      return { success: false, statusCode: null, error: "Request timed out" };
    }
    console.warn(`[monitor] Connection error: ${err?.message || "Unknown error"}`);
    return { success: false, statusCode: null, error: err?.message || "Connection error" };
  } finally {
    clearTimeout(timer);
  }
}
