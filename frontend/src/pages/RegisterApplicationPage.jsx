import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import ApiKeyRevealModal from "../components/ApiKeyRevealModal";
import FormField from "../components/FormField";
import { useCreateApplication } from "../hooks/useApplications";
import DashboardLayout from "../layouts/DashboardLayout";
import { parseApiError } from "../utils/apiError";

const APP_TYPES = [
  { value: "DJANGO", label: "Django" },
  { value: "FLASK", label: "Flask" },
  { value: "FASTAPI", label: "FastAPI" },
  { value: "NODEJS", label: "Node.js" },
  { value: "JAVA", label: "Java" },
  { value: "OTHER", label: "Other" },
];

export default function RegisterApplicationPage() {
  const navigate = useNavigate();
  const createMutation = useCreateApplication();

  const [form, setForm] = useState({
    name: "",
    description: "",
    app_type: "DJANGO",
    health_check_url: "",
    status: "ACTIVE",
  });
  const [errorMessage, setErrorMessage] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [createdResult, setCreatedResult] = useState(null);

  function handleChange(e) {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    if (fieldErrors[name]) {
      setFieldErrors((prev) => ({ ...prev, [name]: "" }));
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setErrorMessage("");
    setFieldErrors({});

    if (!form.name.trim()) {
      setFieldErrors({ name: "Application name is required." });
      setErrorMessage("Please enter an application name.");
      return;
    }

    try {
      const payload = {
        name: form.name.trim(),
        description: form.description.trim(),
        app_type: form.app_type,
        status: form.status,
      };
      if (form.health_check_url.trim()) {
        payload.health_check_url = form.health_check_url.trim();
      }
      const created = await createMutation.mutateAsync(payload);
      setCreatedResult(created);
    } catch (err) {
      const parsed = parseApiError(err, "Failed to register application.");
      setErrorMessage(parsed.message);
      setFieldErrors(parsed.fieldErrors);
    }
  }

  function handleModalClose() {
    const targetId = createdResult?.id;
    setCreatedResult(null);
    if (targetId) {
      navigate(`/applications/${targetId}`, { replace: true });
    } else {
      navigate("/applications", { replace: true });
    }
  }

  return (
    <DashboardLayout>
      <div className="mx-auto max-w-2xl space-y-6">
        <div>
          <Link
            to="/applications"
            className="text-sm font-medium text-indigo-600 hover:text-indigo-500"
          >
            &larr; Back to Applications
          </Link>
          <h1 className="mt-2 text-2xl font-bold text-slate-900">
            Register Application
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Generate a unique Application ID (UUID) and API Key for your external service.
          </p>
        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
          noValidate
        >
          <AlertBanner type="error" message={errorMessage} />

          <FormField
            id="name"
            label="Application Name"
            value={form.name}
            onChange={handleChange}
            placeholder="e.g. Orders Microservice"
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
                name="app_type"
                value={form.app_type}
                onChange={handleChange}
                className="block w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 shadow-xs outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
              >
                {APP_TYPES.map((type) => (
                  <option key={type.value} value={type.value}>
                    {type.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="status"
                className="mb-1.5 block text-sm font-medium text-slate-700"
              >
                Initial Status
              </label>
              <select
                id="status"
                name="status"
                value={form.status}
                onChange={handleChange}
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
              name="description"
              rows={3}
              value={form.description}
              onChange={handleChange}
              placeholder="Brief overview of this service and its workload..."
              className="block w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 shadow-xs outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
            />
          </div>

          <FormField
            id="health_check_url"
            label="Health Check URL (Optional)"
            type="url"
            value={form.health_check_url}
            onChange={handleChange}
            placeholder="https://api.example.com/health"
            error={fieldErrors.health_check_url}
          />

          <div className="flex items-center justify-end gap-3 pt-2">
            <Link
              to="/applications"
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={createMutation.isPending}
              className="rounded-lg bg-indigo-600 px-5 py-2 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {createMutation.isPending ? "Registering..." : "Register & Generate Key"}
            </button>
          </div>
        </form>
      </div>

      <ApiKeyRevealModal
        isOpen={Boolean(createdResult)}
        title="Application Registered Successfully"
        appName={createdResult?.name}
        appId={createdResult?.app_id}
        apiKey={createdResult?.api_key}
        onClose={handleModalClose}
      />
    </DashboardLayout>
  );
}
