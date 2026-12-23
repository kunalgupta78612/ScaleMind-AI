import { Link } from "react-router-dom";
import { AppTypeBadge, StatusBadge } from "./StatusBadge";

export default function ApplicationOverviewTable({
  applications = [],
  latestByAppId = {},
  isLoading = false,
}) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white shadow-xs">
      <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            Application Overview
          </h2>
          <p className="text-xs text-slate-500">
            Registered services and their latest reported CPU &amp; RAM usage
          </p>
        </div>
        <Link
          to="/applications/new"
          className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-500"
        >
          + Register App
        </Link>
      </div>

      {isLoading ? (
        <div className="space-y-3 p-5">
          {[1, 2, 3].map((row) => (
            <div key={row} className="h-10 animate-pulse rounded-lg bg-slate-100" />
          ))}
        </div>
      ) : applications.length === 0 ? (
        <div className="p-10 text-center">
          <p className="text-sm font-medium text-slate-700">
            No applications registered yet.
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Register an application to generate an Application ID and API Key.
          </p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-semibold tracking-wide text-slate-500 uppercase">
              <tr>
                <th className="px-5 py-3">Application</th>
                <th className="px-5 py-3">Type</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3">Latest CPU</th>
                <th className="px-5 py-3">Latest RAM</th>
                <th className="px-5 py-3 text-right">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {applications.map((app) => {
                const metric = latestByAppId[app.id];
                return (
                  <tr key={app.id} className="hover:bg-slate-50/70">
                    <td className="px-5 py-3.5 font-semibold text-slate-900">
                      {app.name}
                    </td>
                    <td className="px-5 py-3.5">
                      <AppTypeBadge appType={app.app_type} />
                    </td>
                    <td className="px-5 py-3.5">
                      <StatusBadge status={app.status} />
                    </td>
                    <td className="px-5 py-3.5 font-medium text-slate-700">
                      {metric ? `${metric.cpu_percent.toFixed(1)}%` : "—"}
                    </td>
                    <td className="px-5 py-3.5 font-medium text-slate-700">
                      {metric ? `${metric.ram_percent.toFixed(1)}%` : "—"}
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <Link
                        to={`/applications/${app.id}`}
                        className="text-xs font-semibold text-indigo-600 hover:text-indigo-500"
                      >
                        View &rarr;
                      </Link>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
