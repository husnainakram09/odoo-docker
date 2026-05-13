from odoo import api, fields, models


class DashboardClaim(models.Model):
    _name = "custom.dashboard.claim"
    _description = "Dashboard Claim"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(default="New", copy=False, readonly=True, index=True)
    claim_type = fields.Selection(
        [("expense", "Expense Claim"), ("purchase", "Purchase Claim"), ("reimbursement", "Staff Reimbursement")],
        required=True,
        default="expense",
        index=True,
    )
    vendor_name = fields.Char(index=True)
    receipt_date = fields.Date(index=True)
    total_amount = fields.Monetary(required=True, default=0)
    tax_amount = fields.Monetary(default=0)
    invoice_number = fields.Char(index=True)
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id, required=True)
    state = fields.Selection(
        [("draft", "Draft"), ("submitted", "Submitted"), ("approved", "Approved"), ("rejected", "Rejected")],
        default="draft",
        required=True,
        tracking=True,
        index=True,
    )
    receipt_attachment_id = fields.Many2one("ir.attachment", ondelete="set null")
    ocr_payload = fields.Json()

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"].sudo()
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = sequence.next_by_code("custom.dashboard.claim") or "CLM-New"
        return super().create(vals_list)

    def action_submit(self):
        self.write({"state": "submitted"})
        return {"type": "ir.actions.client", "tag": "reload"}

    def action_approve(self):
        self.write({"state": "approved"})
        return {"type": "ir.actions.client", "tag": "reload"}

    def action_reject(self):
        self.write({"state": "rejected"})
        return {"type": "ir.actions.client", "tag": "reload"}

    def action_reset_to_draft(self):
        self.write({"state": "draft"})
        return {"type": "ir.actions.client", "tag": "reload"}

    def to_api(self):
        self.ensure_one()
        return {
            "id": self.id,
            "name": self.name,
            "type": self.claim_type,
            "vendorName": self.vendor_name or "",
            "receiptDate": self.receipt_date,
            "totalAmount": self.total_amount,
            "taxAmount": self.tax_amount,
            "invoiceNumber": self.invoice_number or "",
            "status": self.state,
        }
