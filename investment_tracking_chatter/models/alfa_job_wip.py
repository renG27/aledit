# -*- coding: utf-8 -*-
import logging
from odoo.exceptions import ValidationError
from odoo import models, fields, api, _

_logger = logging.getLogger(__name__)

class AlfaJobWIP(models.Model):
    _name = 'alfa.job.wip'
    _description = 'Alfa Work In Progress (Chatter)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    company_id = fields.Many2one('res.company', string='Company', required=True, default=lambda self: self.env.company)
    name = fields.Char(string='Job Order Number', required=True, readonly=True, default='New')
    
    job_name = fields.Char(string="Job Name", store=True, readonly=True)
    project_description = fields.Char(string="Project Description", store=True, readonly=True)
    
    partner_id = fields.Many2one('res.partner', string='Customer')
    quotation_id = fields.Many2one('alfa.job.quotation', string='Source Quotation')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('closed', 'Closed'),
    ], string='Status', default='draft', tracking=True)

    funding_goal = fields.Float(string="Funding Goal", readonly=True, tracking=True)
    funding_amount = fields.Float(string='Total Paid Funding', compute='_compute_totals', store=True, readonly=True)
    funding_ids = fields.One2many('alfa.investor.funding', 'wip_id', string='Funding Transactions')
    funding_count = fields.Integer(compute='_compute_totals', store=True)
    vendor_bill_ids = fields.One2many('alfa.project.vendor.bill', 'wip_id', string='Vendor Bills')
    bill_count = fields.Integer(string='Paid Bill Count', compute='_compute_totals', store=True)
    total_bill_amount = fields.Float(string="Total Paid Billed", compute='_compute_totals', store=True, readonly=True)
    
    delivery_order_ids = fields.One2many('alfa.delivery.order', 'wip_id', string='Delivery Orders')
    delivery_order_count = fields.Integer(compute='_compute_delivery_order_count', string="Delivery Count")

    invoice_ids = fields.One2many('alfa.customer.invoice', 'wip_id', string='Customer Invoices')
    invoice_count = fields.Integer(string='Invoices', compute='_compute_invoice_count')

    total_paid_invoice_amount = fields.Float(string="Total Paid Invoice", compute='_compute_paid_invoice_amount', store=True, readonly=True)

    surat_jalan_ids = fields.One2many('alfa.surat.jalan', 'wip_id', string='Surat Jalan')
    surat_jalan_count = fields.Integer(compute='_compute_surat_jalan_count', string="Surat Jalan Count")

    def _compute_surat_jalan_count(self):
        for rec in self:
            rec.surat_jalan_count = len(rec.surat_jalan_ids)

    def action_view_surat_jalan(self):
        self.ensure_one()
        return {
            'name': 'Surat Jalan',
            'type': 'ir.actions.act_window',
            'res_model': 'alfa.surat.jalan',
            'view_mode': 'tree,form',
            'domain': [('wip_id', '=', self.id)],
            'context': {'default_wip_id': self.id}
        }
    def _compute_invoice_count(self):
        for job in self:
            job.invoice_count = len(job.invoice_ids)
            
    def action_view_invoices(self):
        self.ensure_one()
        return {
            'name': 'Customer Invoices',
            'type': 'ir.actions.act_window',
            'res_model': 'alfa.customer.invoice',
            'view_mode': 'tree,form',
            'domain': [('wip_id', '=', self.id)],
            'context': {'default_wip_id': self.id}
        }

    def _compute_delivery_order_count(self):
        for rec in self:
            rec.delivery_order_count = len(rec.delivery_order_ids)
    
    # --- DECORATOR @api.depends SUDAH DIPERBARUI (customer_payment_ids DIHAPUS) ---
    @api.depends(
        'funding_ids.state', 'funding_ids.amount',
        'vendor_bill_ids.state', 'vendor_bill_ids.amount'
    )
    def _compute_totals(self):
        for wip in self:
            paid_funding = wip.funding_ids.filtered(lambda f: f.state == 'paid')
            paid_bills = wip.vendor_bill_ids.filtered(lambda b: b.state == 'paid')
            wip.funding_amount = sum(paid_funding.mapped('amount'))
            wip.funding_count = len(paid_funding)
            wip.total_bill_amount = sum(paid_bills.mapped('amount'))
            wip.bill_count = len(paid_bills)
    
    @api.depends('invoice_ids.state', 'invoice_ids.amount_total')
    def _compute_paid_invoice_amount(self):
        for wip in self:
            paid_invoices = wip.invoice_ids.filtered(lambda inv: inv.state == 'paid')
            wip.total_paid_invoice_amount = sum(paid_invoices.mapped('amount_total'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('alfa.job.wip.chatter') or 'New'
        return super(AlfaJobWIP, self).create(vals_list)

    def action_start_job(self):
        self.write({'state': 'in_progress'})
        return True

    def action_finish_job(self):
        self.write({'state': 'done'})

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})

    def action_view_delivery_orders(self):
        self.ensure_one()
        return {
            'name': 'Delivery Order',
            'type': 'ir.actions.act_window',
            'res_model': 'alfa.delivery.order',
            'view_mode': 'tree,form',
            'domain': [('wip_id', '=', self.id)],
            'context': {'default_wip_id': self.id}
        }