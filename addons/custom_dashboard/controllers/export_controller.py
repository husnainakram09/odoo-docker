import csv
import io

from odoo import fields, http
from odoo.http import request

from .base import api_route, handle_api_errors


class ExportController(http.Controller):
    @api_route("/api/reports/export/<string:report_name>")
    @handle_api_errors
    def export_csv(self, report_name, **kwargs):
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["report", "generated_by", "generated_at"])
        writer.writerow([report_name, request.env.user.name, fields.Datetime.now()])
        return request.make_response(
            output.getvalue(),
            headers=[
                ("Content-Type", "text/csv"),
                ("Content-Disposition", f"attachment; filename={report_name}.csv"),
            ],
        )
