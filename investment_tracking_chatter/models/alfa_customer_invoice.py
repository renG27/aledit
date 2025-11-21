# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class AlfaCustomerInvoice(models.Model):
    _name = 'alfa.customer.invoice'
    _description = 'Customer Invoice for Alfa Project'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name desc'

    # === Field Utama ===
    name = fields.Char(
        string='Invoice Number',
        required=True,
        readonly=True,
        default='New',
        copy=False
    )
    wip_id = fields.Many2one(
        'alfa.job.wip',
        string='Job Order',
        required=True,
        states={'posted': [('readonly', True)]}
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        related='wip_id.partner_id',
        store=True,
        readonly=True
    )
    
    # === Field Baru Sesuai Contoh PDF ===
    salesperson_id = fields.Many2one('res.users', string='Sales', default=lambda self: self.env.user)
    ship_to_address = fields.Text(string='Ship To Address')
    special_notes = fields.Text(string='Special Notes & Instructions')

    # ==================== KODE BARU UNTUK INFO BANK & TTD ====================
    bank_account_number = fields.Char(string='Bank Account Number', default='7221111234')
    bank_name = fields.Char(string='Bank Name', default='BCA')
    bank_account_holder = fields.Char(string='Account Holder Name', default='ALFA OMEGA SUKSES PT')
    
    signer_name = fields.Char(string='Signer Name', default='Melisa Ostine')
    signer_position = fields.Char(string='Signer Position', default='F&A MANAGER')
    # =======================================================================

    # === Field Tanggal & Keuangan (DIPERBARUI) ===
    invoice_date = fields.Date(
        string='Invoice Date',
        required=True,
        default=fields.Date.context_today,
        states={'posted': [('readonly', True)]}
    )
    due_date = fields.Date(
        string='Due Date',
        states={'posted': [('readonly', True)]}
    )
    # === TAMBAHKAN DUA FIELD BARU INI (SEBAGAI TEKS) ===
    payment_term = fields.Char(string='Payment Terms')
    condition_rate = fields.Char(string='Condition Rate')
    # ===================================================
    # Total Amount sekarang dihitung otomatis
    amount_total = fields.Float(
        string='Grand Total',
        compute='_compute_amount',
        store=True,
        tracking=True
    )
    
    # === Field Relasi ke Baris Invoice ===
    invoice_line_ids = fields.One2many('alfa.customer.invoice.line', 'invoice_id', string='Invoice Lines')
    
    # === Field Status ===
    state = fields.Selection([
        ('draft', 'Draft'),
        ('posted', 'Posted'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)

    # ==================== FIELD BARU UNTUK MELACAK PEMBAYARAN ====================
    payment_ids = fields.One2many('alfa.customer.payment', 'invoice_id', string='Payments')
    amount_paid = fields.Float(string="Amount Paid", compute='_compute_payment_amounts', store=True)
    amount_due = fields.Float(string="Amount Due", compute='_compute_payment_amounts', store=True)
    payment_count = fields.Integer(compute='_compute_payment_amounts', store=True)
    
    @api.depends('payment_ids.amount', 'payment_ids.state', 'amount_total')
    def _compute_payment_amounts(self):
        for inv in self:
            paid_payments = inv.payment_ids.filtered(lambda p: p.state == 'paid')
            inv.amount_paid = sum(paid_payments.mapped('amount'))
            inv.amount_due = inv.amount_total - inv.amount_paid
            inv.payment_count = len(paid_payments)
            # Logika untuk mengubah status secara otomatis
            if inv.state == 'posted' and inv.amount_due <= 0 and inv.amount_total > 0:
                inv.state = 'paid'
            elif inv.state == 'paid' and inv.amount_due > 0:
                inv.state = 'posted'

    # === Fungsi Compute untuk Total ===
    @api.depends('invoice_line_ids.line_total')
    def _compute_amount(self):
        """Menghitung total dari semua baris invoice."""
        for inv in self:
            inv.amount_total = sum(inv.invoice_line_ids.mapped('line_total'))

    # === Method & Tombol Aksi ===
    def action_post(self):
        if any(not inv.invoice_line_ids for inv in self):
            raise UserError(_('Please add at least one invoice line.'))
        self.write({'state': 'posted'})

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})

    def action_mark_as_paid(self):
        self.write({'state': 'paid'})
        
    def action_cancel(self):
        self.write({'state': 'cancelled'})
        
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('alfa.customer.invoice') or 'New'
        return super(AlfaCustomerInvoice, self).create(vals_list)
    
    @api.onchange('wip_id')
    def _onchange_wip_id_populate_lines(self):
        """
        Automatically populates the invoice lines based on the selected Job Order's
        source quotation details.
        """
        if not self.wip_id or not self.wip_id.quotation_id:
            return

        # Clear any existing lines to avoid duplicates if the Job Order is changed
        self.invoice_line_ids = [(5, 0, 0)]
        
        lines_to_create = []
        for line in self.wip_id.quotation_id.quotation_line_ids:
            # 1. Combine Tujuan, Keterangan, and Estimasi Waktu into one description string
            description_parts = []
            if line.tujuan:
                description_parts.append(f"Pengiriman ke {line.tujuan}")
            if line.keterangan:
                description_parts.append(line.keterangan)
            if line.estimasi_waktu:
                description_parts.append(f"(Estimasi: {line.estimasi_waktu})")
            
            description = " - ".join(description_parts)

            # 2. Prepare the new invoice line with the 'Door to Door' price as the Unit Price
            lines_to_create.append((0, 0, {
                'name': description,
                'quantity': 1.0,
                'unit_price': line.price,
            }))
        
        # 3. Create all the new lines in the invoice
        if lines_to_create:
            self.invoice_line_ids = lines_to_create

# ==================== MODEL BARU UNTUK BARIS INVOICE ====================
class AlfaCustomerInvoiceLine(models.Model):
    _name = 'alfa.customer.invoice.line'
    _description = 'Customer Invoice Line'

    invoice_id = fields.Many2one('alfa.customer.invoice', string='Invoice Reference', required=True, ondelete='cascade')
    
    name = fields.Text(string='Description', required=True)
    quantity = fields.Float(string='Qty', default=1.0)
    unit_price = fields.Float(string='Unit Price')
    
    line_total = fields.Float(string='Line Total', compute='_compute_line_total', store=True)

    @api.depends('quantity', 'unit_price')
    def _compute_line_total(self):
        for line in self:
            line.line_total = line.quantity * line.unit_price
# =======================================================================