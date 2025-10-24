# -*- coding: utf-8 -*-
{
    'name': 'Library Management',
    'version': '18.0.1.0.0',
    'category': 'Education',
    'summary': 'Complete library management system with books, borrowing, penalties, and reports',
    'description': """
Library Management System
========================

This module provides a complete library management system with:

* Book management with categories, quantities, and stock control
* Member management with borrowing capabilities
* Borrowing system with approval workflow
* Reservation system for books
* Penalty calculation for overdue books
* Extension system for borrows
* Comprehensive reporting and dashboards
* Email notifications for due dates and overdue books
* Automated cron jobs for maintenance

Features:
---------
* Book catalog with categories and stock management
* Member registration and management
* Borrowing workflow (request → approve → borrow → return)
* Book reservations with expiration
* Penalty calculation for overdue returns
* Extension system (up to 3 extensions per borrow)
* Email notifications
* Comprehensive reports and analytics
* Multi-language support (Vietnamese included)
    """,
    'author': 'Odoo Community',
    'website': 'https://www.odoo.com',
    'depends': [
        'base',
        'mail',
        'contacts',
        'web',
        'portal',
    ],
    'data': [
        'security/library_security.xml',
        'security/ir.model.access.csv',
        'data/library_data.xml',
        'data/cron.xml',
        'views/library_book_category_views.xml',
        'views/library_book_views.xml',
        'views/library_member_views.xml',
        'views/library_borrow_views.xml',
        'views/library_reservation_views.xml',
        'views/library_penalty_views.xml',
        'views/library_menus.xml',
        'reports/library_reports.xml',
        'reports/borrow_receipt_template.xml',
    ],
    'demo': [
        'demo/library_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'library_management/static/src/css/library.css',
            'library_management/static/src/js/library.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'currency': 'VND',
}

