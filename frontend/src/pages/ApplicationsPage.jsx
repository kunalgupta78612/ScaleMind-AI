import { useState } from "react";
import { Link } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import { AppTypeBadge, StatusBadge } from "../components/StatusBadge";
import { useApplications } from "../hooks/useApplications";
import DashboardLayout from "../layouts/DashboardLayout";
import { parseApiError } from "../utils/apiError";

export default function ApplicationsPage() {
  const [statusFilter, setStatusFilter] = useState("");
  const queryParams = statusFilter ? { status: statusFilter } : {};
  const { data, isLoading, isError, error } = useApplications(queryParams);

  const applications = data?.results || [];

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Applications</h1>
            <p className="mt-1 text-sm text-slate-600">
              Register external applications and manage their Application IDs and API keys.
            </p>
          </div>
          <Link
            to="/applications/new"
            className="inline-flex items-center justify-center rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-500"
          >
            + Register Application
          </Link>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {["", "ACTIVE", "INACTIVE"].map((status) => (
            <button
              key={status || "ALL"}
              type="button"
              onClick={() => setStatusFilter(status)}
              className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition ${
                statusFilter === status
                  ? "border-indigo-600 bg-indigo-50 text-indigo-700"
                  : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
              }`}
            >
              {status || "All"}
            </button>
          ))}
        </div>

        {isError && (
          <AlertBanner
            type="error"
            message={parseApiError(error, "Failed to load applications.").message}
          />
        )}

        {isLoading ? (
          <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
            Loading applications...
          </div>
        ) : applications.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-12 text-center">
            <h2 className="text-base font-semibold text-slate-900">
              No applications registered yet
            </h2>
            <p className="mt-1 text-sm text-slate-600">
              Register your first Django, Flask, FastAPI, Node.js, or Java application to get an Application ID and API Key.
            </p>
            <Link
              to="/applications/new"
              className="mt-4 inline-flex items-center rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-500"
            >
              Register Application
            </Link>
          </div>
        ) : (
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xs">
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
                <thead className="bg-slate-50 text-xs font-semibold tracking-wide text-slate-500 uppercase">
                  <tr>
                    <th className="px-5 py-3.5">Application</th>
                    <th className="px-5 py-3.5">Type</th>
                    <th className="px-5 py-3.5">Application ID</th>
                    <th className="px-5 py-3.5">Key Prefix</th>
                    <th className="px-5 py-3.5">Status</th>
                    <th className="px-5 py-3.5 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {applications.map((app) => (
                    <tr key={app.id} className="hover:bg-slate-50/70">
                      <td className="px-5 py-4">
                        <p className="font-semibold text-slate-900">{app.name}</p>
                        {app.description && (
                          <p className="mt-0.5 line-clamp-1 text-xs text-slate-500">
                            {app.description}
                          </p>
                        )}
                      </td>
                      <td className="px-5 py-4">
                        <AppTypeBadge appType={app.app_type} />
                      </td>
                      <td className="px-5 py-4">
                        <code className="rounded bg-slate-100 px-2 py-1 text-xs text-slate-700">
                          {app.app_id}
                        </code>
                      </td>
                      <td className="px-5 py-4">
                        <code className="text-xs text-slate-600">
                          {app.api_key_prefix ? `${app.api_key_prefix}••••` : "—"}
                        </code>
                      </td>
                      <td className="px-5 py-4">
                        <StatusBadge status={app.status} />
                      </td>
                      <td className="px-5 py-4 text-right">
                        <Link
                          to={`/applications/${app.id}`}
                          className="text-sm font-semibold text-indigo-600 hover:text-indigo-500"
                        >
                          Manage &rarr;
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
