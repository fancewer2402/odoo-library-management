# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_library_member = fields.Boolean(
        string='Is Library Member',
        default=False,
        help="Whether this partner is a library member"
    )
    member_code = fields.Char(
        string='Member Code',
        help="Library member code"
    )
    library_member_id = fields.Many2one(
        'library.member',
        string='Library Member Record',
        help="Related library member record"
    )
    borrow_count = fields.Integer(
        string='Total Borrows',
        related='library_member_id.borrow_count',
        help="Total number of borrows by this member"
    )
    active_borrow_count = fields.Integer(
        string='Active Borrows',
        related='library_member_id.active_borrow_count',
        help="Number of currently active borrows"
    )
    penalty_amount = fields.Monetary(
        string='Total Penalties',
        related='library_member_id.penalty_amount',
        help="Total penalty amount for this member"
    )
    unpaid_penalty_amount = fields.Monetary(
        string='Unpaid Penalties',
        related='library_member_id.unpaid_penalty_amount',
        help="Unpaid penalty amount for this member"
    )

    def action_create_library_member(self):
        """Create library member record for this partner"""
        for record in self:
            if record.library_member_id:
                raise ValidationError(_('This partner already has a library member record.'))
            
            member_vals = {
                'name': record.name,
                'member_code': record.member_code or self.env['ir.sequence'].next_by_code('library.member'),
                'email': record.email,
                'phone': record.phone,
                'address': record.street,
                'partner_id': record.id,
            }
            
            member = self.env['library.member'].create(member_vals)
            record.library_member_id = member.id
            record.is_library_member = True

    def action_view_library_member(self):
        """View library member record"""
        for record in self:
            if not record.library_member_id:
                raise ValidationError(_('This partner does not have a library member record.'))
            
            return {
                'name': _('Library Member'),
                'type': 'ir.actions.act_window',
                'res_model': 'library.member',
                'res_id': record.library_member_id.id,
                'view_mode': 'form',
                'target': 'current',
            }

