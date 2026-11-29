import logging

from django.conf import settings

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger("django.request")


def arova_exception_handler(exc, context):
    """
    Centralized exception handler for Arova APIs.
    Logs unexpected errors without exposing sensitive details.
    """

    response = exception_handler(exc, context)

    if response is not None:
        return response

    # Get request details
    request = context.get("request")
    view = context.get("view")

    path = request.path if request else "Unknown"
    view_name = view.__class__.__name__ if view else "Unknown"

    # Log actual exception and traceback on Render
    logger.error(
        "Unhandled API Exception | View: %s | Path: %s | Error: %s",
        view_name,
        path,
        exc,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    if settings.DEBUG:
        return Response(
            {
                "detail": "An unexpected error occurred.",
                "error_type": exc.__class__.__name__,
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(
        {"detail": "An unexpected error occurred. Please try again later."},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
