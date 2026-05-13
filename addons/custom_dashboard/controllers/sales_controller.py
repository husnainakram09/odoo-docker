from odoo import http
from odoo.http import request

from .base import api_route, handle_api_errors, json_response


class SalesController(http.Controller):
    @api_route("/api/sales/orders")
    @handle_api_errors
    def orders(self, **kwargs):
        orders = request.env["sale.order"].sudo().search([], order="date_order desc", limit=100)
        return json_response(
            [
                {
                    "id": order.id,
                    "name": order.name,
                    "customer": order.partner_id.display_name,
                    "status": "quotation" if order.state in ["draft", "sent"] else order.state,
                    "orderDate": order.date_order,
                    "total": order.amount_total,
                }
                for order in orders
            ]
        )

    @api_route("/api/sales/customers")
    @handle_api_errors
    def customers(self, **kwargs):
        partners = request.env["res.partner"].sudo().search([("customer_rank", ">", 0)], limit=100)
        return json_response([{"id": partner.id, "name": partner.display_name, "email": partner.email} for partner in partners])

    @api_route("/api/sales/analytics")
    @handle_api_errors
    def analytics(self, **kwargs):
        service = request.env["custom.dashboard.analytics"].sudo()
        return json_response(
            {
                "revenueTrend": service.sales_trend(),
                "bestProducts": service.best_selling_products(),
                "categoryDistribution": service.sales_category_distribution(),
            }
        )
