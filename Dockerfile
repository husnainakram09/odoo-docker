FROM odoo:19.0
USER root
RUN pip3 install --break-system-packages pytesseract Pillow pdf2image openpyxl reportlab
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr poppler-utils && rm -rf /var/lib/apt/lists/*
USER odoo
