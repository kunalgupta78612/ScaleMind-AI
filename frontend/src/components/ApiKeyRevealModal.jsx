import { useState } from "react";

export default function ApiKeyRevealModal({
  isOpen,
  title = "API Key Generated",
  appName,
  appId,
  apiKey,
  onClose,
}) {
  const [copiedField, setCopiedField] = useState("");

  if (!isOpen || !apiKey) return null;

  async function handleCopy(label, value) {
    try {
      await navigator.clipboard.writeText(value);
      setCopiedField(label);
      setTimeout(() => setCopiedField(""), 2000);
    } catch {
      // Ignore clipboard failures in restricted contexts
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="text-lg font-bold text-slate-900">{title}</h2>
            {appName && (
              <p className="mt-0.5 text-sm text-slate-600">
                Application: <span className="font-semibold text-slate-800">{appName}</span>
              </p>
            )}
          </div>
        </div>

        <div className="mt-4 rounded-xl border border-amber-300 bg-amber-50 p-3.5 text-sm text-amber-900">
          <p className="font-semibold">Save this API key now — it is shown only once.</p>
          <p className="mt-1 text-xs text-amber-800">
            For security, we only store a cryptographic hash. If you lose this key, you will need to regenerate a new one.
          </p>
        </div>

        <div className="mt-5 space-y-4">
          {appId && (
            <div>
              <label className="block text-xs font-semibold tracking-wide text-slate-500 uppercase">
                Application ID (UUID)
              </label>
              <div className="mt-1.5 flex items-center gap-2">
                <code className="flex-1 overflow-x-auto rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-800">
                  {appId}
                </code>
                <button
                  type="button"
                  onClick={() => handleCopy("appId", appId)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  {copiedField === "appId" ? "Copied" : "Copy"}
                </button>
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold tracking-wide text-slate-500 uppercase">
              API Key (One-Time Secret)
            </label>
            <div className="mt-1.5 flex items-center gap-2">
              <code className="flex-1 overflow-x-auto rounded-lg border border-indigo-200 bg-indigo-50/50 px-3 py-2 text-xs font-semibold text-indigo-950">
                {apiKey}
              </code>
              <button
                type="button"
                onClick={() => handleCopy("apiKey", apiKey)}
                className="rounded-lg bg-indigo-600 px-3 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
              >
                {copiedField === "apiKey" ? "Copied!" : "Copy Key"}
              </button>
            </div>
          </div>
        </div>

        <div className="mt-6 flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800"
          >
            I have saved the key
          </button>
        </div>
      </div>
    </div>
  );
}
