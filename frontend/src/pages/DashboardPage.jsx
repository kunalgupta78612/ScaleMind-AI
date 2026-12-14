import { useState } from "react";
import AlertBanner from "../components/AlertBanner";
import { useAuth } from "../hooks/useAuth";
import DashboardLayout from "../layouts/DashboardLayout";
import { parseApiError } from "../utils/apiError";

export default function DashboardPage() {
  const { user, refreshProfile } = useAuth();
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  async function handleRefreshProfile() {
    setIsRefreshing(true);
    setStatusMessage("");
    setErrorMessage("");
    try {
      await refreshProfile();
      setStatusMessage("Profile synced with backend.");
    } catch (err) {
      setErrorMessage(parseApiError(err, "Failed to refresh profile.").message);
    } finally {
      setIsRefreshing(false);
    }
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Welcome back, {user?.first_name || user?.username}
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              AI-Powered Predictive Auto-Scaling System — Control Dashboard
            </p>
          </div>
          <button
            type="button"
            onClick={handleRefreshProfile}
            disabled={isRefreshing}
            className="inline-flex items-center justify-center rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-xs transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isRefreshing ? "Refreshing..." : "Sync Profile"}
          </button>
        </div>

        {statusMessage && <AlertBanner type="success" message={statusMessage} />}
        {errorMessage && <AlertBanner type="error" message={errorMessage} />}

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
              Account Identity
            </p>
            <p className="mt-2 text-lg font-semibold text-slate-900">
              {user?.username}
            </p>
            <p className="mt-0.5 text-sm text-slate-600">{user?.email}</p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
              Assigned Role
            </p>
            <p className="mt-2 text-lg font-semibold text-indigo-600">
              {user?.role}
            </p>
            <p className="mt-0.5 text-sm text-slate-600">
              {user?.role === "VIEWER"
                ? "Read-only monitoring access"
                : "Full infrastructure & monitoring access"}
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
              Platform Modules
            </p>
            <p className="mt-2 text-lg font-semibold text-slate-900">
              Authentication Active
            </p>
            <p className="mt-0.5 text-sm text-slate-600">
              App keys, telemetry, ML predictions &amp; alerts coming in next steps.
            </p>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
