import { Link } from "react-router-dom";

export default function RecentActivityList({ items = [], isLoading = false }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white shadow-xs">
      <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            Recent Monitoring Activity
          </h2>
          <p className="text-xs text-slate-500">
            Latest ingested CPU &amp; RAM telemetry snapshots
          </p>
        </div>
        <Link
          to="/monitoring"
          className="text-xs font-semibold text-indigo-600 hover:text-indigo-500"
        >
          Open Monitoring &rarr;
        </Link>
      </div>

      {isLoading ? (
        <div className="space-y-3 p-5">
          {[1, 2, 3].map((row) => (
            <div key={row} className="h-12 animate-pulse rounded-lg bg-slate-100" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="p-8 text-center text-sm text-slate-500">
          No recent monitoring activity recorded.
        </div>
      ) : (
        <ul className="divide-y divide-slate-200">
          {items.map((item) => (
            <li
              key={item.id}
              className="flex flex-col gap-1 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between"
            >
              <div className="flex items-center gap-2.5">
                <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                  {item.metric_scope}
                </span>
                <span className="text-sm font-semibold text-slate-900">
                  {item.application_name}
                </span>
              </div>
              <div className="flex flex-wrap items-center gap-4 text-xs text-slate-600">
                <span>
                  CPU:{" "}
                  <strong className="text-indigo-600">
                    {item.cpu_percent.toFixed(1)}%
                  </strong>
                </span>
                <span>
                  RAM:{" "}
                  <strong className="text-emerald-600">
                    {item.ram_percent.toFixed(1)}%
                  </strong>
                </span>
                <span className="text-slate-400">
                  {new Date(item.timestamp).toLocaleString()}
                </span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
