export default function FormField({
  id,
  label,
  type = "text",
  value,
  onChange,
  placeholder = "",
  required = false,
  autoComplete,
  error,
}) {
  return (
    <div>
      <label
        htmlFor={id}
        className="mb-1.5 block text-sm font-medium text-slate-700"
      >
        {label}
        {required && <span className="ml-0.5 text-rose-500">*</span>}
      </label>
      <input
        id={id}
        name={id}
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        required={required}
        autoComplete={autoComplete}
        className={`block w-full rounded-lg border px-3.5 py-2.5 text-sm text-slate-900 shadow-xs transition outline-none focus:ring-2 ${
          error
            ? "border-rose-300 bg-rose-50/40 focus:border-rose-500 focus:ring-rose-500/20"
            : "border-slate-300 bg-white focus:border-indigo-500 focus:ring-indigo-500/20"
        }`}
      />
      {error && <p className="mt-1 text-xs text-rose-600">{error}</p>}
    </div>
  );
}
