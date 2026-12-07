import logging
from time import perf_counter

from django.http import JsonResponse
from django.urls import Resolver404, resolve

logger = logging.getLogger("lacrei.http")


class AccessLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = perf_counter()
        response = self.get_response(request)
        status = response.status_code
        match = request.resolver_match
        if match is None:
            try:
                match = resolve(request.path_info)
            except Resolver404:
                match = None
        route = (match.view_name or "<unnamed>") if match else "<unmatched>"
        if request.path_info.startswith("/api/") and (
            status >= 500 or (status >= 400 and response.get("Content-Type") != "application/json")
        ):
            message = {
                400: "Requisição inválida.",
                403: "Acesso negado.",
                404: "Recurso não encontrado.",
            }.get(status, "Erro interno.")
            response = JsonResponse({"detail": message}, status=status)

        level = logging.ERROR if status >= 500 else logging.INFO
        method = request.method if request.method in HTTP_METHODS else "OTHER"
        logger.log(
            level,
            "method=%s route=%s status=%s duration_ms=%.2f",
            method,
            route,
            status,
            (perf_counter() - start) * 1000,
        )
        return response


HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
