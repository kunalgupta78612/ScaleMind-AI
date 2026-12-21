import {
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from "chart.js";
import { Line } from "react-chartjs-2";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend
);

export default function MetricHistoryChart({ points = [] }) {
  if (!points.length) {
    return (
      <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
        No historical metrics collected yet. Click &ldquo;Collect Sample&rdquo; or send telemetry via API to view the chart.
      </div>
    );
  }

  const labels = points.map((p) =>
    new Date(p.timestamp).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    })
  );

  const data = {
    labels,
    datasets: [
      {
        label: "CPU Utilization (%)",
        data: points.map((p) => p.cpu_percent),
        borderColor: "rgb(79, 70, 229)",
        backgroundColor: "rgba(79, 70, 229, 0.15)",
        tension: 0.25,
      },
      {
        label: "RAM Utilization (%)",
        data: points.map((p) => p.ram_percent),
        borderColor: "rgb(16, 185, 129)",
        backgroundColor: "rgba(16, 185, 129, 0.15)",
        tension: 0.25,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        min: 0,
        max: 100,
        ticks: {
          callback: (value) => `${value}%`,
        },
      },
    },
  };

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
      <h2 className="mb-4 text-base font-semibold text-slate-900">
        Historical CPU &amp; RAM Utilization
      </h2>
      <div className="h-72">
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
