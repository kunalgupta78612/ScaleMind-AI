import { collectMetrics, loadConfig, sendMetrics } from "./monitor.mjs";

const config = loadConfig(process.env);
console.log(`[monitor] Starting Node.js reporter for app ${config.applicationId} -> ${config.ingestUrl}`);

async function tick() {
  const payload = await collectMetrics(config.metricScope);
  const result = await sendMetrics(config, payload);
  if (result.success) {
    console.log(`[monitor] Sent CPU=${payload.cpu_percent}% RAM=${payload.ram_percent}% (HTTP ${result.statusCode})`);
  }
}

await tick();
const timer = setInterval(tick, config.intervalMs);

function shutdown() {
  clearInterval(timer);
  console.log("[monitor] Stopped Node.js reporter.");
  process.exit(0);
}

process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);
