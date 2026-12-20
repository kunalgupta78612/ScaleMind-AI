import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import ApiKeyRevealModal from "../components/ApiKeyRevealModal";
import FormField from "../components/FormField";
import { AppTypeBadge, StatusBadge } from "../components/StatusBadge";
import {
  useApplication,
  useDeleteApplication,
  useRegenerateApiKey,
  useUpdateApplication,
} from "../hooks/useApplications";
import DashboardLayout from "../layouts/DashboardLayout";
import { parseApiError } from "../utils/apiError";

const APP_TYPES = ["DJANGO", "FLASK", "FASTAPI", "NODEJS", "JAVA", "OTHER"];

export default function ApplicationDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const { data: app, isLoading, isError, error } = useApplication(id);
  const updateMutation = useUpdateApplication(id);
  const deleteMutation = useDeleteApplication();
  const regenerateMutation = useRegenerateApiKey(id);

  const [form, setForm] = useState({
    name: "",
    description: "",
    app_type: "DJANGO",
    status: "ACTIVE",
    health_check_url: "",
  });
  const [feedback, setFeedback] = useState({ type: "", message: "" });
  const [fieldErrors, setFieldErrors] = useState({});
  const [revealedKeyData, setRevealedKeyData] = useState(null);

  useEffect(() => {
    if (app) {
      setForm({
        name: app.name || "",
        description: app.description || "",
        app_type: app.app_type || "DJANGO",
        status: app.status || "ACTIVE",
        health_check_url: app.health_check_url || "",
      });
    }
  }, [app]);

  async function handleSave(e) {
    e.preventDefault();
    setFeedback({ type: "", message: "" });
    setFieldErrors({});

    try {
      await updateMutation.mutateAsync({
        name: form.name.trim(),
        description: form.description.trim(),
        app_type: form.app_type,
        status: form.status,
        health_check_url: form.health_check_url.trim() || null,
      });
      setFeedback({ type: "success", message: "Application updated successfully." });
    } catch (err) {
      const parsed = parseApiError(err, "Failed to update application.");
      setFeedback({ type: "error", message: parsed.message });
      setFieldErrors(parsed.fieldErrors);
    }
  }

  async function handleRegenerateKey() {
    const confirmed = window.confirm(
      "Regenerating the API key will immediately invalidate the previous key. Continue?"
    );
    if (!confirmed) return;

    setFeedback({ type: "", message: "" });
    try {
      const result = await regenerateMutation.mutateAsync();
      setRevealedKeyData(result);
    } catch (err) {
      setFeedback({
        type: "error",
        message: parseApiError(err, "Failed to regenerate API key.").message,
      });
    }
  }

  async function handleDelete() {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${app?.name}"? This action cannot be undone.`
    );
    if (!confirmed) return;

    try {
      await deleteMutation.mutateAsync(id);
      navigate("/applications", { replace: true });
    } catch (err) {
      setFeedback({
        type: "error",
        message: parseApiError(err, "Failed to delete application.").message,
      });
    }
  }

  return (
    <DashboardLayout>
      <div className="mx-auto max-w-4xl space-y-6">
        <div>
          <Link
            to="/applications"
            className="text-sm font-medium text-indigo-600 hover:text-indigo-500"
          >
            &larr; Back to Applications
          </Link>
        </div>

        {isLoading ? (
          <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
            Loading application details...
          </div>
        ) : isError ? (
          <AlertBanner
            type="error"
            message={parseApiError(error, "Application not found or access denied.").message}
          />
        ) : (
          <>
            <div className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-xs sm:flex-row sm:items-center sm:justify-between">
              <div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <h1 className="text-2xl font-bold text-slate-900">{app.name}</h1>
                  <StatusBadge status={app.status} />
                  <AppTypeBadge appType={app.app_type} />
                </div>
                <p className="mt-2 text-xs text-slate-500">
                  Application ID:{" "}
                  <code className="rounded bg-slate-100 px-2 py-0.5 text-slate-800">
                    {app.app_id}
                  </code>
                </p>
              </div>

              <div className="flex flex-wrap gap-2.5">
                <button
                  type="button"
                  onClick={handleRegenerateKey}
                  disabled={regenerateMutation.isPending}
                  className="rounded-lg border border-amber-300 bg-amber-50 px-3.5 py-2 text-sm font-semibold text-amber-900 hover:bg-amber-100 disabled:opacity-60"
                >
                  {regenerateMutation.isPending ? "Regenerating..." : "Regenerate API Key"}
                </button>
                <button
                  type="button"
                  onClick={handleDelete}
                  disabled={deleteMutation.isPending}
                  className="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2 text-sm font-semibold text-rose-700 hover:bg-rose-100 disabled:opacity-60"
                >
                  {deleteMutation.isPending ? "Deleting..." : "Delete"}
                </button>
              </div>
            </div>

            {feedback.message && (
              <AlertBanner type={feedback.type} message={feedback.message} />
            )}

            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                  Active API Key Prefix
                </p>
                <p className="mt-2 font-mono text-base font-semibold text-slate-900">
                  {app.api_key_prefix ? `${app.api_key_prefix}••••••••••••` : "Not generated"}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Created:{" "}
                  {app.api_key_created_at
                    ? new Date(app.api_key_created_at).toLocaleString()
                    : "—"}
                </p>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
                  Ownership &amp; Timestamps
                </p>
                <p className="mt-2 text-sm font-medium text-slate-900">
                  Owner: {app.owner_username || "—"}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Updated: {new Date(app.updated_at).toLocaleString()}
                </p>
              </div>
            </div>

            <form
              onSubmit={handleSave}
              className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
            >
              <h2 className="text-base font-semibold text-slate-900">
                Application Settings
              </h2>

              <FormField
                id="name"
                label="Application Name"
                value={form.name}
                onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))}
                required
                error={fieldErrors.name}
              />

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="app_type"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Application Type
                  </label>
                  <select
                    id="app_type"
                    value={form.app_type}
                    onChange={(e) => setForm((p) => ({ ...p, app_type: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 shadow-xs outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
                  >
                    {APP_TYPES.map((t) => (
                      <option key={t} value={t}>
                        {t}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label
                    htmlFor="status"
                    className="mb-1.5 block text-sm font-medium text-slate-700"
                  >
                    Status
                  </label>
                  <select
                    id="status"
                    value={form.status}
                    onChange={(e) => setForm((p) => ({ ...p, status: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 shadow-xs outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
                  >
                    <option value="ACTIVE">ACTIVE</option>
                    <option value="INACTIVE">INACTIVE</option>
                  </select>
                </div>
              </div>

              <div>
                <label
                  htmlFor="description"
                  className="mb-1.5 block text-sm font-medium text-slate-700"
                >
                  Description
                </label>
                <textarea
                  id="description"
                  rows={3}
                  value={form.description}
                  onChange={(e) => setForm((p) => ({ ...p, description: e.target.value }))}
                  className="block w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 shadow-xs outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
                />
              </div>

              <FormField
                id="health_check_url"
                label="Health Check URL"
                type="url"
                value={form.health_check_url}
                onChange={(e) => setForm((p) => ({ ...p, health_check_url: e.target.value }))}
                error={fieldErrors.health_check_url}
              />

              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={updateMutation.isPending}
                  className="rounded-lg bg-indigo-600 px-5 py-2 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-500 disabled:opacity-60"
                >
                  {updateMutation.isPending ? "Saving..." : "Save Changes"}
                </button>
              </div>
            </form>
          </>
        )}
      </div>

      <ApiKeyRevealModal
        isOpen={Boolean(revealedKeyData)}
        title="New API Key Generated"
        appName={app?.name}
        appId={revealedKeyData?.app_id}
        apiKey={revealedKeyData?.api_key}
        onClose={() => setRevealedKeyData(null)}
      />
    </DashboardLayout>
  );
}
