import json

from odoo import http
from odoo.http import request

from .base import json_response


class AuthController(http.Controller):
    @http.route("/api/auth/login", type="http", auth="none", csrf=False, methods=["POST"])
    def login(self, **kwargs):
        payload = json.loads(request.httprequest.data or "{}")
        db = payload.get("db") or request.session.db
        login = payload.get("login")
        password = payload.get("password")
        if not db or not login or not password:
            return json_response({"error": "db, login, and password are required"}, status=400)
        uid = request.session.authenticate(db, login, password)
        if not uid:
            return json_response({"error": "Invalid credentials"}, status=401)
        return json_response({"uid": uid, "session_id": request.session.sid, "user": {"name": request.env.user.name}})
