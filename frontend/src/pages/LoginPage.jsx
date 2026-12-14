import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import FormField from "../components/FormField";
import { useAuth } from "../hooks/useAuth";
import AuthLayout from "../layouts/AuthLayout";
import { parseApiError } from "../utils/apiError";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [form, setForm] = useState({ username: "", password: "" });
  const [errorMessage, setErrorMessage] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const successNotice = location.state?.registeredMessage || "";
  const redirectTo = location.state?.from?.pathname || "/dashboard";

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

    if (!form.username.trim() || !form.password) {
      setErrorMessage("Please enter both your username and password.");
      return;
    }

    setIsSubmitting(true);
    try {
      await login({ username: form.username.trim(), password: form.password });
      navigate(redirectTo, { replace: true });
    } catch (err) {
      const parsed = parseApiError(err, "Invalid username or password.");
      setErrorMessage(parsed.message);
      setFieldErrors(parsed.fieldErrors);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AuthLayout
      title="Sign in to your account"
      subtitle="Monitor application performance and traffic forecasts"
    >
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {successNotice && !errorMessage && (
          <AlertBanner type="success" message={successNotice} />
        )}
        <AlertBanner type="error" message={errorMessage} />

        <FormField
          id="username"
          label="Username"
          value={form.username}
          onChange={handleChange}
          placeholder="Enter your username"
          autoComplete="username"
          required
          error={fieldErrors.username}
        />

        <FormField
          id="password"
          label="Password"
          type="password"
          value={form.password}
          onChange={handleChange}
          placeholder="Enter your password"
          autoComplete="current-password"
          required
          error={fieldErrors.password}
        />

        <button
          type="submit"
          disabled={isSubmitting}
          className="flex w-full items-center justify-center rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-500 focus:ring-2 focus:ring-indigo-500/40 focus:outline-none disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isSubmitting ? "Signing in..." : "Sign in"}
        </button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        Don&apos;t have an account?{" "}
        <Link
          to="/register"
          className="font-semibold text-indigo-600 hover:text-indigo-500"
        >
          Create one
        </Link>
      </p>
    </AuthLayout>
  );
}
