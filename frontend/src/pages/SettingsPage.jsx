import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import axiosClient from "../api/axiosClient";
import AlertBanner from "../components/AlertBanner";
import FormField from "../components/FormField";
import { useAuth } from "../hooks/useAuth";
import DashboardLayout from "../layouts/DashboardLayout";
import { parseApiError } from "../utils/apiError";

export default function SettingsPage() {
  const { user, refreshProfile } = useAuth();
  const [form, setForm] = useState({
    first_name: user?.first_name || "",
    last_name: user?.last_name || "",
    email: user?.email || "",
  });
  const [feedback, setFeedback] = useState({ type: "", message: "" });
  const [fieldErrors, setFieldErrors] = useState({});

  const updateProfileMutation = useMutation({
    mutationFn: async (payload) => {
      const { data } = await axiosClient.patch("/auth/me/", payload);
      return data;
    },
    onSuccess: async () => {
      await refreshProfile();
      setFeedback({ type: "success", message: "Profile settings updated." });
    },
    onError: (err) => {
      const parsed = parseApiError(err, "Failed to update profile.");
      setFeedback({ type: "error", message: parsed.message });
      setFieldErrors(parsed.fieldErrors);
    },
  });

  function handleSubmit(e) {
    e.preventDefault();
    setFeedback({ type: "", message: "" });
    setFieldErrors({});
    updateProfileMutation.mutate({
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      email: form.email.trim(),
    });
  }

  return (
    <DashboardLayout>
      <div className="mx-auto max-w-2xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Settings</h1>
          <p className="mt-1 text-sm text-slate-600">
            Manage your account profile and view assigned platform permissions.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="mb-5 flex items-center justify-between border-b border-slate-100 pb-4">
            <div>
              <p className="text-sm font-semibold text-slate-900">
                {user?.username}
              </p>
              <p className="text-xs text-slate-500">
                Role: <span className="font-semibold text-indigo-600">{user?.role}</span>
              </p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {feedback.message && (
              <AlertBanner type={feedback.type} message={feedback.message} />
            )}

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <FormField
                id="first_name"
                label="First Name"
                value={form.first_name}
                onChange={(e) => setForm((p) => ({ ...p, first_name: e.target.value }))}
                error={fieldErrors.first_name}
              />
              <FormField
                id="last_name"
                label="Last Name"
                value={form.last_name}
                onChange={(e) => setForm((p) => ({ ...p, last_name: e.target.value }))}
                error={fieldErrors.last_name}
              />
            </div>

            <FormField
              id="email"
              label="Email Address"
              type="email"
              value={form.email}
              onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))}
              required
              error={fieldErrors.email}
            />

            <div className="flex justify-end pt-2">
              <button
                type="submit"
                disabled={updateProfileMutation.isPending}
                className="rounded-lg bg-indigo-600 px-5 py-2 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-500 disabled:opacity-60"
              >
                {updateProfileMutation.isPending ? "Saving..." : "Save Profile"}
              </button>
            </div>
          </form>
        </div>
      </div>
    </DashboardLayout>
  );
}
