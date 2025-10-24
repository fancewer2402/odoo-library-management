# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta


class TestLibraryBorrow(TransactionCase):
    
    def setUp(self):
        super().setUp()
        self.category = self.env['library.book.category'].create({
            'name': 'Test Category',
            'code': 'TEST'
        })
        
        self.book = self.env['library.book'].create({
            'name': 'Test Book',
            'code': 'BOOK001',
            'category_id': self.category.id,
            'total_qty': 5
        })
        
        self.member = self.env['library.member'].create({
            'name': 'Test Member',
            'member_code': 'MEM001'
        })
        
    def test_borrow_creation(self):
        """Test borrow creation with valid data"""
        borrow = self.env['library.borrow'].create({
            'book_id': self.book.id,
            'member_id': self.member.id
        })
        
        self.assertEqual(borrow.book_id, self.book)
        self.assertEqual(borrow.member_id, self.member)
        self.assertEqual(borrow.state, 'draft')
        
    def test_borrow_workflow(self):
        """Test complete borrow workflow"""
        borrow = self.env['library.borrow'].create({
            'book_id': self.book.id,
            'member_id': self.member.id
        })
        
        # Request
        borrow.action_request()
        self.assertEqual(borrow.state, 'requested')
        
        # Approve
        borrow.action_approve()
        self.assertEqual(borrow.state, 'approved')
        
        # Borrow
        borrow.action_borrow()
        self.assertEqual(borrow.state, 'borrowed')
        
        # Return
        borrow.action_return()
        self.assertEqual(borrow.state, 'returned')
        self.assertIsNotNone(borrow.return_date)
        
    def test_borrow_extension(self):
        """Test borrow extension functionality"""
        borrow = self.env['library.borrow'].create({
            'book_id': self.book.id,
            'member_id': self.member.id,
            'state': 'borrowed',
            'due_date': datetime.now().date() + timedelta(days=7)
        })
        
        original_due_date = borrow.due_date
        
        # Extend borrow
        borrow.action_extend()
        self.assertEqual(borrow.extend_count, 1)
        self.assertGreater(borrow.due_date, original_due_date)
        
    def test_penalty_calculation(self):
        """Test penalty calculation for late returns"""
        borrow = self.env['library.borrow'].create({
            'book_id': self.book.id,
            'member_id': self.member.id,
            'state': 'returned',
            'due_date': datetime.now().date() - timedelta(days=5),
            'return_date': datetime.now().date()
        })
        
        borrow._compute_penalty_amount()
        self.assertGreater(borrow.penalty_amount, 0)
        
    def test_cannot_extend_exceeded_limit(self):
        """Test that borrow cannot be extended beyond limit"""
        borrow = self.env['library.borrow'].create({
            'book_id': self.book.id,
            'member_id': self.member.id,
            'state': 'borrowed',
            'extend_count': 3,
            'max_extend': 3
        })
        
        with self.assertRaises(UserError):
            borrow.action_extend()
