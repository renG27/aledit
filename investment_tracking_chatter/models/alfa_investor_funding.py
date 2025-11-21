# -*- coding: utf-8 -*-

from odoo import models, fields, api

class AlfaInvestorFunding(models.Model):
    _name = 'alfa.investor.funding'
    _description = 'Alfa Investor Funding Transaction'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Transaction Reference", required=True, readonly=True, default='New')
    wip_id = fields.Many2one('alfa.job.wip', string='Job Order', required=True)
    investor_id = fields.Many2one('res.partner', string='Investor', required=True)
    category_id = fields.Many2one('alfa.funding.category', string='Funding Category')
    amount = fields.Float(string="Amount")
    transaction_date = fields.Date(string="Date", default=fields.Date.context_today)
    detail = fields.Text(string="Fund Detail")
    state = fields.Selection([('draft', 'Draft'), ('paid', 'Paid')], string="Status", default='draft', readonly=True, tracking=True)
    payment_proof = fields.Binary(string="Payment Proof")

    # Add this new field
    job_name = fields.Char(related='wip_id.job_name', string="Job Name", readonly=True, store=True)

    def action_mark_as_paid(self):
        self.write({'state': 'paid'})

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})

# START OF NEW AUTOMATION CODE
    @api.model_create_multi
    def create(self, vals_list):
        # Let Odoo create the funding records first
        records = super().create(vals_list)
        
        investor_group = self.env.ref('investment_tracking_chatter.group_investment_investor', raise_if_not_found=False)
        
        for rec in records:
            # Assign a unique sequence number if needed
            if rec.name == 'New':
                rec.name = self.env['ir.sequence'].next_by_code('alfa.investor.funding') or 'New'
            
            # Check if the investor contact has a linked user
            if rec.investor_id and not rec.investor_id.user_ids:
                # If no user exists, create one
                new_user = self.env['res.users'].sudo().create({
                    'name': rec.investor_id.name,
                    'partner_id': rec.investor_id.id,
                    'login': rec.investor_id.email or f"{rec.investor_id.name.replace(' ', '_')}_{rec.id}",
                    'groups_id': [(4, investor_group.id)] if investor_group else [],
                })
                # Odoo automatically links the new user to the partner, so no extra write is needed.
                
            elif rec.investor_id and rec.investor_id.user_ids:
                # If a user already exists, just add them to the group if they aren't already in it
                if investor_group:
                    users_to_add = rec.investor_id.user_ids.filtered(lambda u: investor_group not in u.groups_id)
                    if users_to_add:
                        investor_group.sudo().users = [(4, user.id) for user in users_to_add]
        
        return records
    # END OF NEW AUTOMATION CODE

    def write(self, vals):
        # Perform the write operation first
        res = super(AlfaInvestorFunding, self).write(vals)

        # If the investor was changed, update the group
        if 'investor_id' in vals:
            investor_group = self.env.ref('investment_tracking_chatter.group_investment_investor', raise_if_not_found=False)
            if investor_group:
                for funding in self:
                    if funding.investor_id and funding.investor_id.user_ids:
                        users_to_add = funding.investor_id.user_ids.filtered(lambda u: investor_group not in u.groups_id)
                        if users_to_add:
                            investor_group.sudo().write({'users': [(4, user.id) for user in users_to_add]})
        return res
    # END OF CORRECTED CODE