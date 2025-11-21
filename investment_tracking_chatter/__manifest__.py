# -*- coding: utf-8 -*-
{
    'name': "Investment Tracking (Chatter Version)",
    'summary': "A simplified module to track projects using the chatter.",
    'description': "A custom module for an investor to track projects.",
    'author': "PT Alfa",
    'category': 'Services/Project',
    'version': '16.0.1.0.0',
    'depends': ['base', 'mail', 'uom'],

    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/ir_sequence.xml',
        'data/res_partner_category_data.xml',

        # 2. Report Files (Struktur BARU dan BERSIH)
        'report/alfa_invoice_report.xml',
        'report/alfa_invoice_template.xml',
        'report/alfa_surat_jalan_report.xml',
        'report/alfa_surat_jalan_template.xml',
        'report/alfa_job_order_report.xml',
        'report/alfa_job_order_template.xml',
        'report/alfa_quotation_report.xml',
        'report/alfa_quotation_template.xml',
        
        # --- URUTAN DIPERBAIKI ---
        # Definisi actions dimuat terlebih dahulu
        'views/investor_funding_views.xml',
        'views/vendor_bill_views.xml',
        'views/customer_payment_views.xml',
        'views/customer_invoice_views.xml',
        
        # View yang menggunakan actions di atas
        'views/job_wip_views.xml',
        
        # Sisa views
        'views/job_service_views.xml',
        'views/job_quotation_views.xml',
        'views/delivery_wizard_views.xml',
        'views/delivery_order_views.xml',
        'views/surat_jalan_views.xml',
        'views/funding_category_views.xml',
        'views/res_partner_actions.xml',
        'views/menus.xml',
    ],

    'installable': True,
    'application': True,
    'auto_install': False,
}