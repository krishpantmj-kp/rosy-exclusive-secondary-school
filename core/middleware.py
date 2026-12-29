import threading
from django.utils.deprecation import MiddlewareMixin

_thread_locals = threading.local()


def get_current_user():
    return getattr(_thread_locals, "user", None)


def get_current_ip():
    return getattr(_thread_locals, "ip", None)


class AuditContextMiddleware(MiddlewareMixin):
    """Captures request user and IP for automated CMS audit logging."""

    def process_request(self, request):
        _thread_locals.user = getattr(request, "user", None)
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        _thread_locals.ip = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")

    def process_response(self, request, response):
        _thread_locals.user = None
        _thread_locals.ip = None
        return response


class SecurityHeadersMiddleware(MiddlewareMixin):
    """Adds Fortune-500 grade HTTP security headers."""

    def process_response(self, request, response):
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=(), payment=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        script_src = "script-src 'self' 'unsafe-inline'"
        if request.path.startswith("/admin/"):
            script_src = "script-src 'self' 'unsafe-inline' 'unsafe-eval'"
        csp = (
            "default-src 'self'; "
            f"{script_src}; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            "img-src 'self' data: blob: https:; "
            "connect-src 'self'; "
            "frame-src 'self' https://maps.google.com https://www.google.com; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self';"
        )
        response.setdefault("Content-Security-Policy", csp)
        return response
