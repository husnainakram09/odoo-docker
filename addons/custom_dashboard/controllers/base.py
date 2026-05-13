import json
from functools import wraps

from odoo import http
from odoo.http import request


def json_response(payload, status=200):
    return request.make_response(
        json.dumps(payload, default=str),
        headers=[("Content-Type", "application/json")],
        status=status,
    )


def api_route(route, **kwargs):
    defaults = {"type": "http", "auth": "public", "csrf": False, "methods": ["GET"]}
    defaults.update(kwargs)
    return http.route(route, **defaults)


def handle_api_errors(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            request.env.cr.rollback()
            return json_response({"error": str(exc)}, status=500)

    return wrapper
