# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta, date


class LibraryBorrow(models.Model):
    _name = 'library.borrow'
    _description = 'Library Borrow'
    _order = 'borrow_date desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Borrow Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New')
    )
    book_id = fields.Many2one(
        'library.book',
        string='Book',
        required=True,
        help="Book to be borrowed"
    )
    member_id = fields.Many2one(
        'library.member',
        string='Member',
        required=True,
        help="Member borrowing the book"
    )
    borrow_date = fields.Datetime(
        string='Borrow Date',
        default=fields.Datetime.now,
        required=True,
        help="Date when the book was borrowed"
    )
    due_date = fields.Date(
        string='Due Date',
        required=True,
        help="Date when the book should be returned"
    )
    return_date = fields.Date(
        string='Return Date',
        help="Actual date when the book was returned"
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('requested', 'Requested'),
        ('approved', 'Approved'),
        ('borrowed', 'Borrowed'),
        ('returned', 'Returned'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='draft', required=True, tracking=True)
    
    # Extension fields
    extend_count = fields.Integer(
        string='Extension Count',
        default=0,
        help="Number of times this borrow has been extended"
    )
    max_extend = fields.Integer(
        string='Max Extensions',
        default=3,
        help="Maximum number of extensions allowed"
    )
    
    # Damage and penalty fields
    damage_percent = fields.Float(
        string='Damage Percentage',
        default=0.0,
        help="Percentage of damage to the book (0-100)"
    )
    penalty_amount = fields.Monetary(
        string='Penalty Amount',
        compute='_compute_penalty_amount',
        store=True,
        help="Penalty amount for late return or damage"
    )
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id,
        required=True
    )
    
    # Additional fields
    notes = fields.Text(
        string='Notes',
        help="Additional notes about this borrow"
    )
    librarian_id = fields.Many2one(
        'res.users',
        string='Librarian',
        default=lambda self: self.env.user,
        help="Librarian handling this borrow"
    )
    
    # Computed fields
    days_late = fields.Integer(
        string='Days Late',
        compute='_compute_days_late',
        store=True,
        help="Number of days the book is overdue"
    )
    can_extend = fields.Boolean(
        string='Can Extend',
        compute='_compute_can_extend',
        help="Whether this borrow can be extended"
    )
    is_overdue = fields.Boolean(
        string='Is Overdue',
        compute='_compute_is_overdue',
        help="Whether this borrow is overdue"
    )

    @api.depends('return_date', 'due_date', 'state')
    def _compute_penalty_amount(self):
        for record in self:
            penalty = 0.0
            if record.state == 'returned' and record.return_date and record.due_date:
                if record.return_date > record.due_date:
                    days_late = (record.return_date - record.due_date).days
                    # Get penalty per day from system parameters
                    penalty_per_day = float(
                        self.env['ir.config_parameter'].sudo().get_param(
                            'library.penalty_per_day', '3000'
                        )
                    )
                    penalty = days_late * penalty_per_day
            
            # Add damage penalty if any
            if record.damage_percent > 0:
                damage_penalty = (record.damage_percent / 100) * record.book_id.price
                penalty += damage_penalty
            
            record.penalty_amount = penalty

    @api.depends('return_date', 'due_date', 'state')
    def _compute_days_late(self):
        for record in self:
            if record.state == 'returned' and record.return_date and record.due_date:
                if record.return_date > record.due_date:
                    record.days_late = (record.return_date - record.due_date).days
                else:
                    record.days_late = 0
            elif record.state == 'borrowed' and record.due_date:
                today = date.today()
                if today > record.due_date:
                    record.days_late = (today - record.due_date).days
                else:
                    record.days_late = 0
            else:
                record.days_late = 0

    @api.depends('state', 'extend_count', 'max_extend', 'due_date')
    def _compute_can_extend(self):
        for record in self:
            if record.state != 'borrowed':
                record.can_extend = False
            elif record.extend_count >= record.max_extend:
                record.can_extend = False
            else:
                # Can only extend before due date
                today = date.today()
                record.can_extend = today <= record.due_date

    @api.depends('due_date', 'state')
    def _compute_is_overdue(self):
        for record in self:
            if record.state == 'borrowed' and record.due_date:
                today = date.today()
                record.is_overdue = today > record.due_date
            else:
                record.is_overdue = False

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('library.borrow') or _('New')
        
        # Set default due date if not provided
        if not vals.get('due_date'):
            loan_period = int(
                self.env['ir.config_parameter'].sudo().get_param(
                    'library.loan_period', '14'
                )
            )
            borrow_date = vals.get('borrow_date', fields.Datetime.now())
            if isinstance(borrow_date, str):
                borrow_date = fields.Datetime.from_string(borrow_date)
            vals['due_date'] = borrow_date.date() + timedelta(days=loan_period)
        
        return super().create(vals)

    def action_request(self):
        """Request to borrow a book"""
        for record in self:
            if record.state != 'draft':
                raise UserError(_('Only draft borrows can be requested.'))
            
            # Check if book is available
            if not record.book_id.can_borrow:
                raise UserError(_('This book is not available for borrowing.'))
            
            record.state = 'requested'
            
            # Create activity for librarian
            record.activity_schedule(
                'library_management.mail_activity_approve_borrow',
                user_id=record.librarian_id.id,
                note=_('New borrow request for %s by %s') % (record.book_id.name, record.member_id.name)
            )

    def action_approve(self):
        """Approve the borrow request"""
        for record in self:
            if record.state != 'requested':
                raise UserError(_('Only requested borrows can be approved.'))
            
            record.state = 'approved'
            
            # Update book quantities
            record.book_id._compute_quantities()

    def action_borrow(self):
        """Mark as actually borrowed"""
        for record in self:
            if record.state != 'approved':
                raise UserError(_('Only approved borrows can be marked as borrowed.'))
            
            record.state = 'borrowed'
            record.borrow_date = fields.Datetime.now()
            
            # Update book quantities
            record.book_id._compute_quantities()

    def action_return(self):
        """Return the book"""
        for record in self:
            if record.state != 'borrowed':
                raise UserError(_('Only borrowed books can be returned.'))
            
            record.state = 'returned'
            record.return_date = fields.Date.today()
            
            # Update book quantities
            record.book_id._compute_quantities()
            
            # Create penalty record if applicable
            if record.penalty_amount > 0:
                self.env['library.penalty'].create({
                    'borrow_id': record.id,
                    'amount': record.penalty_amount,
                    'member_id': record.member_id.id,
                })

    def action_extend(self):
        """Extend the borrow period"""
        for record in self:
            if not record.can_extend:
                raise UserError(_('This borrow cannot be extended.'))
            
            extend_period = int(
                self.env['ir.config_parameter'].sudo().get_param(
                    'library.extend_period', '7'
                )
            )
            
            record.due_date = record.due_date + timedelta(days=extend_period)
            record.extend_count += 1
            
            # Create activity for member
            record.activity_schedule(
                'library_management.mail_activity_extend_borrow',
                user_id=record.member_id.partner_id.user_ids[0].id if record.member_id.partner_id.user_ids else False,
                note=_('Your borrow has been extended until %s') % record.due_date
            )

    def action_cancel(self):
        """Cancel the borrow"""
        for record in self:
            if record.state in ['returned', 'cancelled']:
                raise UserError(_('Cannot cancel a returned or already cancelled borrow.'))
            
            record.state = 'cancelled'
            
            # Update book quantities
            record.book_id._compute_quantities()

    @api.constrains('damage_percent')
    def _check_damage_percent(self):
        for record in self:
            if record.damage_percent < 0 or record.damage_percent > 100:
                raise ValidationError(_('Damage percentage must be between 0 and 100.'))

    @api.constrains('extend_count', 'max_extend')
    def _check_extend_count(self):
        for record in self:
            if record.extend_count > record.max_extend:
                raise ValidationError(_('Extension count cannot exceed maximum extensions allowed.'))

    @api.model
    def _cron_check_overdue_books(self):
        """Cron job to check for overdue books"""
        overdue_borrows = self.search([
            ('state', '=', 'borrowed'),
            ('due_date', '<', fields.Date.today())
        ])
        
        for borrow in overdue_borrows:
            # Create activity for member
            borrow.activity_schedule(
                'library_management.mail_activity_overdue',
                user_id=borrow.member_id.partner_id.user_ids[0].id if borrow.member_id.partner_id.user_ids else False,
                note=_('Your book %s is overdue. Please return it as soon as possible.') % borrow.book_id.name
            )
            
            # Create activity for librarian
            borrow.activity_schedule(
                'library_management.mail_activity_overdue',
                user_id=borrow.librarian_id.id,
                note=_('Book %s borrowed by %s is overdue.') % (borrow.book_id.name, borrow.member_id.name)
            )

    @api.model
    def _cron_send_due_reminders(self):
        """Cron job to send due date reminders"""
        tomorrow = fields.Date.today() + timedelta(days=1)
        due_tomorrow = self.search([
            ('state', '=', 'borrowed'),
            ('due_date', '=', tomorrow)
        ])
        
        for borrow in due_tomorrow:
            # Create activity for member
            borrow.activity_schedule(
                'library_management.mail_activity_due_reminder',
                user_id=borrow.member_id.partner_id.user_ids[0].id if borrow.member_id.partner_id.user_ids else False,
                note=_('Your book %s is due tomorrow. Please return it on time.') % borrow.book_id.name
            )

