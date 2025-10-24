# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestLibraryPenalty(TransactionCase):
    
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
        
        self.borrow = self.env['library.borrow'].create({
            'book_id': self.book.id,
            'member_id': self.member.id,
            'state': 'returned'
        })
        
    def test_penalty_creation(self):
        """Test penalty creation with valid data"""
        penalty = self.env['library.penalty'].create({
            'borrow_id': self.borrow.id,
            'amount': 5000,
            'reason': 'late_return'
        })
        
        self.assertEqual(penalty.borrow_id, self.borrow)
        self.assertEqual(penalty.amount, 5000)
        self.assertEqual(penalty.reason, 'late_return')
        self.assertFalse(penalty.paid)
        
    def test_penalty_mark_paid(self):
        """Test marking penalty as paid"""
        penalty = self.env['library.penalty'].create({
            'borrow_id': self.borrow.id,
            'amount': 5000,
            'reason': 'late_return'
        })
        
        penalty.action_mark_paid()
        self.assertTrue(penalty.paid)
        self.assertIsNotNone(penalty.paid_date)
        
    def test_penalty_mark_unpaid(self):
        """Test marking penalty as unpaid"""
        penalty = self.env['library.penalty'].create({
            'borrow_id': self.borrow.id,
            'amount': 5000,
            'reason': 'late_return',
            'paid': True,
            'paid_date': fields.Date.today()
        })
        
        penalty.action_mark_unpaid()
        self.assertFalse(penalty.paid)
        self.assertIsNone(penalty.paid_date)
        
    def test_penalty_amount_validation(self):
        """Test penalty amount validation"""
        with self.assertRaises(ValidationError):
            self.env['library.penalty'].create({
                'borrow_id': self.borrow.id,
                'amount': -100,
                'reason': 'late_return'
            })
