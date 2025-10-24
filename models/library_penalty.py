# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LibraryPenalty(models.Model):
    _name = 'library.penalty'
    _description = 'Library Penalty'
    _order = 'create_date desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Penalty Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New')
    )
    borrow_id = fields.Many2one(
        'library.borrow',
        string='Borrow',
        required=True,
        help="Related borrow record"
    )
    member_id = fields.Many2one(
        'library.member',
        string='Member',
        related='borrow_id.member_id',
        store=True,
        help="Member who incurred the penalty"
    )
    book_id = fields.Many2one(
        'library.book',
        string='Book',
        related='borrow_id.book_id',
        store=True,
        help="Book related to the penalty"
    )
    amount = fields.Monetary(
        string='Penalty Amount',
        required=True,
        help="Amount of the penalty"
    )
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id,
        required=True
    )
    reason = fields.Selection([
        ('late_return', 'Late Return'),
        ('damage', 'Book Damage'),
        ('loss', 'Book Loss'),
        ('other', 'Other')
    ], string='Reason', required=True, default='late_return')
    
    # Payment fields
    paid = fields.Boolean(
        string='Paid',
        default=False,
        help="Whether the penalty has been paid"
    )
    paid_date = fields.Date(
        string='Payment Date',
        help="Date when the penalty was paid"
    )
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('credit_card', 'Credit Card'),
        ('other', 'Other')
    ], string='Payment Method', help="Method used to pay the penalty")
    
    # Additional fields
    notes = fields.Text(
        string='Notes',
        help="Additional notes about this penalty"
    )
    librarian_id = fields.Many2one(
        'res.users',
        string='Librarian',
        default=lambda self: self.env.user,
        help="Librarian handling this penalty"
    )
    
    # Computed fields
    days_overdue = fields.Integer(
        string='Days Overdue',
        related='borrow_id.days_late',
        help="Number of days the book was overdue"
    )
    is_overdue = fields.Boolean(
        string='Is Overdue',
        related='borrow_id.is_overdue',
        help="Whether the related borrow is overdue"
    )

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('library.penalty') or _('New')
        return super().create(vals)

    def action_mark_paid(self):
        """Mark penalty as paid"""
        for record in self:
            if record.paid:
                raise ValidationError(_('This penalty is already marked as paid.'))
            
            record.paid = True
            record.paid_date = fields.Date.today()

    def action_mark_unpaid(self):
        """Mark penalty as unpaid"""
        for record in self:
            if not record.paid:
                raise ValidationError(_('This penalty is already marked as unpaid.'))
            
            record.paid = False
            record.paid_date = False

    @api.constrains('amount')
    def _check_amount(self):
        for record in self:
            if record.amount < 0:
                raise ValidationError(_('Penalty amount cannot be negative.'))

