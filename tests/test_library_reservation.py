# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError


class TestLibraryReservation(TransactionCase):
    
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
        
    def test_reservation_creation(self):
        """Test reservation creation with valid data"""
        reservation = self.env['library.reservation'].create({
            'book_id': self.book.id,
            'member_id': self.member.id
        })
        
        self.assertEqual(reservation.book_id, self.book)
        self.assertEqual(reservation.member_id, self.member)
        self.assertEqual(reservation.state, 'active')
        
    def test_reservation_expiry_date(self):
        """Test reservation expiry date computation"""
        reservation = self.env['library.reservation'].create({
            'book_id': self.book.id,
            'member_id': self.member.id
        })
        
        # Expiry date should be 2 days after reservation date
        expected_expiry = reservation.reserve_date + timedelta(days=2)
        self.assertEqual(reservation.expire_date, expected_expiry)
        
    def test_reservation_consume(self):
        """Test reservation consumption"""
        reservation = self.env['library.reservation'].create({
            'book_id': self.book.id,
            'member_id': self.member.id
        })
        
        reservation.action_consume()
        self.assertEqual(reservation.state, 'consumed')
        
    def test_reservation_cancel(self):
        """Test reservation cancellation"""
        reservation = self.env['library.reservation'].create({
            'book_id': self.book.id,
            'member_id': self.member.id
        })
        
        reservation.action_cancel()
        self.assertEqual(reservation.state, 'cancelled')
        
    def test_duplicate_reservation_prevention(self):
        """Test that duplicate reservations are prevented"""
        self.env['library.reservation'].create({
            'book_id': self.book.id,
            'member_id': self.member.id
        })
        
        with self.assertRaises(UserError):
            self.env['library.reservation'].create({
                'book_id': self.book.id,
                'member_id': self.member.id
            })
