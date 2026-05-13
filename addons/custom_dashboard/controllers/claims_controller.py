import json

from odoo import http
from odoo.http import request

from .base import api_route, handle_api_errors, json_response


class ClaimsController(http.Controller):
    @api_route("/api/claims/create", methods=["POST"])
    @handle_api_errors
    def create(self, **kwargs):
        payload = json.loads(request.httprequest.data or "{}")
        claim = request.env["custom.dashboard.claim"].sudo().create(
            {
                "claim_type": payload.get("type", "expense"),
                "vendor_name": payload.get("vendorName"),
                "receipt_date": payload.get("receiptDate"),
                "total_amount": payload.get("totalAmount", 0),
                "tax_amount": payload.get("taxAmount", 0),
                "invoice_number": payload.get("invoiceNumber"),
                "state": payload.get("status", "draft"),
            }
        )
        return json_response(claim.to_api())

    @api_route("/api/claims/list")
    @handle_api_errors
    def list(self, **kwargs):
        claims = request.env["custom.dashboard.claim"].sudo().search([], order="create_date desc", limit=200)
        return json_response([claim.to_api() for claim in claims])

    @api_route("/api/claims/upload", methods=["POST"])
    @handle_api_errors
    def upload(self, **kwargs):
        upload = request.httprequest.files.get("receipt")
        if not upload:
            return json_response({"error": "receipt file is required"}, status=400)
        result = request.env["custom.dashboard.ocr"].sudo().process_upload(upload)
        return json_response(result)

    @api_route("/api/claims/<int:claim_id>")
    @handle_api_errors
    def detail(self, claim_id, **kwargs):
        claim = request.env["custom.dashboard.claim"].sudo().browse(claim_id).exists()
        if not claim:
            return json_response({"error": "Claim not found"}, status=404)
        return json_response(claim.to_api())
