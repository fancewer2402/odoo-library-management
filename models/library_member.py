# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LibraryMember(models.Model):
    _name = 'library.member'
    _description = 'Library Member'
    _order = 'name'
    _rec_name = 'name'

    name = fields.Char(
        string='Full Name',
        required=True,
        help="Full name of the member"
    )
    member_code = fields.Char(
        string='Member Code',
        required=True,
        help="Unique member identification code"
    )
    email = fields.Char(
        string='Email',
        help="Email address of the member"
    )
    phone = fields.Char(
        string='Phone',
        help="Phone number of the member"
    )
    address = fields.Text(
        string='Address',
        help="Address of the member"
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Related Partner',
        help="Related Odoo partner record"
    )
    is_active = fields.Boolean(
        string='Active',
        default=True,
        help="Whether the member is active"
    )
    join_date = fields.Date(
        string='Join Date',
        default=fields.Date.today,
        help="Date when the member joined"
    )
    
    # Computed fields
    borrow_count = fields.Integer(
        string='Total Borrows',
        compute='_compute_borrow_count',
        store=True,
        help="Total number of borrows by this member"
    )
    active_borrow_count = fields.Integer(
        string='Active Borrows',
        compute='_compute_active_borrow_count',
        store=True,
        help="Number of currently active borrows"
    )
    penalty_amount = fields.Monetary(
        string='Total Penalties',
        compute='_compute_penalty_amount',
        store=True,
        help="Total penalty amount for this member"
    )
    unpaid_penalty_amount = fields.Monetary(
        string='Unpaid Penalties',
        compute='_compute_penalty_amount',
        store=True,
        help="Unpaid penalty amount for this member"
    )
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id,
        required=True
    )
    
    # Related fields
    borrow_ids = fields.One2many(
        'library.borrow',
        'member_id',
        string='Borrows'
    )
    reservation_ids = fields.One2many(
        'library.reservation',
        'member_id',
        string='Reservations'
    )

    _sql_constraints = [
        ('member_code_uniq', 'unique (member_code)', 'The member code must be unique!'),
    ]

    @api.depends('borrow_ids')
    def _compute_borrow_count(self):
        for record in self:
            record.borrow_count = len(record.borrow_ids)

    @api.depends('borrow_ids.state')
    def _compute_active_borrow_count(self):
        for record in self:
            record.active_borrow_count = len(record.borrow_ids.filtered(lambda b: b.state == 'borrowed'))

    @api.depends('borrow_ids.penalty_amount', 'borrow_ids.state')
    def _compute_penalty_amount(self):
        for record in self:
            total_penalty = sum(record.borrow_ids.mapped('penalty_amount'))
            unpaid_penalty = sum(
                record.borrow_ids.filtered(lambda b: b.state == 'returned' and b.penalty_amount > 0).mapped('penalty_amount')
            )
            record.penalty_amount = total_penalty
            record.unpaid_penalty_amount = unpaid_penalty

    @api.constrains('email')
    def _check_email(self):
        for record in self:
            if record.email and '@' not in record.email:
                raise ValidationError(_('Please enter a valid email address.'))

    @api.model
    def create(self, vals):
        if not vals.get('member_code'):
            vals['member_code'] = self.env['ir.sequence'].next_by_code('library.member') or 'NEW'
        return super().create(vals)

    def action_view_borrows(self):
        """Action to view all borrows for this member"""
        return {
            'name': _('Borrows'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'tree,form',
            'domain': [('member_id', '=', self.id)],
            'context': {'default_member_id': self.id},
        }

    def action_view_reservations(self):
        """Action to view all reservations for this member"""
        return {
            'name': _('Reservations'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.reservation',
            'view_mode': 'tree,form',
            'domain': [('member_id', '=', self.id)],
            'context': {'default_member_id': self.id},
        }

