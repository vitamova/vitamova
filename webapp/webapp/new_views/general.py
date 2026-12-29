import logging

from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
import vitalib

logger = logging.getLogger(__name__)


@never_cache
@require_http_methods(["GET", "POST"])
def prepare(request):
    status = vitalib.Database.Status(connection)
    if request.method == "POST":
        try:
            if status.start().get("status") == "ok":
                return JsonResponse({"status": "ok", "message": "Database is ready."})
        except Exception:
            logger.exception("Database readiness check failed")
        return JsonResponse(
            {"status": "error", "error": "Database is not ready."}, status=503
        )

    # The same path is used by Django and the waiting page's JavaScript.
    target = request.GET.get("redirect_uri", "/").strip()
    if not (
        target.startswith("/")
        and not target.startswith("//")
        and "\\" not in target
        and not any(ord(c) < 32 for c in target)
        and url_has_allowed_host_and_scheme(target, allowed_hosts=set())
    ):
        target = "/"

    if status.get():
        return redirect(target)
    return render(request, "general/prepare.html", {"redirect_uri": target})
