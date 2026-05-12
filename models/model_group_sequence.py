# -*- coding: utf-8 -*-
# Author: Lã Tuấn Kiệt
# Copyright © 2017 B2B Technology
# Part of Odoo. See LICENSE file for full copyright and licensing details.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.osv import expression


class ModelGroupSequence(models.Model):
    _name = "model.group.sequence"
    _description = "Define multi sequence for model object"

    name = fields.Char('Description', required=True)
    prefix = fields.Char('Prefix', required=True, index=True)
    model_type = fields.Selection([('consu', 'Consumable Sequence'),
                                   ('product', 'Product Sequence'),
                                   ('asset', 'Fixed Asset Sequence'),
                                   ('customer', 'Customer Sequence'),
                                   ('supplier', 'Supplier Sequence'),
                                   ('employee', 'Employee Sequence')],
                                  string='Sequence of')
    padding = fields.Integer('Sequence Size', required=True, default=0)
    sequence_id = fields.Many2one('ir.sequence', string='Sequence', copy=False)
    company_id = fields.Many2one('res.company',
                                 string='Company',
                                 required=True,
                                 index=True,
                                 default=lambda self: self.env.user.company_id,
                                 help="Company related to this Group Sequence")

    def generate_sequence(self):
        self.ensure_one()
        vals = {
            'name': self.name,
            'code': self.model_type,
            'prefix': self.prefix,
            'padding': self.padding,
            'company_id': self.company_id.id
        }
        sequence = self.env['ir.sequence'].create(vals)
        self.update({'sequence_id': sequence})

    def next_code(self):
        self.ensure_one()
        if not self.sequence_id:
            raise ValidationError(
                _("Please configure a sequence for group sequence '%s'.") % self.display_name
            )
        return self.sequence_id.next_by_id()

    def name_get(self):
        """Modify name_get method"""
        return [(r.id, '%s %s' % (r.prefix, r.name)) for r in self]

    @api.model
    def _name_search(self,
                     name,
                     args=None,
                     operator='ilike',
                     limit=100,
                     name_get_uid=None):
        """Modify _name_search method"""
        args = list(args or [])
        if name:
            domain = [
                '|', ('name', operator, name), ('prefix', operator, name)
            ]
            result = self._search(expression.AND([domain, args]),
                                  limit=limit,
                                  access_rights_uid=name_get_uid)
            if result:
                return self.browse(result).name_get()
        return super(ModelGroupSequence,
                     self)._name_search(name=name,
                                        args=args,
                                        operator=operator,
                                        limit=limit,
                                        name_get_uid=name_get_uid)
