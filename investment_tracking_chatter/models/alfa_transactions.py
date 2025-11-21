# -*- coding: utf-8 -*-

from odoo import models, fields, api

class AlfaProjectVendorBill(models.Model):
    _name = 'alfa.project.vendor.bill'
    _description = 'Alfa Project Vendor Bill'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Bill Reference", required=True, readonly=True, default='New')
    wip_id = fields.Many2one('alfa.job.wip', string='Job Order')
    
    # MODIFIED FIELD: Changed from vendor_name to a proper relational field
    partner_id = fields.Many2one('res.partner', string='Vendor', required=True)

    amount = fields.Float(string="Amount")
    date = fields.Date(string="Date", default=fields.Date.context_today)
    detail = fields.Text(string="Detail")
    state = fields.Selection([('draft', 'Draft'), ('paid', 'Paid')], string="Status", default='draft', readonly=True, tracking=True)
    payment_proof = fields.Binary(string="Payment Proof")
    job_name = fields.Char(related='wip_id.job_name', string="Job Name", readonly=True, store=True)


    def action_mark_as_paid(self):
        self.write({'state': 'paid'})

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('alfa.project.vendor.bill') or 'New'
        
        bills = super().create(vals_list)
        vendor_tag = self.env.ref('investment_tracking_chatter.res_partner_category_vendor', raise_if_not_found=False)
        if vendor_tag:
            partners_to_tag = bills.mapped('partner_id').filtered(lambda p: vendor_tag.id not in p.category_id.ids)
            if partners_to_tag:
                partners_to_tag.write({'category_id': [(4, vendor_tag.id)]})
        return bills

    def write(self, vals):
        res = super().write(vals)
        if 'partner_id' in vals:
            vendor_tag = self.env.ref('investment_tracking_chatter.res_partner_category_vendor', raise_if_not_found=False)
            if vendor_tag:
                partners_to_tag = self.mapped('partner_id').filtered(lambda p: vendor_tag.id not in p.category_id.ids)
                if partners_to_tag:
                    partners_to_tag.write({'category_id': [(4, vendor_tag.id)]})
        return res
    
class AlfaCustomerPayment(models.Model):
    _name = 'alfa.customer.payment'
    _description = 'Alfa Customer Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Payment Reference", required=True, readonly=True, default='New')
    
    # === PERUBAHAN UTAMA DI SINI ===
    invoice_id = fields.Many2one('alfa.customer.invoice', string='Customer Invoice', required=True)
    partner_id = fields.Many2one(related='invoice_id.partner_id', string="Customer", readonly=True, store=True)
    job_name = fields.Char(related='invoice_id.wip_id.job_name', string="Job Name", readonly=True, store=True)
    
    payment_date = fields.Date(string="Payment Date", default=fields.Date.context_today, required=True)
    amount = fields.Float(string="Amount")
    detail = fields.Text(string="Payment Details")
    state = fields.Selection([('draft', 'Draft'), ('paid', 'Paid')], string="Status", default='draft', readonly=True, tracking=True)
    transfer_proof = fields.Binary(string="Transfer Proof")

    def action_mark_as_paid(self):
        self.write({'state': 'paid'})
        # Secara otomatis memicu perhitungan ulang di invoice terkait
        self.mapped('invoice_id')._compute_payment_amounts()

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})
        self.mapped('invoice_id')._compute_payment_amounts()

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('alfa.customer.payment') or 'New'
        return super(AlfaCustomerPayment, self).create(vals)