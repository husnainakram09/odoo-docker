{
    "name": "React ERP Dashboard API",
    "version": "19.0.1.0.0",
    "category": "Productivity",
    "summary": "Custom API layer for React ERP dashboard",
    "depends": ["base", "sale", "stock", "account", "product", "web", "mail"],
    "data": [
        "security/ir.model.access.csv",
        "data/sequence.xml",
        "views/claim_views.xml",
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
