from odoo import fields
from odoo import http
from odoo.http import request

from .base import api_route, handle_api_errors, json_response


class DashboardController(http.Controller):
    @api_route("/api/dashboard/summary")
    @handle_api_errors
    def summary(self, **kwargs):
        SaleOrder = request.env["sale.order"].sudo()
        AccountMove = request.env["account.move"].sudo()
        StockQuant = request.env["stock.quant"].sudo()
        Claim = request.env["custom.dashboard.claim"].sudo()

        month_start = fields.Date.today().replace(day=1)
        confirmed_sales = [("state", "in", ["sale", "done"])]
        invoices = [("move_type", "=", "out_invoice"), ("state", "=", "posted")]
        quants = StockQuant.search([("product_id.type", "=", "product")])

        return json_response(
            {
                "totalRevenue": sum(AccountMove.search(invoices).mapped("amount_total_signed")),
                "monthlySales": sum(SaleOrder.search(confirmed_sales + [("date_order", ">=", month_start)]).mapped("amount_total")),
                "pendingOrders": SaleOrder.search_count([("state", "in", ["draft", "sent"])]),
                "inventoryValue": sum(q.inventory_value for q in quants if hasattr(q, "inventory_value")),
                "lowStockProducts": request.env["product.product"].sudo().search_count([("qty_available", "<=", 5)]),
                "totalClaims": Claim.search_count([]),
            }
        )

    @api_route("/api/dashboard/sales-chart")
    @handle_api_errors
    def sales_chart(self, **kwargs):
        data = request.env["custom.dashboard.analytics"].sudo().sales_trend()
        return json_response(data)

    @api_route("/api/dashboard/inventory-chart")
    @handle_api_errors
    def inventory_chart(self, **kwargs):
        data = request.env["custom.dashboard.analytics"].sudo().inventory_movement()
        return json_response(data)
