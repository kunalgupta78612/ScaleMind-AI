const STATUS_STYLES = {
  ACTIVE: "border-emerald-200 bg-emerald-50 text-emerald-700",
  INACTIVE: "border-slate-200 bg-slate-100 text-slate-600",
};

const TYPE_STYLES = {
  DJANGO: "border-emerald-200 bg-emerald-50 text-emerald-800",
  FLASK: "border-sky-200 bg-sky-50 text-sky-800",
  FASTAPI: "border-teal-200 bg-teal-50 text-teal-800",
  NODEJS: "border-lime-200 bg-lime-50 text-lime-800",
  JAVA: "border-amber-200 bg-amber-50 text-amber-800",
  OTHER: "border-slate-200 bg-slate-50 text-slate-700",
};

export function StatusBadge({ status }) {
  const style = STATUS_STYLES[status] || STATUS_STYLES.INACTIVE;
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${style}`}>
      {status}
    </span>
  );
}

export function AppTypeBadge({ appType }) {
  const style = TYPE_STYLES[appType] || TYPE_STYLES.OTHER;
  return (
    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium ${style}`}>
      {appType}
    </span>
  );
}
