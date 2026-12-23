import { useMemo, useState } from "react";
import AlertBanner from "../components/AlertBanner";
import ApplicationOverviewTable from "../components/ApplicationOverviewTable";
import RecentActivityList from "../components/RecentActivityList";
import ResourceLineChart from "../components/ResourceLineChart";
import StatCard from "../components/StatCard";
import { useApplications } from "../hooks/useApplications";
import { useAuth } from "../hooks/useAuth";
import {
  useAllLatestMetrics,
  useMetricHistory,
  useRecentMetrics,
} from "../hooks/useMonitoring";
import DashboardLayout from "../layouts/DashboardLayout";
import { parseApiError } from "../utils/apiError";

export default function DashboardPage() {
  const { user } = useAuth();
  const [selectedAppId, setSelectedAppId] = useState("");

  const {
    data: appsData,
    isLoading: appsLoading,
    isError: appsIsError,
    error: appsError,
  } = useApplications();

  const {
    data: allLatestData,
    isLoading: latestLoading,
    isError: latestIsError,
    error: latestError,
  } = useAllLatestMetrics();

  const { data: recentData, isLoading: recentLoading } = useRecentMetrics(5);

  const applications = appsData?.results || [];
  const activeChartAppId =
    selectedAppId || (applications.length > 0 ? String(applications[0].id) : "");

  const { data: historyData, isLoading: historyLoading } = useMetricHistory(
    activeChartAppId,
    { limit: 20 }
  );

  const latestMetrics = allLatestData?.results || [];
  const recentMetrics = recentData?.results || [];
  const historyPoints = historyData?.results || [];

  const summary = useMemo(() => {
    const total = applications.length;
    const active = applications.filter((a) => a.is_active).length;
    const inactive = total - active;

    const avgCpu =
      latestMetrics.length > 0
        ? `${(
            latestMetrics.reduce((sum, m) => sum + m.cpu_percent, 0) /
            latestMetrics.length
          ).toFixed(1)}%`
        : "—";

    const avgRam =
      latestMetrics.length > 0
        ? `${(
            latestMetrics.reduce((sum, m) => sum + m.ram_percent, 0) /
            latestMetrics.length
          ).toFixed(1)}%`
        : "—";

    const latestByAppId = {};
    let newestTimestamp = null;
    for (const m of latestMetrics) {
      latestByAppId[m.application] = m;
      if (!newestTimestamp || new Date(m.timestamp) > new Date(newestTimestamp)) {
        newestTimestamp = m.timestamp;
      }
    }

    return { total, active, inactive, avgCpu, avgRam, latestByAppId, newestTimestamp };
  }, [applications, latestMetrics]);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Overview Dashboard
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              Welcome back, {user?.first_name || user?.username}. Monitor application health and resource utilization.
            </p>
          </div>
          <div className="text-xs text-slate-500">
            Last metric update:{" "}
            <span className="font-semibold text-slate-700">
              {summary.newestTimestamp
                ? new Date(summary.newestTimestamp).toLocaleString()
                : "No metrics yet"}
            </span>
          </div>
        </div>

        {appsIsError && (
          <AlertBanner
            type="error"
            message={parseApiError(appsError, "Failed to load applications.").message}
          />
        )}
        {latestIsError && (
          <AlertBanner
            type="error"
            message={parseApiError(latestError, "Failed to load latest metrics.").message}
          />
        )}

        {/* Summary Cards */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <StatCard
            label="Total Applications"
            value={summary.total}
            subtext="Registered services"
            isLoading={appsLoading}
          />
          <StatCard
            label="Active Applications"
            value={summary.active}
            subtext="Monitoring enabled"
            accentClass="text-emerald-600"
            isLoading={appsLoading}
          />
          <StatCard
            label="Inactive Applications"
            value={summary.inactive}
            subtext="Paused services"
            accentClass="text-slate-600"
            isLoading={appsLoading}
          />
          <StatCard
            label="Avg CPU Utilization"
            value={summary.avgCpu}
            subtext="Across reporting apps"
            accentClass="text-indigo-600"
            isLoading={latestLoading}
          />
          <StatCard
            label="Avg RAM Utilization"
            value={summary.avgRam}
            subtext="Across reporting apps"
            accentClass="text-teal-600"
            isLoading={latestLoading}
          />
        </div>

        {/* Chart Selector + Charts */}
        {applications.length > 0 && (
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <h2 className="text-sm font-semibold tracking-wide text-slate-600 uppercase">
              Resource Trends
            </h2>
            <div className="flex items-center gap-2">
              <label htmlFor="overview_app_select" className="text-xs font-medium text-slate-600">
                Application:
              </label>
              <select
                id="overview_app_select"
                value={activeChartAppId}
                onChange={(e) => setSelectedAppId(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500"
              >
                {applications.map((app) => (
                  <option key={app.id} value={app.id}>
                    {app.name}
                  </option>
                ))}
              </select>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
          <ResourceLineChart
            title="CPU Utilization (%)"
            points={historyPoints}
            metricKey="cpu_percent"
            label="CPU %"
            borderColor="rgb(79, 70, 229)"
            backgroundColor="rgba(79, 70, 229, 0.12)"
            isLoading={appsLoading || historyLoading}
          />
          <ResourceLineChart
            title="RAM Utilization (%)"
            points={historyPoints}
            metricKey="ram_percent"
            label="RAM %"
            borderColor="rgb(16, 185, 129)"
            backgroundColor="rgba(16, 185, 129, 0.12)"
            isLoading={appsLoading || historyLoading}
          />
        </div>

        {/* Application Overview Table & Recent Activity */}
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
          <div className="xl:col-span-2">
            <ApplicationOverviewTable
              applications={applications}
              latestByAppId={summary.latestByAppId}
              isLoading={appsLoading}
            />
          </div>
          <div>
            <RecentActivityList
              items={recentMetrics}
              isLoading={recentLoading}
            />
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
