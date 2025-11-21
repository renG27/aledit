# -*- coding: utf-8 -*-

from odoo import models, fields, api

class AlfaJobQuotation(models.Model):
    _name = 'alfa.job.quotation'
    _description = 'Alfa Job Quotation'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Quotation Number', required=True, readonly=True, default='New')
    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    
    # --- FIELD BARU SESUAI PDF ---
    attn_ids = fields.Many2one('res.partner', string='ATTN')
    cc_ids = fields.Many2many('res.partner', string='CC')
    subject = fields.Char(string='Subject')
    
    # --- FIELD LAMA YANG DIPERTAHANKAN ---
    service_id = fields.Many2one('alfa.job.service', string='Service (Judul Penawaran)', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('approved', 'Approved'),
        ('cancel', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)

    # --- FIELD LAMA (description, quantity, cost) DIGANTI DENGAN INI ---
    quotation_line_ids = fields.One2many('alfa.job.quotation.line', 'quotation_id', string='Quotation Lines')

    # --- FIELD BARU UNTUK TOTAL & KETERANGAN ---
    total_amount = fields.Float(string="Total Amount", compute='_compute_total_amount', store=True)
    notes = fields.Text(string="Keterangan / Terms", 
                        default='1. FOG = Harga sudah termasuk buruh di lokasi\n'
                                '2. Harga diatas belum termasuk asuransi\n'
                                '3. Estimasi waktu dihitung pada saat berangkat dari Surabaya\n'
                                '4. Sistem Pembayaran: 2 Minggu setelah invoice asli diterima')

    # signer_name = fields.Char(string="Nama Penanda Tangan", default="Melisa")
    # signer_position = fields.Char(string="Posisi Penanda Tangan", default="Marketing")
    
    signer_name = fields.Char(string="Nama Penanda Tangan", default="Melisa")
    signer_position = fields.Char(string="Posisi Penanda Tangan", default="Marketing")
    signer_email = fields.Char(string="Email Penanda Tangan", default="melisayakobus0209@gmail.com")

    job_order_ids = fields.One2many('alfa.job.wip', 'quotation_id', string='Job Orders')
    job_order_count = fields.Integer(string='Job Order Count', compute='_compute_job_order_count')

    @api.depends('quotation_line_ids.price')
    def _compute_total_amount(self):
        """Menghitung total dari semua baris penawaran."""
        for quotation in self:
            quotation.total_amount = sum(quotation.quotation_line_ids.mapped('price'))

    def _compute_job_order_count(self):
        for quotation in self:
            quotation.job_order_count = len(quotation.job_order_ids)

    def action_send(self):
        self.write({'state': 'sent'})
        return True

    def action_approve(self):
        for quotation in self:
            if quotation.name == 'New':
                quotation.name = self.env['ir.sequence'].next_by_code('alfa.job.quotation.chatter') or 'New'

            job_cost = quotation.total_amount
            
            # ==================== INI ADALAH KODE YANG SUDAH DIPERBAIKI ====================
            description_lines = []
            for line in quotation.quotation_line_ids:
                # Cek jika 'keterangan' ada isinya, jika tidak, gunakan string kosong
                keterangan_text = line.keterangan or ''
                description_lines.append(f"- {line.tujuan}: {keterangan_text}")
            # ==============================================================================
            
            self.env['alfa.job.wip'].create({
                'partner_id': quotation.partner_id.id,
                'quotation_id': quotation.id,
                'funding_goal': job_cost,
                'job_name': quotation.service_id.name,
                'project_description': '\n'.join(description_lines),
            })
            quotation.write({'state': 'approved'})
        return True

    @api.model_create_multi
    def create(self, vals_list):
        quotations = super().create(vals_list)
        customer_tag = self.env.ref('investment_tracking_chatter.res_partner_category_customer', raise_if_not_found=False)
        if customer_tag:
            partners_to_tag = quotations.mapped('partner_id').filtered(lambda p: customer_tag.id not in p.category_id.ids)
            if partners_to_tag:
                partners_to_tag.write({'category_id': [(4, customer_tag.id)]})
        return quotations

    def write(self, vals):
        res = super().write(vals)
        if 'partner_id' in vals:
            customer_tag = self.env.ref('investment_tracking_chatter.res_partner_category_customer', raise_if_not_found=False)
            if customer_tag:
                partners_to_tag = self.mapped('partner_id').filtered(lambda p: customer_tag.id not in p.category_id.ids)
                if partners_to_tag:
                    partners_to_tag.write({'category_id': [(4, customer_tag.id)]})
        return res

# ==================== MODEL BARU UNTUK RINCIAN QUOTATION ====================
class AlfaJobQuotationLine(models.Model):
    _name = 'alfa.job.quotation.line'
    _description = 'Alfa Job Quotation Line'

    quotation_id = fields.Many2one('alfa.job.quotation', string='Quotation Reference', ondelete='cascade')
    tujuan = fields.Char(string='Tujuan')
    price = fields.Float(string='Door To Door')
    estimasi_waktu = fields.Char(string='Estimasi Waktu')
    keterangan = fields.Text(string='Keterangan')
# =======================================================================