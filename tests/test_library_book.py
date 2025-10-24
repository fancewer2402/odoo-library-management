# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestLibraryBook(TransactionCase):
    
    def setUp(self):
        super().setUp()
        self.category = self.env['library.book.category'].create({
            'name': 'Test Category',
            'code': 'TEST'
        })
        
    def test_book_creation(self):
        """Test book creation with valid data"""
        book = self.env['library.book'].create({
            'name': 'Test Book',
            'code': 'BOOK001',
            'category_id': self.category.id,
            'author': 'Test Author',
            'total_qty': 10
        })
        
        self.assertEqual(book.name, 'Test Book')
        self.assertEqual(book.code, 'BOOK001')
        self.assertEqual(book.total_qty, 10)
        self.assertEqual(book.available_qty, 10)
        
    def test_book_quantities_computation(self):
        """Test quantity computation when borrows are created"""
        book = self.env['library.book'].create({
            'name': 'Test Book',
            'code': 'BOOK001',
            'category_id': self.category.id,
            'total_qty': 5
        })
        
        member = self.env['library.member'].create({
            'name': 'Test Member',
            'member_code': 'MEM001'
        })
        
        # Create a borrow
        borrow = self.env['library.borrow'].create({
            'book_id': book.id,
            'member_id': member.id,
            'state': 'borrowed'
        })
        
        book._compute_quantities()
        self.assertEqual(book.borrowed_qty, 1)
        self.assertEqual(book.available_qty, 4)
        
    def test_book_code_uniqueness(self):
        """Test that book codes must be unique"""
        self.env['library.book'].create({
            'name': 'Test Book 1',
            'code': 'BOOK001',
            'category_id': self.category.id
        })
        
        with self.assertRaises(ValidationError):
            self.env['library.book'].create({
                'name': 'Test Book 2',
                'code': 'BOOK001',
                'category_id': self.category.id
            })
            
    def test_book_can_borrow_computation(self):
        """Test can_borrow field computation"""
        book = self.env['library.book'].create({
            'name': 'Test Book',
            'code': 'BOOK001',
            'category_id': self.category.id,
            'total_qty': 1
        })
        
        self.assertTrue(book.can_borrow)
        
        # Make book unavailable
        book.state = 'unavailable'
        book._compute_can_borrow()
        self.assertFalse(book.can_borrow)
