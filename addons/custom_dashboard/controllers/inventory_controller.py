from odoo import http
from odoo.http import request

from .base import api_route, handle_api_errors, json_response


class InventoryController(http.Controller):
    @api_route("/api/inventory/products")
    @handle_api_errors
    def products(self, **kwargs):
        products = request.env["product.product"].sudo().search([("active", "=", True)], limit=200)
        payload = [
            {
                "id": product.id,
                "sku": product.default_code or "",
                "name": product.display_name,
                "category": product.categ_id.display_name,
                "warehouse": "",
                "quantity": product.qty_available,
                "reorderPoint": min(product.orderpoint_ids.mapped("product_min_qty") or [0]),
                "valuation": product.qty_available * product.standard_price,
                "lastMoveDate": product.write_date,
            }
            for product in products
        ]
        return json_response(payload)

    @api_route("/api/inventory/product/<int:product_id>")
    @handle_api_errors
    def product(self, product_id, **kwargs):
        product = request.env["product.product"].sudo().browse(product_id).exists()
        if not product:
            return json_response({"error": "Product not found"}, status=404)
        return json_response({"id": product.id, "name": product.display_name, "quantity": product.qty_available})

    @api_route("/api/inventory/movements")
    @handle_api_errors
    def movements(self, **kwargs):
        moves = request.env["stock.move"].sudo().search([], order="date desc", limit=100)
        return json_response(
            [
                {
                    "id": move.id,
                    "product": move.product_id.display_name,
                    "quantity": move.product_uom_qty,
                    "from": move.location_id.display_name,
                    "to": move.location_dest_id.display_name,
                    "date": move.date,
                    "state": move.state,
                }
                for move in moves
            ]
        )

    @api_route("/api/inventory/analytics")
    @handle_api_errors
    def analytics(self, **kwargs):
        service = request.env["custom.dashboard.analytics"].sudo()
        return json_response(
            {
                "aging": service.inventory_movement(),
                "warehouseDistribution": service.warehouse_distribution(),
                "fastMoving": service.fast_moving_products(),
                "deadStock": service.dead_stock_products(),
            }
        )
