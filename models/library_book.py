# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Library Book'
    _order = 'name'
    _rec_name = 'name'

    name = fields.Char(
        string='Book Title',
        required=True,
        translate=True,
        help="Title of the book"
    )
    code = fields.Char(
        string='Book Code',
        required=True,
        help="Unique code for the book (ISBN-like)"
    )
    category_id = fields.Many2one(
        'library.book.category',
        string='Category',
        required=True,
        help="Category of the book"
    )
    author = fields.Char(
        string='Author',
        help="Author of the book"
    )
    publisher = fields.Char(
        string='Publisher',
        help="Publisher of the book"
    )
    price = fields.Monetary(
        string='Price',
        currency_field='currency_id',
        help="Price of the book"
    )
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id,
        required=True
    )
    total_qty = fields.Integer(
        string='Total Quantity',
        default=0,
        help="Total number of copies available"
    )
    available_qty = fields.Integer(
        string='Available Quantity',
        compute='_compute_quantities',
        store=True,
        help="Number of copies available for borrowing"
    )
    borrowed_qty = fields.Integer(
        string='Borrowed Quantity',
        compute='_compute_quantities',
        store=True,
        help="Number of copies currently borrowed"
    )
    reserved_qty = fields.Integer(
        string='Reserved Quantity',
        compute='_compute_quantities',
        store=True,
        help="Number of copies currently reserved"
    )
    min_stock = fields.Integer(
        string='Minimum Stock',
        default=10,
        help="Minimum stock level for alerts"
    )
    is_special = fields.Boolean(
        string='Special Book',
        default=False,
        help="Special book with different borrowing rules"
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('available', 'Available'),
        ('unavailable', 'Unavailable')
    ], string='Status', default='available', required=True)
    
    # Related fields
    borrow_ids = fields.One2many(
        'library.borrow',
        'book_id',
        string='Borrows'
    )
    reservation_ids = fields.One2many(
        'library.reservation',
        'book_id',
        string='Reservations'
    )
    
    # Computed fields for display
    stock_status = fields.Selection([
        ('sufficient', 'Sufficient Stock'),
        ('low', 'Low Stock'),
        ('out', 'Out of Stock')
    ], string='Stock Status', compute='_compute_stock_status', store=True)
    
    can_borrow = fields.Boolean(
        string='Can Borrow',
        compute='_compute_can_borrow',
        help="Whether this book can be borrowed"
    )

    _sql_constraints = [
        ('code_uniq', 'unique (code)', 'The book code must be unique!'),
        ('total_qty_positive', 'check(total_qty >= 0)', 'Total quantity must be positive!'),
        ('min_stock_positive', 'check(min_stock >= 0)', 'Minimum stock must be positive!'),
    ]

    @api.depends('borrow_ids.state', 'reservation_ids.state')
    def _compute_quantities(self):
        for record in self:
            # Count active borrows (borrowed state)
            borrowed_count = len(record.borrow_ids.filtered(lambda b: b.state == 'borrowed'))
            
            # Count active reservations
            reserved_count = len(record.reservation_ids.filtered(lambda r: r.state == 'active'))
            
            record.borrowed_qty = borrowed_count
            record.reserved_qty = reserved_count
            record.available_qty = record.total_qty - borrowed_count - reserved_count

    @api.depends('available_qty', 'total_qty', 'min_stock')
    def _compute_stock_status(self):
        for record in self:
            if record.available_qty <= 0:
                record.stock_status = 'out'
            elif record.available_qty <= record.min_stock:
                record.stock_status = 'low'
            else:
                record.stock_status = 'sufficient'

    @api.depends('available_qty', 'is_special', 'state')
    def _compute_can_borrow(self):
        for record in self:
            if record.state != 'available':
                record.can_borrow = False
            elif record.is_special:
                # Special books can always be borrowed (admin approval required)
                record.can_borrow = True
            else:
                record.can_borrow = record.available_qty > 0

    @api.constrains('total_qty', 'available_qty', 'borrowed_qty', 'reserved_qty')
    def _check_quantities(self):
        for record in self:
            if record.available_qty + record.borrowed_qty + record.reserved_qty != record.total_qty:
                raise ValidationError(
                    _('The sum of available, borrowed, and reserved quantities must equal total quantity.')
                )

    @api.model
    def create(self, vals):
        if vals.get('state') == 'available' and vals.get('total_qty', 0) > 0:
            vals['available_qty'] = vals['total_qty']
        return super().create(vals)

    def write(self, vals):
        result = super().write(vals)
        if 'total_qty' in vals:
            # Recalculate available quantity
            for record in self:
                if record.state == 'available':
                    record.available_qty = record.total_qty - record.borrowed_qty - record.reserved_qty
        return result

    def action_mark_available(self):
        self.write({'state': 'available'})

    def action_mark_unavailable(self):
        self.write({'state': 'unavailable'})

    def action_update_quantities(self):
        """Manually update quantities - useful for data migration"""
        self._compute_quantities()

