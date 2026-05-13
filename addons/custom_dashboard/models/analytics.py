from collections import defaultdict

from odoo import models


class DashboardAnalytics(models.AbstractModel):
    _name = "custom.dashboard.analytics"
    _description = "Dashboard Analytics Service"

    def sales_trend(self):
        self.env.cr.execute(
            """
            SELECT to_char(date_order, 'Mon') AS name, SUM(amount_total) AS revenue, COUNT(*) AS sales
            FROM sale_order
            WHERE state IN ('sale', 'done')
            GROUP BY date_trunc('month', date_order), to_char(date_order, 'Mon')
            ORDER BY date_trunc('month', date_order)
            LIMIT 12
            """
        )
        return [dict(row) for row in self.env.cr.dictfetchall()]

    def inventory_movement(self):
        self.env.cr.execute(
            """
            SELECT to_char(date, 'IW') AS name,
                   SUM(CASE WHEN location_dest.usage = 'internal' THEN product_uom_qty ELSE 0 END) AS "stockIn",
                   SUM(CASE WHEN location_src.usage = 'internal' THEN product_uom_qty ELSE 0 END) AS "stockOut"
            FROM stock_move move
            LEFT JOIN stock_location location_src ON location_src.id = move.location_id
            LEFT JOIN stock_location location_dest ON location_dest.id = move.location_dest_id
            WHERE move.state = 'done'
            GROUP BY date_trunc('week', date), to_char(date, 'IW')
            ORDER BY date_trunc('week', date)
            LIMIT 12
            """
        )
        return [dict(row) for row in self.env.cr.dictfetchall()]

    def warehouse_distribution(self):
        warehouses = self.env["stock.warehouse"].search([])
        data = []
        for warehouse in warehouses:
            quants = self.env["stock.quant"].search([("location_id", "child_of", warehouse.view_location_id.id)])
            data.append({"name": warehouse.name, "value": sum(quants.mapped("quantity"))})
        return data

    def fast_moving_products(self):
        grouped = defaultdict(float)
        moves = self.env["stock.move"].search([("state", "=", "done")], limit=500)
        for move in moves:
            grouped[move.product_id.display_name] += move.product_uom_qty
        return [{"name": name, "quantity": qty} for name, qty in sorted(grouped.items(), key=lambda item: item[1], reverse=True)[:10]]

    def dead_stock_products(self):
        products = self.env["product.product"].search([("qty_available", ">", 0)], limit=200)
        return [{"id": product.id, "name": product.display_name, "quantity": product.qty_available} for product in products if not product.sales_count][:10]

    def best_selling_products(self):
        self.env.cr.execute(
            """
            SELECT template.name->>'en_US' AS name, SUM(line.product_uom_qty) AS quantity
            FROM sale_order_line line
            JOIN sale_order sale ON sale.id = line.order_id
            JOIN product_product product ON product.id = line.product_id
            JOIN product_template template ON template.id = product.product_tmpl_id
            WHERE sale.state IN ('sale', 'done')
            GROUP BY template.name
            ORDER BY quantity DESC
            LIMIT 10
            """
        )
        return [dict(row) for row in self.env.cr.dictfetchall()]

    def sales_category_distribution(self):
        self.env.cr.execute(
            """
            SELECT category.name AS name, SUM(line.price_total) AS value
            FROM sale_order_line line
            JOIN sale_order sale ON sale.id = line.order_id
            JOIN product_product product ON product.id = line.product_id
            JOIN product_template template ON template.id = product.product_tmpl_id
            JOIN product_category category ON category.id = template.categ_id
            WHERE sale.state IN ('sale', 'done')
            GROUP BY category.name
            ORDER BY value DESC
            LIMIT 8
            """
        )
        return [dict(row) for row in self.env.cr.dictfetchall()]
