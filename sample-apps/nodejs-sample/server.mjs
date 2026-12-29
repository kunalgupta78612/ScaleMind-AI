import express from "express";
import { performance } from "node:perf_hooks";
import { pathToFileURL } from "node:url";
import {
  collectMetrics,
  loadConfig,
  sendMetrics,
  sendTrafficMetrics,
  TrafficAggregator,
} from "./monitor.mjs";

export function createExpressApp(config, { startReporter = false, fetchImpl = fetch } = {}) {
  const app = express();
  app.use(express.json());

  const traffic = new TrafficAggregator();
  let timer = null;

  app.use((req, res, next) => {
    const start = performance.now();
    res.on("finish", () => {
      const durationMs = performance.now() - start;
      traffic.recordRequest(req.method, req.path, res.statusCode, durationMs);
    });
    next();
  });

  async function reportOnce() {
    const payload = await collectMetrics(config.metricScope);
    const metricRes = await sendMetrics(config, payload, fetchImpl);
    const buckets = traffic.flush();
    const trafficRes = await sendTrafficMetrics(config, buckets, fetchImpl);
    return { ...metricRes, traffic: trafficRes };
  }

  if (startReporter) {
    reportOnce();
    timer = setInterval(reportOnce, config.intervalMs);
  }

  app.get("/health", (_req, res) => {
    res.json({
      service: "nodejs-express-sample",
      status: "ok",
      monitoring_active: Boolean(timer),
    });
  });

  app.get("/api/work", (_req, res) => {
    let total = 0;
    for (let i = 0; i < 1000; i += 1) {
      total += i * i;
    }
    res.json({ service: "nodejs-express-sample", computed: total });
  });

  app.get("/api/error-demo", (_req, res) => {
    res.status(400).json({ error: "Simulated client error" });
  });

  app.stopMonitoring = () => {
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
  };

  app.reportOnce = reportOnce;
  app.traffic = traffic;
  return app;
}

const isMain = process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href;
if (isMain) {
  const config = loadConfig(process.env);
  const port = Number(process.env.PORT || 3001);
  const app = createExpressApp(config, { startReporter: true });

  const server = app.listen(port, "127.0.0.1", () => {
    console.log(
      `[express-sample] Listening on http://127.0.0.1:${port} (reporting to ${config.ingestUrl})`
    );
  });

  function shutdown() {
    app.stopMonitoring();
    server.close(() => process.exit(0));
  }

  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);
}
