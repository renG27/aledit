# -*- coding: utf-8 -*-

from odoo import models, fields, api

class AlfaJobService(models.Model):
    _name = 'alfa.job.service'
    _description = 'Alfa Job Service'

    name = fields.Char(string='Product Name', required=True)
    product_type = fields.Selection([
        ('service', 'Service'),
        ('product', 'Storable Product')
    ], string='Product Type', default='service', required=True)
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure')
    cost = fields.Float(string='Cost')
    internal_ref = fields.Char(string='Internal Reference')

    @api.onchange('name')
    def _onchange_name_generate_ref(self):
        """
        Automatically generates an internal reference based on the
        acronym of the service name.
        """
        if self.name:
            # Splits the name by spaces and takes the first letter of each word
            acronym = ''.join(word[0] for word in self.name.split()).upper()
            self.internal_ref = acronym