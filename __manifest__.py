# -*- coding: utf-8 -*-
# Author: Lã Tuấn Kiệt
# Copyright © 2017 B2B Technology
# Part of Odoo. See LICENSE file for full copyright and licensing details.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    'name': 'B2B Base Sequence',
    'version': '19.0.0.0.1',
    'category': 'Bispro/Tools',
    'summary': 'B2B Base Sequence',
    'author': 'B2B Technology, Kiet La,',
    'support': 'latuankiet@gmail.com',
    'website': 'https://b2btech.com.vn',
    'description': "Modify odoo ir_sequence model and upgrade it's methods.",
    'depends': ['base'],
    'data': [
        'views/base_sequence_view.xml',
        'security/ir.model.access.csv',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'AGPL-3',
}
