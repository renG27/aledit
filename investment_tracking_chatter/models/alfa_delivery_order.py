# -*- coding: utf-8 -*-

from odoo import models, fields, api

class AlfaDeliveryOrder(models.Model):
    _name = 'alfa.delivery.order'
    _description = 'Delivery Order for Driver'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    # --- Field Inti ---
    name = fields.Char(string='Delivery Order No', readonly=True, default='New', copy=False, index=True)
    wip_id = fields.Many2one('alfa.job.wip', string='Job Order', readonly=True, required=True, ondelete='cascade')
    surat_jalan_id = fields.Many2one('alfa.surat.jalan', string='Surat Jalan Ref', required=True)

    # --- Field Terkait dari Job Order ---
    job_name = fields.Char(related='wip_id.job_name', readonly=True, store=True)
    partner_id = fields.Many2one(related='wip_id.partner_id', string="Customer", readonly=True, store=True)
    driver_id = fields.Many2one('res.users', string="Assigned Driver", required=True, tracking=True)
    delivery_state = fields.Selection([
        ('draft', 'Draft'),
        ('ready', 'Ready for Delivery'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('failed', 'Delivery Failed'),
    ], string='Delivery Status', default='draft', tracking=True)

    
    # ==================== FIELD BARU UNTUK PELACAKAN WAKTU & BUKTI ====================
    start_delivery_time = fields.Datetime(string="Start Time", readonly=True)
    delivered_time = fields.Datetime(string="Delivered Time", readonly=True)
    delivery_proof_photo = fields.Image(string="Proof of Delivery", readonly=True)
    # ===============================================================================

    surat_jalan_attachment = fields.Image(string="Surat Jalan Attachment", readonly=True)

    # --- Tombol Aksi (DIPERBARUI UNTUK MEMANGGIL WIZARD) ---
    def action_start_transit(self):
        self.ensure_one()
        # Logika ini akan membuka wizard, yang akan kita buat nanti
        return {
            'type': 'ir.actions.act_window',
            'name': 'Start Delivery Confirmation',
            'res_model': 'alfa.delivery.start.wizard', # Nama model wizard
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_delivery_order_id': self.id}
        }

    def action_mark_delivered(self):
        self.ensure_one()
        # Logika ini akan membuka wizard upload foto
        return {
            'type': 'ir.actions.act_window',
            'name': 'Mark as Delivered',
            'res_model': 'alfa.delivery.finish.wizard', # Nama model wizard
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_delivery_order_id': self.id}
        }

    def action_mark_failed(self):
        self.write({'delivery_state': 'failed'})

    # --- Fungsi untuk Penomoran Otomatis ---
    related_vendor_bill_ids = fields.One2many(
        related='wip_id.vendor_bill_ids',
        string="Vendor Bills from Job Order"
    )

    bill_count = fields.Integer(string='Vendor Bills', compute='_compute_bill_count')
    
    surat_jalan_count = fields.Integer(compute='_compute_surat_jalan_count', string="Surat Jalan Count")

    def _compute_surat_jalan_count(self):
        for rec in self:
            rec.surat_jalan_count = 1 if rec.surat_jalan_id else 0

    def action_view_surat_jalan(self):
        self.ensure_one()
        return {
            'name': 'Surat Jalan',
            'type': 'ir.actions.act_window',
            'res_model': 'alfa.surat.jalan',
            'view_mode': 'form',
            'res_id': self.surat_jalan_id.id,
        }
    def _compute_bill_count(self):
        for delivery in self:
            delivery.bill_count = len(delivery.related_vendor_bill_ids)

    def action_view_related_bills(self):
        self.ensure_one()
        return {
            'name': 'Vendor Bills',
            'type': 'ir.actions.act_window',
            'res_model': 'alfa.project.vendor.bill',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.related_vendor_bill_ids.ids)],
            'context': {'default_wip_id': self.wip_id.id}
        }
    
    def action_confirm_and_generate_number(self):
        self.ensure_one()
        
        if self.name == 'New':
            # Get the next sequence number from ir.sequence
            new_delivery_number = self.env['ir.sequence'].next_by_code('alfa.delivery.order') or 'New'
            
            # Write all updates in a single call for efficiency
            self.write({
                'name': new_delivery_number,
                'delivery_state': 'ready',
            })
        else:
            # Still update delivery_state if already has a name (optional)
            self.write({'delivery_state': 'ready'})
        
        return True

