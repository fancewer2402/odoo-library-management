# Library Management System for Odoo 18.0

A comprehensive library management system built for Odoo 18.0, featuring book management, borrowing system, reservations, penalties, and detailed reporting.

## Features

### Core Functionality
- **Book Management**: Complete catalog with categories, stock control, and availability tracking
- **Member Management**: Library member registration and management
- **Borrowing System**: Full workflow from request to return with approval process
- **Reservation System**: Book reservations with automatic expiration
- **Penalty System**: Automated penalty calculation for overdue books and damage
- **Extension System**: Book loan extensions with configurable limits

### Advanced Features
- **Email Notifications**: Automated reminders for due dates and overdue books
- **Cron Jobs**: Automated maintenance tasks for reservations and overdue checks
- **Reporting**: Comprehensive reports and analytics with pivot tables and charts
- **Security**: Role-based access control for librarians and members
- **Multi-language**: Vietnamese language support included

## Installation

### Prerequisites
- Odoo 18.0
- Python 3.8+
- PostgreSQL database

### Installation Steps

1. **Download the module**:
   ```bash
   # Place the library_management folder in your Odoo addons directory
   # Example: /path/to/odoo/addons/library_management
   ```

2. **Update the module list**:
   - Go to Apps menu in Odoo
   - Click "Update Apps List"
   - Search for "Library Management"

3. **Install the module**:
   - Click "Install" on the Library Management module
   - The system will automatically install dependencies

4. **Configure system parameters** (optional):
   - Go to Settings > Technical > Parameters > System Parameters
   - Configure the following parameters:
     - `library.penalty_per_day`: Penalty amount per day (default: 3000 VND)
     - `library.loan_period`: Default loan period in days (default: 14)
     - `library.extend_period`: Extension period in days (default: 7)

## Configuration

### User Groups and Permissions

The module creates two main user groups:

1. **Librarian Group** (`library.group_library_librarian`):
   - Full access to all library functions
   - Can manage books, members, borrows, and penalties
   - Can approve borrow requests

2. **Library Member Group** (`library.group_library_member`):
   - Limited access for library members
   - Can create borrow requests and reservations
   - Can view their own borrow history
   - Cannot delete or modify others' records

### Assigning Users to Groups

1. Go to Settings > Users & Companies > Users
2. Edit the user you want to assign
3. In the "Application Accesses" tab, add them to the appropriate group:
   - For librarians: Add to "Librarian" group
   - For members: Add to "Library Member" group

## Usage

### For Librarians

1. **Managing Books**:
   - Go to Library > Books > Books
   - Add new books with categories, quantities, and details
   - Monitor stock levels and availability

2. **Managing Members**:
   - Go to Library > Members > Library Members
   - Register new members with contact information
   - View member borrowing history and penalties

3. **Processing Borrows**:
   - Go to Library > Borrowing > Borrows
   - Review and approve borrow requests
   - Mark books as borrowed when physically handed out
   - Process returns and calculate penalties

4. **Managing Reservations**:
   - Go to Library > Borrowing > Reservations
   - Monitor active reservations
   - Convert reservations to borrows when books are available

### For Library Members

1. **Requesting Books**:
   - Browse available books in the catalog
   - Create borrow requests for desired books
   - Make reservations for unavailable books

2. **Managing Borrows**:
   - View your current borrows and due dates
   - Request extensions (if allowed)
   - View borrowing history

## Demo Data

The module includes comprehensive demo data:

- **6 Book Categories**: Fiction, Science, History, Technology, Education, Children's Books
- **30+ Sample Books**: Across all categories with varied quantities
- **10 Library Members**: With realistic contact information
- **Sample Borrows**: Including returned, overdue, and active borrows
- **Sample Reservations**: Both active and expired
- **Sample Penalties**: For demonstration purposes

To load demo data:
1. Install the module with demo data enabled
2. The demo data will be automatically loaded during installation

## Business Rules

### Borrowing Rules
- Books can only be borrowed if available quantity > 0
- Special books may have different borrowing rules
- Maximum 3 extensions per borrow
- Extensions can only be requested before due date

### Reservation Rules
- Reservations expire after 2 days if not claimed
- Members can only have one active reservation per book
- Reservations automatically convert to borrows when approved

### Penalty Rules
- Penalties calculated for late returns (configurable per day)
- Damage penalties based on book value and damage percentage
- Penalties must be paid before new borrows can be made

## Reporting

### Available Reports
1. **Borrow Reports**: Pivot tables and charts showing borrowing trends
2. **Penalty Reports**: Analysis of penalties by member, reason, and payment status
3. **Book Reports**: Book usage statistics and category analysis
4. **Borrow Receipt**: PDF receipt for borrow transactions

### Accessing Reports
- Go to Library > Reports
- Select the desired report type
- Use filters and grouping options for detailed analysis

## Technical Details

### Models
- `library.book`: Book catalog with stock management
- `library.book.category`: Book categories
- `library.member`: Library members
- `library.borrow`: Borrowing transactions
- `library.reservation`: Book reservations
- `library.penalty`: Penalty records

### Key Features
- Computed fields for real-time quantity tracking
- Automatic sequence generation for references
- Email notifications and activities
- Comprehensive security rules
- Multi-currency support

## Troubleshooting

### Common Issues

1. **Books not showing as available**:
   - Check book state (should be 'available')
   - Verify total quantity > 0
   - Run "Update Quantities" action on the book

2. **Cannot create borrow requests**:
   - Ensure user has proper permissions
   - Check if book is available
   - Verify member is active

3. **Penalties not calculated**:
   - Check system parameters for penalty settings
   - Ensure return date is after due date
   - Verify borrow state is 'returned'

### Support

For technical support or feature requests, please contact the development team or create an issue in the project repository.

## License

This module is licensed under LGPL-3. See the LICENSE file for details.

## Changelog

### Version 1.0.0
- Initial release
- Complete library management system
- Book catalog with categories
- Borrowing workflow
- Reservation system
- Penalty management
- Reporting and analytics
- Email notifications
- Security and access control
- Demo data included
