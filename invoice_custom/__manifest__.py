{
    'name': 'Invoice Custom',
    'version': '16.0.1.0.1',
    'category': 'Accounting/Accounting',
    'author': 'Lalit',
    'license': 'LGPL-3',
    'depends': ['account'],
    'description': 'Hide Delete button from list and form views if invoices are already validated',
    'summary': 'Hide Delete button from list and form views if invoices are already validated',
    'data': [
        'views/account_move_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'invoice_custom/static/src/js/list_controller.js',
            'invoice_custom/static/src/js/form_controller.js',
        ]
    },
    'installable': True,
    'auto_install': False,
    'application': False,
}
