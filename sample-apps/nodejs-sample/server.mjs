import express from "express";
import { pathToFileURL } from "node:url";
import { collectMetrics, loadConfig, sendMetrics } from "./monitor.mjs";

export function createExpressApp(config, { startReporter = false, fetchImpl = fetch } = {}) {
  const app = express();
  app.use(express.json());

  let timer = null;

  async function reportOnce() {
    const payload = await collectMetrics(config.metricScope);
    return sendMetrics(config, payload, fetchImpl);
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

  app.stopMonitoring = () => {
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
  };

  app.reportOnce = reportOnce;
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
