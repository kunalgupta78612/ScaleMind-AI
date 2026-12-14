import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AlertBanner from "../components/AlertBanner";
import FormField from "../components/FormField";
import { useAuth } from "../hooks/useAuth";
import AuthLayout from "../layouts/AuthLayout";
import { parseApiError } from "../utils/apiError";

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    password: "",
    password_confirm: "",
  });
  const [errorMessage, setErrorMessage] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(e) {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    if (fieldErrors[name]) {
      setFieldErrors((prev) => ({ ...prev, [name]: "" }));
    }
  }

  function validateClient() {
    const errors = {};
    if (!form.username.trim()) errors.username = "Username is required.";
    if (!form.email.trim() || !form.email.includes("@")) {
      errors.email = "Enter a valid email address.";
    }
    if (form.password.length < 8) {
      errors.password = "Password must be at least 8 characters.";
    }
    if (form.password !== form.password_confirm) {
      errors.password_confirm = "Passwords do not match.";
    }
    return errors;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setErrorMessage("");

    const clientErrors = validateClient();
    if (Object.keys(clientErrors).length > 0) {
      setFieldErrors(clientErrors);
      setErrorMessage("Please fix the highlighted form errors.");
      return;
    }

    setFieldErrors({});
    setIsSubmitting(true);
    try {
      await register({
        username: form.username.trim(),
        email: form.email.trim(),
        first_name: form.first_name.trim(),
        last_name: form.last_name.trim(),
        password: form.password,
        password_confirm: form.password_confirm,
      });
      navigate("/login", {
        replace: true,
        state: {
          registeredMessage: "Account created successfully. Please sign in.",
        },
      });
    } catch (err) {
      const parsed = parseApiError(err, "Registration failed. Please check your details.");
      setErrorMessage(parsed.message);
      setFieldErrors(parsed.fieldErrors);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AuthLayout
      title="Create an account"
      subtitle="Register to start monitoring your applications"
    >
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <AlertBanner type="error" message={errorMessage} />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <FormField
            id="first_name"
            label="First name"
            value={form.first_name}
            onChange={handleChange}
            placeholder="Optional"
            autoComplete="given-name"
            error={fieldErrors.first_name}
          />
          <FormField
            id="last_name"
            label="Last name"
            value={form.last_name}
            onChange={handleChange}
            placeholder="Optional"
            autoComplete="family-name"
            error={fieldErrors.last_name}
          />
        </div>

        <FormField
          id="username"
          label="Username"
          value={form.username}
          onChange={handleChange}
          placeholder="Choose a username"
          autoComplete="username"
          required
          error={fieldErrors.username}
        />

        <FormField
          id="email"
          label="Email"
          type="email"
          value={form.email}
          onChange={handleChange}
          placeholder="you@example.com"
          autoComplete="email"
          required
          error={fieldErrors.email}
        />

        <FormField
          id="password"
          label="Password"
          type="password"
          value={form.password}
          onChange={handleChange}
          placeholder="At least 8 characters"
          autoComplete="new-password"
          required
          error={fieldErrors.password}
        />

        <FormField
          id="password_confirm"
          label="Confirm password"
          type="password"
          value={form.password_confirm}
          onChange={handleChange}
          placeholder="Re-enter your password"
          autoComplete="new-password"
          required
          error={fieldErrors.password_confirm}
        />

        <button
          type="submit"
          disabled={isSubmitting}
          className="flex w-full items-center justify-center rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-500 focus:ring-2 focus:ring-indigo-500/40 focus:outline-none disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isSubmitting ? "Creating account..." : "Create account"}
        </button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        Already have an account?{" "}
        <Link
          to="/login"
          className="font-semibold text-indigo-600 hover:text-indigo-500"
        >
          Sign in
        </Link>
      </p>
    </AuthLayout>
  );
}
