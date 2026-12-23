export default function StatCard({
  label,
  value,
  subtext,
  accentClass = "text-slate-900",
  isLoading = false,
}) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
      <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
        {label}
      </p>
      {isLoading ? (
        <div className="mt-3 space-y-2">
          <div className="h-7 w-20 animate-pulse rounded bg-slate-200" />
          <div className="h-3 w-28 animate-pulse rounded bg-slate-100" />
        </div>
      ) : (
        <>
          <p className={`mt-2 text-2xl font-bold ${accentClass}`}>{value}</p>
          {subtext && <p className="mt-1 text-xs text-slate-500">{subtext}</p>}
        </>
      )}
    </div>
  );
}
