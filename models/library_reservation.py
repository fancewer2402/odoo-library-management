# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta, date


class LibraryReservation(models.Model):
    _name = 'library.reservation'
    _description = 'Library Reservation'
    _order = 'reserve_date desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Reservation Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New')
    )
    book_id = fields.Many2one(
        'library.book',
        string='Book',
        required=True,
        help="Book to be reserved"
    )
    member_id = fields.Many2one(
        'library.member',
        string='Member',
        required=True,
        help="Member making the reservation"
    )
    reserve_date = fields.Datetime(
        string='Reservation Date',
        default=fields.Datetime.now,
        required=True,
        help="Date when the reservation was made"
    )
    expire_date = fields.Datetime(
        string='Expiration Date',
        compute='_compute_expire_date',
        store=True,
        help="Date when the reservation expires"
    )
    state = fields.Selection([
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('consumed', 'Consumed'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='active', required=True, tracking=True)
    
    # Additional fields
    notes = fields.Text(
        string='Notes',
        help="Additional notes about this reservation"
    )
    librarian_id = fields.Many2one(
        'res.users',
        string='Librarian',
        default=lambda self: self.env.user,
        help="Librarian handling this reservation"
    )
    
    # Computed fields
    is_expired = fields.Boolean(
        string='Is Expired',
        compute='_compute_is_expired',
        help="Whether this reservation has expired"
    )
    days_until_expiry = fields.Integer(
        string='Days Until Expiry',
        compute='_compute_days_until_expiry',
        help="Number of days until this reservation expires"
    )

    @api.depends('reserve_date')
    def _compute_expire_date(self):
        for record in self:
            if record.reserve_date:
                # Reservations expire after 2 days
                record.expire_date = record.reserve_date + timedelta(days=2)
            else:
                record.expire_date = False

    @api.depends('expire_date', 'state')
    def _compute_is_expired(self):
        for record in self:
            if record.state == 'active' and record.expire_date:
                now = fields.Datetime.now()
                record.is_expired = now > record.expire_date
            else:
                record.is_expired = False

    @api.depends('expire_date', 'state')
    def _compute_days_until_expiry(self):
        for record in self:
            if record.state == 'active' and record.expire_date:
                now = fields.Datetime.now()
                delta = record.expire_date - now
                record.days_until_expiry = max(0, delta.days)
            else:
                record.days_until_expiry = 0

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('library.reservation') or _('New')
        
        # Check if book is available for reservation
        book = self.env['library.book'].browse(vals.get('book_id'))
        if not book.can_borrow:
            raise UserError(_('This book is not available for reservation.'))
        
        # Check if member already has an active reservation for this book
        existing = self.search([
            ('book_id', '=', vals.get('book_id')),
            ('member_id', '=', vals.get('member_id')),
            ('state', '=', 'active')
        ])
        if existing:
            raise UserError(_('You already have an active reservation for this book.'))
        
        return super().create(vals)

    def action_consume(self):
        """Mark reservation as consumed (converted to borrow)"""
        for record in self:
            if record.state != 'active':
                raise UserError(_('Only active reservations can be consumed.'))
            
            record.state = 'consumed'
            
            # Update book quantities
            record.book_id._compute_quantities()

    def action_cancel(self):
        """Cancel the reservation"""
        for record in self:
            if record.state in ['consumed', 'cancelled']:
                raise UserError(_('Cannot cancel a consumed or already cancelled reservation.'))
            
            record.state = 'cancelled'
            
            # Update book quantities
            record.book_id._compute_quantities()

    def action_expire(self):
        """Mark reservation as expired"""
        for record in self:
            if record.state != 'active':
                raise UserError(_('Only active reservations can be expired.'))
            
            record.state = 'expired'
            
            # Update book quantities
            record.book_id._compute_quantities()
            
            # Notify member about expiration
            record.activity_schedule(
                'library_management.mail_activity_reservation_expired',
                user_id=record.member_id.partner_id.user_ids[0].id if record.member_id.partner_id.user_ids else False,
                note=_('Your reservation for %s has expired.') % record.book_id.name
            )

    @api.model
    def _cron_expire_reservations(self):
        """Cron job to expire old reservations"""
        expired_reservations = self.search([
            ('state', '=', 'active'),
            ('expire_date', '<', fields.Datetime.now())
        ])
        
        for reservation in expired_reservations:
            reservation.action_expire()

    def action_convert_to_borrow(self):
        """Convert reservation to borrow"""
        for record in self:
            if record.state != 'active':
                raise UserError(_('Only active reservations can be converted to borrows.'))
            
            # Create borrow record
            borrow_vals = {
                'book_id': record.book_id.id,
                'member_id': record.member_id.id,
                'state': 'approved',  # Skip request step for reservations
                'notes': _('Converted from reservation %s') % record.name,
            }
            
            borrow = self.env['library.borrow'].create(borrow_vals)
            
            # Mark reservation as consumed
            record.action_consume()
            
            return {
                'name': _('Borrow Created'),
                'type': 'ir.actions.act_window',
                'res_model': 'library.borrow',
                'res_id': borrow.id,
                'view_mode': 'form',
                'target': 'current',
            }

