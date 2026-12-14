/**
 * Extract human-readable error messages and field errors from DRF responses
 * (including apps.core.exceptions.custom_exception_handler envelope).
 */
export function parseApiError(error, fallbackMessage = "Something went wrong. Please try again.") {
  const data = error?.response?.data;
  if (!data) {
    return {
      message: error?.message || fallbackMessage,
      fieldErrors: {},
    };
  }

  const envelope = data.error || data;
  const details = envelope.details || data;
  const fieldErrors = {};

  if (details && typeof details === "object" && !Array.isArray(details)) {
    for (const [key, value] of Object.entries(details)) {
      if (key === "detail" || key === "non_field_errors") continue;
      if (Array.isArray(value) && value.length > 0) {
        fieldErrors[key] = String(value[0]);
      } else if (typeof value === "string") {
        fieldErrors[key] = value;
      }
    }
  }

  let message = envelope.message || details?.detail || fallbackMessage;
  if (Array.isArray(details?.non_field_errors) && details.non_field_errors.length > 0) {
    message = String(details.non_field_errors[0]);
  } else if (Object.keys(fieldErrors).length > 0 && message === "Request validation or processing failed.") {
    message = "Please fix the highlighted form errors.";
  }

  return { message, fieldErrors };
}
