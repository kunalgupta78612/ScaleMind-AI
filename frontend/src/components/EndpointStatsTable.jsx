export default function EndpointStatsTable({ endpoints = [], isLoading = false }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white shadow-xs">
      <div className="border-b border-slate-200 px-5 py-4">
        <h3 className="text-base font-semibold text-slate-900">
          Endpoint &amp; HTTP Method Statistics
        </h3>
        <p className="text-xs text-slate-500">
          Aggregated request counts, error counts, and response times per route
        </p>
      </div>

      {isLoading ? (
        <div className="space-y-3 p-5">
          {[1, 2, 3].map((row) => (
            <div key={row} className="h-10 animate-pulse rounded-lg bg-slate-100" />
          ))}
        </div>
      ) : endpoints.length === 0 ? (
        <div className="p-8 text-center text-sm text-slate-500">
          No endpoint statistics recorded yet.
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-semibold tracking-wide text-slate-500 uppercase">
              <tr>
                <th className="px-5 py-3">Method</th>
                <th className="px-5 py-3">Endpoint</th>
                <th className="px-5 py-3">Total</th>
                <th className="px-5 py-3">2xx</th>
                <th className="px-5 py-3">4xx</th>
                <th className="px-5 py-3">5xx</th>
                <th className="px-5 py-3">Avg (ms)</th>
                <th className="px-5 py-3">Min / Max (ms)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {endpoints.map((ep) => (
                <tr key={`${ep.http_method}:${ep.endpoint}`} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3">
                    <span className="rounded bg-indigo-50 px-2 py-0.5 font-mono text-xs font-semibold text-indigo-700">
                      {ep.http_method}
                    </span>
                  </td>
                  <td className="px-5 py-3 font-mono text-xs text-slate-800">
                    {ep.endpoint}
                  </td>
                  <td className="px-5 py-3 font-semibold text-slate-900">
                    {ep.total_requests}
                  </td>
                  <td className="px-5 py-3 text-emerald-600">{ep.success_2xx}</td>
                  <td className="px-5 py-3 text-amber-600">{ep.error_4xx}</td>
                  <td className="px-5 py-3 text-rose-600">{ep.error_5xx}</td>
                  <td className="px-5 py-3 font-medium text-slate-800">
                    {Number(ep.avg_response_time_ms).toFixed(2)}
                  </td>
                  <td className="px-5 py-3 text-xs text-slate-500">
                    {Number(ep.min_response_time_ms).toFixed(1)} /{" "}
                    {Number(ep.max_response_time_ms).toFixed(1)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
