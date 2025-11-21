# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class AlfaDeliveryStartWizard(models.TransientModel):
    _name = 'alfa.delivery.start.wizard'
    _description = 'Wizard to Confirm Start of Delivery'

    delivery_order_id = fields.Many2one('alfa.delivery.order', string="Delivery Order", readonly=True)
    surat_jalan_attachment = fields.Image(string="Upload Foto Surat Jalan", required=True)

    def action_confirm_start(self):
        """
        Aksi ini dipanggil saat tombol 'Konfirmasi & Mulai' di pop-up diklik.
        """
        self.ensure_one()
        if not self.surat_jalan_attachment:
            raise UserError(_("Anda wajib mengunggah file Surat Jalan sebelum memulai."))
            
        if self.delivery_order_id:
            self.delivery_order_id.write({
                'delivery_state': 'in_transit',
                'start_delivery_time': fields.Datetime.now(),
                'surat_jalan_attachment': self.surat_jalan_attachment,
            })
        return {'type': 'ir.actions.act_window_close'}


class AlfaDeliveryFinishWizard(models.TransientModel):
    _name = 'alfa.delivery.finish.wizard'
    _description = 'Wizard to Finish Delivery with Proof'

    delivery_order_id = fields.Many2one('alfa.delivery.order', string="Delivery Order", readonly=True)
    delivery_proof_photo = fields.Image(string="Upload Bukti Pengiriman", required=True)

    def action_confirm_finish(self):
        """
        Aksi ini dipanggil saat tombol 'Selesaikan Pengiriman' di pop-up diklik.
        """
        self.ensure_one()
        if not self.delivery_proof_photo:
            raise UserError(_("Anda wajib mengunggah foto bukti pengiriman sebelum menyelesaikan."))
            
        if self.delivery_order_id:
            self.delivery_order_id.write({
                'delivery_state': 'delivered',
                'delivered_time': fields.Datetime.now(),
                'delivery_proof_photo': self.delivery_proof_photo
            })
        return {'type': 'ir.actions.act_window_close'}