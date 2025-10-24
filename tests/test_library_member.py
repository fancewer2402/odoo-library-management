# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestLibraryMember(TransactionCase):
    
    def test_member_creation(self):
        """Test member creation with valid data"""
        member = self.env['library.member'].create({
            'name': 'Test Member',
            'member_code': 'MEM001',
            'email': 'test@example.com',
            'phone': '+1-555-0100'
        })
        
        self.assertEqual(member.name, 'Test Member')
        self.assertEqual(member.member_code, 'MEM001')
        self.assertTrue(member.is_active)
        
    def test_member_code_uniqueness(self):
        """Test that member codes must be unique"""
        self.env['library.member'].create({
            'name': 'Test Member 1',
            'member_code': 'MEM001'
        })
        
        with self.assertRaises(ValidationError):
            self.env['library.member'].create({
                'name': 'Test Member 2',
                'member_code': 'MEM001'
            })
            
    def test_member_email_validation(self):
        """Test email validation"""
        with self.assertRaises(ValidationError):
            self.env['library.member'].create({
                'name': 'Test Member',
                'member_code': 'MEM001',
                'email': 'invalid-email'
            })
            
    def test_member_borrow_count_computation(self):
        """Test borrow count computation"""
        member = self.env['library.member'].create({
            'name': 'Test Member',
            'member_code': 'MEM001'
        })
        
        category = self.env['library.book.category'].create({
            'name': 'Test Category',
            'code': 'TEST'
        })
        
        book = self.env['library.book'].create({
            'name': 'Test Book',
            'code': 'BOOK001',
            'category_id': category.id,
            'total_qty': 5
        })
        
        # Create borrows
        self.env['library.borrow'].create({
            'book_id': book.id,
            'member_id': member.id,
            'state': 'borrowed'
        })
        
        self.env['library.borrow'].create({
            'book_id': book.id,
            'member_id': member.id,
            'state': 'returned'
        })
        
        member._compute_borrow_count()
        self.assertEqual(member.borrow_count, 2)
        self.assertEqual(member.active_borrow_count, 1)
