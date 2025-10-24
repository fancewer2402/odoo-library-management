# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LibraryBookCategory(models.Model):
    _name = 'library.book.category'
    _description = 'Library Book Category'
    _order = 'name'
    _rec_name = 'name'

    name = fields.Char(
        string='Category Name',
        required=True,
        translate=True,
        help="Name of the book category"
    )
    code = fields.Char(
        string='Category Code',
        size=10,
        help="Short code for the category"
    )
    description = fields.Text(
        string='Description',
        translate=True,
        help="Detailed description of the category"
    )
    book_count = fields.Integer(
        string='Number of Books',
        compute='_compute_book_count',
        store=True,
        help="Total number of books in this category"
    )
    active = fields.Boolean(
        string='Active',
        default=True,
        help="If unchecked, it will allow you to hide the category without removing it."
    )

    _sql_constraints = [
        ('code_uniq', 'unique (code)', 'The category code must be unique!'),
    ]

    @api.depends('book_ids')
    def _compute_book_count(self):
        for record in self:
            record.book_count = len(record.book_ids)

    book_ids = fields.One2many(
        'library.book',
        'category_id',
        string='Books'
    )

    @api.constrains('code')
    def _check_code(self):
        for record in self:
            if record.code and len(record.code) < 2:
                raise ValidationError(_('Category code must be at least 2 characters long.'))

