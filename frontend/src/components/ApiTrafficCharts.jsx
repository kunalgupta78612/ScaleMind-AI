import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from "chart.js";
import { Bar, Doughnut, Line } from "react-chartjs-2";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Tooltip,
  Legend
);

export default function ApiTrafficCharts({ series = [], totals = {}, isLoading = false }) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        {[1, 2, 3].map((idx) => (
          <div
            key={idx}
            className="h-72 animate-pulse rounded-2xl border border-slate-200 bg-white p-5"
          />
        ))}
      </div>
    );
  }

  if (!series.length) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
        No API traffic or response-time metrics recorded yet. Send HTTP requests to your integrated Django, Flask, FastAPI, or Express.js app to populate traffic charts.
      </div>
    );
  }

  const labels = series.map((item) =>
    new Date(item.timestamp).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    })
  );

  const trafficData = {
    labels,
    datasets: [
      {
        label: "2xx Success",
        data: series.map((item) => item.success_2xx),
        backgroundColor: "rgba(16, 185, 129, 0.75)",
      },
      {
        label: "4xx Client Errors",
        data: series.map((item) => item.error_4xx),
        backgroundColor: "rgba(245, 158, 11, 0.8)",
      },
      {
        label: "5xx Server Errors",
        data: series.map((item) => item.error_5xx),
        backgroundColor: "rgba(244, 63, 94, 0.8)",
      },
    ],
  };

  const trafficOptions = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      x: { stacked: true },
      y: { stacked: true, beginAtZero: true, ticks: { precision: 0 } },
    },
  };

  const latencyData = {
    labels,
    datasets: [
      {
        label: "Avg Latency (ms)",
        data: series.map((item) => item.avg_response_time_ms),
        borderColor: "rgb(79, 70, 229)",
        backgroundColor: "rgba(79, 70, 229, 0.12)",
        tension: 0.25,
      },
      {
        label: "Max Latency (ms)",
        data: series.map((item) => item.max_response_time_ms),
        borderColor: "rgb(244, 63, 94)",
        borderDash: [4, 4],
        tension: 0.25,
      },
    ],
  };

  const latencyOptions = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        beginAtZero: true,
        ticks: { callback: (v) => `${v} ms` },
      },
    },
  };

  const statusData = {
    labels: ["2xx Success", "4xx Client Error", "5xx Server Error"],
    datasets: [
      {
        data: [
          totals.success_2xx || 0,
          totals.error_4xx || 0,
          totals.error_5xx || 0,
        ],
        backgroundColor: [
          "rgb(16, 185, 129)",
          "rgb(245, 158, 11)",
          "rgb(244, 63, 94)",
        ],
        borderWidth: 0,
      },
    ],
  };

  return (
    <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
        <h3 className="mb-3 text-sm font-semibold text-slate-900">
          Request Traffic Volume
        </h3>
        <div className="h-60">
          <Bar data={trafficData} options={trafficOptions} />
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
        <h3 className="mb-3 text-sm font-semibold text-slate-900">
          API Response Time (ms)
        </h3>
        <div className="h-60">
          <Line data={latencyData} options={latencyOptions} />
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
        <h3 className="mb-3 text-sm font-semibold text-slate-900">
          HTTP Status Distribution
        </h3>
        <div className="flex h-60 items-center justify-center">
          <Doughnut
            data={statusData}
            options={{ responsive: true, maintainAspectRatio: false }}
          />
        </div>
      </div>
    </div>
  );
}
