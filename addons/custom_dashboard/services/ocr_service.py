import base64
import logging
import os
import re
from datetime import date

from odoo import models
from odoo.tools import config


_logger = logging.getLogger(__name__)


class DashboardOcr(models.AbstractModel):
    _name = "custom.dashboard.ocr"
    _description = "Receipt OCR Service"

    def process_upload(self, upload):
        content = upload.read()
        filename = upload.filename
        attachment = self.env["ir.attachment"].sudo().create(
            {
                "name": filename,
                "datas": base64.b64encode(content),
                "mimetype": upload.mimetype,
                "res_model": "custom.dashboard.claim",
            }
        )
        self._store_local(filename, content)
        text = self._extract_text(content, upload.mimetype)
        return {
            "text":text,
            "vendorName": self._vendor(text) or "Unknown Vendor",
            "receiptDate": self._date(text) or date.today().isoformat(),
            "totalAmount": self._amount(text, "total"),
            "taxAmount": self._amount(text, "tax"),
            "invoiceNumber": self._invoice(text),
            "attachmentId": attachment.id,
        }

    def _store_local(self, filename, content):
        root = config.get("receipt_storage_path") or "/var/lib/odoo/receipts"
        os.makedirs(root, exist_ok=True)
        safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", filename)
        with open(os.path.join(root, safe_name), "wb") as receipt:
            receipt.write(content)

    def _extract_text(self, content, mimetype):
        try:
            import pytesseract
            from PIL import Image
            from io import BytesIO

            if mimetype and mimetype.startswith("image/"):
                image = Image.open(BytesIO(content)).convert("L")
                return pytesseract.image_to_string(image)
            if mimetype == "application/pdf":
                from pdf2image import convert_from_bytes

                pages = convert_from_bytes(content, first_page=1, last_page=3)
                return "\n".join(pytesseract.image_to_string(page.convert("L")) for page in pages)
        except Exception:
            _logger.exception("Receipt OCR extraction failed")
            return ""
        return ""

    def _first_line(self, text):
        return next((line.strip() for line in text.splitlines() if line.strip()), "")

    def _vendor(self, text):
        normalized = re.sub(r"[^A-Z0-9]+", " ", text.upper())
        if re.search(r"\bMR\s*D\s*I\s*Y\b|\bMR\s*DIY\b", normalized):
            return "MR DIY"
        return self._first_line(text)

    def _date(self, text):
        match = re.search(r"(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})", text)
        if not match:
            return ""
        value = match.group(1)
        if "/" in value:
            day, month, year = value.split("/")
            return f"{year}-{month}-{day}"
        return value

    def _amount(self, text, keyword):
        if keyword.lower() == "total":
            total_patterns = [
                r"(?:grand\s+total|total\s+(?:amount|sales|due)?|amount\s+payable)\D*(?:RM|MYR)?\s*(\d+(?:[.,]\d{1,2})?)",
                r"(?:RM|MYR)\s*(\d+(?:[.,]\d{1,2})?)\s*(?:TOTAL|TTL)?",
            ]
            for pattern in total_patterns:
                match = re.search(pattern, text, flags=re.IGNORECASE)
                if match:
                    return self._to_float(match.group(1))

        pattern = rf"{keyword}\D+(?:RM|MYR)?\s*(\d+(?:[.,]\d{{1,2}})?)"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        return self._to_float(match.group(1)) if match else 0

    def _to_float(self, value):
        try:
            return float(value.replace(",", "."))
        except (AttributeError, ValueError):
            return 0

    def _invoice(self, text):
        match = re.search(r"(?:invoice|inv|receipt)[^\w]+([A-Z0-9-]+)", text, flags=re.IGNORECASE)
        return match.group(1) if match else ""
