# -*- coding: utf-8 -*-

from odoo import models, fields, api

class AlfaSuratJalan(models.Model):
    _name = 'alfa.surat.jalan'
    _description = 'Surat Jalan Document'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Surat Jalan No', readonly=True, default='New', copy=False)
    wip_id = fields.Many2one('alfa.job.wip', string='Job Order', readonly=True, required=True, ondelete='cascade')
    job_name = fields.Char(related='wip_id.job_name', readonly=True, store=True)
    partner_id = fields.Many2one(related='wip_id.partner_id', string="Customer", readonly=True, store=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
    ], string='Status', default='draft', tracking=True)

    # Fields moved from Delivery Order
    no_polisi = fields.Char(string='No Polisi', tracking=True)
    jenis_kendaraan = fields.Char(string='Jenis Kendaraan', tracking=True)
    pelayaran_depo = fields.Char(string='Pelayaran / Depo Empty', tracking=True)
    stack_full_di = fields.Char(string='Stack Full Di', tracking=True)

    # Lines are now part of Surat Jalan
    surat_jalan_line_ids = fields.One2many('alfa.surat.jalan.line', 'surat_jalan_id', string='Detail Barang')
    delivery_order_id = fields.One2many('alfa.delivery.order', 'surat_jalan_id', string='Delivery Order')
    delivery_order_count = fields.Integer(compute='_compute_delivery_order_count', string="Delivery Order Count")
    
    transporter = fields.Char(string='Transporter/Driver Name')
    transporter_phone = fields.Char(string='Transporter Phone')
    
    def _compute_delivery_order_count(self):
        for rec in self:
            rec.delivery_order_count = len(rec.delivery_order_id)

    def action_view_delivery_order(self):
        self.ensure_one()
        return {
            'name': 'Delivery Order',
            'type': 'ir.actions.act_window',
            'res_model': 'alfa.delivery.order',
            'view_mode': 'tree,form',
            'domain': [('surat_jalan_id', '=', self.id)],
            'context': {'default_surat_jalan_id': self.id, 'default_wip_id': self.wip_id.id}
        }
        
    def action_confirm_and_generate_number(self):
        for sj in self:
            if sj.name == 'New' and sj.wip_id:
                # 1. Get the base number from the Job Order
                job_number = sj.wip_id.name
                if not job_number or 'JOB' not in job_number:
                    raise UserError(_("The related Job Order does not have a valid number yet."))
                
                base_sj_number = job_number.replace('JOB', 'SJ')

                # 2. Add the local counter
                # Count existing confirmed Surat Jalan for this specific Job Order
                local_count = self.env['alfa.surat.jalan'].search_count([
                    ('wip_id', '=', sj.wip_id.id),
                    ('id', '!=', sj.id),
                    ('name', '!=', 'New')
                ])
                local_counter_str = f"/{local_count + 1:02d}" # Formats the number with a leading zero (01, 02, etc.)

                # 3. Add the global counter
                global_counter_str = self.env['ir.sequence'].next_by_code('alfa.surat.jalan.global') or ''

                # 4. Combine all parts
                final_number = f"{base_sj_number}{local_counter_str}/{global_counter_str}"

                sj.write({
                    'name': final_number,
                    'state': 'confirmed'
                })
        return True

class AlfaSuratJalanLine(models.Model):
    _name = 'alfa.surat.jalan.line'
    _description = 'Surat Jalan Line'

    surat_jalan_id = fields.Many2one('alfa.surat.jalan', string='Surat Jalan Reference', required=True, ondelete='cascade')
    
    tujuan = fields.Char(string='Tujuan')
    no_container = fields.Char(string='No Container')
    jenis_barang = fields.Char(string='Jenis Barang')
    jumlah = fields.Float(string='Jumlah')
    tonase_cbm = fields.Char(string='Tonase/CBM')
    keterangan = fields.Char(string='Keterangan')