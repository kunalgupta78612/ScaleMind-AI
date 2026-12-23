import DashboardLayout from "../layouts/DashboardLayout";

export default function AnalyticsPage() {
  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Analytics &amp; Traffic Predictions
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            AI-powered Linear Regression traffic forecasting and scaling recommendations.
          </p>
        </div>

        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center">
          <span className="inline-flex rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
            Coming in Version 2
          </span>
          <h2 className="mt-4 text-lg font-semibold text-slate-900">
            Predictive Analytics Module
          </h2>
          <p className="mx-auto mt-2 max-w-lg text-sm text-slate-600">
            Once API request count, response time tracking, and Scikit-learn Linear Regression models are connected in upcoming steps, predicted traffic curves and capacity recommendations will appear here.
          </p>
        </div>
      </div>
    </DashboardLayout>
  );
}
