# -*- coding: utf-8 -*-

from odoo import models, fields, api

class AlfaFundingCategory(models.Model):
    _name = 'alfa.funding.category'
    _description = 'Funding Category'
    _order = 'name'

    name = fields.Char(string='Category Name', required=True)
    description = fields.Text(string='Description')

    # --- ADD THESE NEW FIELDS ---
    funding_ids = fields.One2many('alfa.investor.funding', 'category_id', string='Funding Transactions')
    total_funding = fields.Float(string='Total Funding Amount', compute='_compute_total_funding', store=True)

    @api.depends('funding_ids.amount', 'funding_ids.state')
    def _compute_total_funding(self):
        for category in self:
            # We will only sum transactions that are marked as 'paid'
            paid_fundings = category.funding_ids.filtered(lambda f: f.state == 'paid')
            category.total_funding = sum(paid_fundings.mapped('amount'))
    # --- END OF NEW CODE ---