import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import ApiTrafficCharts from "../components/ApiTrafficCharts";
import EndpointStatsTable from "../components/EndpointStatsTable";
import MetricHistoryChart from "../components/MetricHistoryChart";
import StatCard from "../components/StatCard";
import { useApplications } from "../hooks/useApplications";
import {
  useCollectSample,
  useLatestMetric,
  useMetricHistory,
  useTrafficSummary,
} from "../hooks/useMonitoring";
import DashboardLayout from "../layouts/DashboardLayout";
import { parseApiError } from "../utils/apiError";

function formatMb(value) {
  if (value === null || value === undefined) return "—";
  return `${Number(value).toLocaleString(undefined, { maximumFractionDigits: 1 })} MB`;
}

export default function MonitoringPage() {
  const { data: appsData, isLoading: appsLoading } = useApplications();
  const applications = appsData?.results || [];

  const [selectedAppId, setSelectedAppId] = useState("");
  const [scopeFilter, setScopeFilter] = useState("");
  const [sampleScope, setSampleScope] = useState("HOST");
  const [feedback, setFeedback] = useState({ type: "", message: "" });

  useEffect(() => {
    if (!selectedAppId && applications.length > 0) {
      setSelectedAppId(String(applications[0].id));
    }
  }, [applications, selectedAppId]);

  const {
    data: latestData,
    isLoading: latestLoading,
    isError: latestIsError,
    error: latestError,
  } = useLatestMetric(selectedAppId, scopeFilter);

  const { data: historyData } = useMetricHistory(selectedAppId, {
    scope: scopeFilter,
    limit: 30,
  });

  const { data: trafficData, isLoading: trafficLoading } = useTrafficSummary(
    selectedAppId,
    { limit: 30 }
  );

  const collectMutation = useCollectSample(selectedAppId);
  const latest = latestData?.latest || null;
  const trafficTotals = trafficData?.totals || {};

  async function handleCollectSample() {
    if (!selectedAppId) return;
    setFeedback({ type: "", message: "" });
    try {
      await collectMutation.mutateAsync({ scope: sampleScope });
      setFeedback({
        type: "success",
        message: `Collected ${sampleScope} CPU & RAM sample.`,
      });
    } catch (err) {
      setFeedback({
        type: "error",
        message: parseApiError(err, "Failed to collect metric sample.").message,
      });
    }
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              CPU &amp; RAM Monitoring
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              Inspect host-level and application-level resource utilization for your registered applications.
            </p>
          </div>
        </div>

        {appsLoading ? (
          <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
            Loading applications...
          </div>
        ) : applications.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center">
            <h2 className="text-base font-semibold text-slate-900">
              No applications available to monitor
            </h2>
            <p className="mt-1 text-sm text-slate-600">
              Register an application first to collect and view CPU and RAM metrics.
            </p>
            <Link
              to="/applications/new"
              className="mt-4 inline-flex items-center rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-500"
            >
              Register Application
            </Link>
          </div>
        ) : (
          <>
            <div className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-xs lg:flex-row lg:items-end lg:justify-between">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:flex lg:items-end lg:gap-4">
                <div>
                  <label
                    htmlFor="app_select"
                    className="mb-1.5 block text-xs font-semibold tracking-wide text-slate-500 uppercase"
                  >
                    Application
                  </label>
                  <select
                    id="app_select"
                    value={selectedAppId}
                    onChange={(e) => setSelectedAppId(e.target.value)}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
                  >
                    {applications.map((app) => (
                      <option key={app.id} value={app.id}>
                        {app.name} ({app.app_type})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label
                    htmlFor="scope_filter"
                    className="mb-1.5 block text-xs font-semibold tracking-wide text-slate-500 uppercase"
                  >
                    Metric Scope Filter
                  </label>
                  <select
                    id="scope_filter"
                    value={scopeFilter}
                    onChange={(e) => setScopeFilter(e.target.value)}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
                  >
                    <option value="">All Scopes</option>
                    <option value="HOST">HOST</option>
                    <option value="APPLICATION">APPLICATION</option>
                  </select>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2.5">
                <select
                  aria-label="Sample collection scope"
                  value={sampleScope}
                  onChange={(e) => setSampleScope(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 outline-none focus:border-indigo-500"
                >
                  <option value="HOST">Collect HOST Sample</option>
                  <option value="APPLICATION">Collect APPLICATION Sample</option>
                </select>
                <button
                  type="button"
                  onClick={handleCollectSample}
                  disabled={collectMutation.isPending}
                  className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-500 disabled:opacity-60"
                >
                  {collectMutation.isPending ? "Collecting..." : "Collect Sample"}
                </button>
              </div>
            </div>

            {feedback.message && (
              <AlertBanner type={feedback.type} message={feedback.message} />
            )}

            {latestIsError && (
              <AlertBanner
                type="error"
                message={parseApiError(latestError, "Failed to load latest metrics.").message}
              />
            )}

            {latestLoading ? (
              <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
                Loading latest metrics...
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                      CPU Utilization
                    </p>
                    {latest && (
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                        {latest.metric_scope}
                      </span>
                    )}
                  </div>
                  <p className="mt-2 text-3xl font-bold text-indigo-600">
                    {latest ? `${latest.cpu_percent.toFixed(1)}%` : "—"}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                    RAM Utilization
                  </p>
                  <p className="mt-2 text-3xl font-bold text-emerald-600">
                    {latest ? `${latest.ram_percent.toFixed(1)}%` : "—"}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                    Last Metric Update
                  </p>
                  <p className="mt-2 text-sm font-semibold text-slate-900">
                    {latest ? new Date(latest.timestamp).toLocaleString() : "No metrics yet"}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                    Used RAM
                  </p>
                  <p className="mt-2 text-xl font-bold text-slate-900">
                    {latest ? formatMb(latest.ram_used_mb) : "—"}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                    Available RAM
                  </p>
                  <p className="mt-2 text-xl font-bold text-slate-900">
                    {latest ? formatMb(latest.ram_available_mb) : "—"}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                    Total RAM
                  </p>
                  <p className="mt-2 text-xl font-bold text-slate-900">
                    {latest ? formatMb(latest.ram_total_mb) : "—"}
                  </p>
                </div>
              </div>
            )}

            <MetricHistoryChart points={historyData?.results || []} />

            <div className="space-y-5 border-t border-slate-200 pt-6">
              <div>
                <h2 className="text-xl font-bold text-slate-900">
                  API Traffic &amp; Response-Time Monitoring
                </h2>
                <p className="mt-1 text-sm text-slate-600">
                  Request counts, HTTP status breakdown, and endpoint latency collected from your integrated services.
                </p>
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <StatCard
                  label="Total Requests"
                  value={trafficTotals.total_requests ?? 0}
                  subtext="Tracked API calls"
                  isLoading={trafficLoading}
                />
                <StatCard
                  label="Successful Requests (2xx)"
                  value={trafficTotals.success_2xx ?? 0}
                  accentClass="text-emerald-600"
                  subtext="HTTP 2xx responses"
                  isLoading={trafficLoading}
                />
                <StatCard
                  label="Failed Requests (4xx/5xx)"
                  value={trafficTotals.failed_requests ?? 0}
                  accentClass="text-rose-600"
                  subtext={`${trafficTotals.error_4xx ?? 0} client · ${trafficTotals.error_5xx ?? 0} server`}
                  isLoading={trafficLoading}
                />
                <StatCard
                  label="Avg Response Time"
                  value={`${Number(trafficTotals.avg_response_time_ms ?? 0).toFixed(2)} ms`}
                  accentClass="text-indigo-600"
                  subtext={`Min ${Number(trafficTotals.min_response_time_ms ?? 0).toFixed(1)} ms · Max ${Number(trafficTotals.max_response_time_ms ?? 0).toFixed(1)} ms`}
                  isLoading={trafficLoading}
                />
              </div>

              <ApiTrafficCharts
                series={trafficData?.series || []}
                totals={trafficTotals}
                isLoading={trafficLoading}
              />

              <EndpointStatsTable
                endpoints={trafficData?.endpoints || []}
                isLoading={trafficLoading}
              />
            </div>
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
