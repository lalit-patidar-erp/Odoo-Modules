{
    'name': 'Sale Order Approval',
    'version': '19.0.1.0.0',
    'category': 'Sales/Management',
    'summary': 'Require a sales administrator approval step before a sale order can be confirmed.',
    'author': 'Odoomatic',
    'website': 'https://www.odoo.com',
    'license': 'LGPL-3',
    'depends': ['sale'],
    'data': [
        'security/sale_order_approval_security.xml',
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'views/sale_order_approval_views.xml',
    ],
    'installable': True,
    'application': False,
}
