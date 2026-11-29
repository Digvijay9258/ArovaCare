import traceback

from django.conf import settings

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def arova_exception_handler(exc, context):

    response = exception_handler(exc, context)

    if response is not None:
        return response

    request = context.get("request")
    view = context.get("view")

    path = request.path if request else "Unknown"
    view_name = view.__class__.__name__ if view else "Unknown"

    # Force traceback output to Render logs
    print("\n========== AROVA BACKEND ERROR ==========")
    print("View:", view_name)
    print("API Path:", path)
    print("Exception Type:", type(exc).__name__)
    print("Exception Message:", str(exc))

    traceback.print_exception(
        type(exc),
        exc,
        exc.__traceback__,
    )

    print("========== END BACKEND ERROR ==========\n", flush=True)

    if settings.DEBUG:
        return Response(
            {
                "detail": "An unexpected error occurred.",
                "error_type": type(exc).__name__,
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(
        {"detail": "An unexpected error occurred. Please try again later."},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
