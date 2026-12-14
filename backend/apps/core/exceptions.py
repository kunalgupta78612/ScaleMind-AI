"""Consistent DRF API error handling."""

from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF error responses in a predictable JSON structure."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    details = response.data
    if isinstance(details, dict) and "detail" in details:
        message = str(details["detail"])
    elif isinstance(details, list) and details:
        message = str(details[0])
    else:
        message = "Request validation or processing failed."

    response.data = {
        "success": False,
        "error": {
            "status_code": response.status_code,
            "message": message,
            "details": details,
        },
    }
    return response
