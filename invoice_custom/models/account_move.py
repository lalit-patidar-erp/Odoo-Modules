from odoo import api, fields, models


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    is_uom_categ_weight = fields.Boolean(compute="_compute_is_uom_categ_weight")
    price_total = fields.Monetary(inverse='_inverse_invoice_line_price_total')
    master_field_1 = fields.Char()
    master_field_2 = fields.Char()
    test1_field_1 = fields.Char()
    test1_field_2 = fields.Char()

    @api.depends('product_uom_id', 'product_uom_id.category_id')
    def _compute_is_uom_categ_weight(self):
        # Check whether the current uom is Weight or not.
        # Could have used name to check value but more feasible way to check
        # with xml-id as Odoo have created the weight record from xml data file
        for line in self:
            line.is_uom_categ_weight = self.env.ref('uom.product_uom_categ_kgm') == line.product_uom_id.category_id

    @api.onchange('price_total')
    def _inverse_invoice_line_price_total(self):
        for line in self:
            line_discount_price_unit = line.price_unit * (1 - (line.discount / 100.0))
            subtotal = line.quantity * line_discount_price_unit

            # Get original 'price_total and price_subtotal'.
            if line.tax_ids:
                taxes_res = line.tax_ids.compute_all(
                    line_discount_price_unit,
                    quantity=line.quantity,
                    currency=line.currency_id,
                    product=line.product_id,
                    partner=line.partner_id,
                    is_refund=line.is_refund,
                )
                line_price_subtotal = taxes_res['total_excluded']
                line_price_total = taxes_res['total_included']
            else:
                line_price_subtotal = subtotal
                line_price_total = subtotal

            if line_price_total != 0:
                difference_percentage = ((line_price_total - line_price_subtotal) / line_price_total) * 100
                if difference_percentage > 0:
                    difference_amount = line.price_total * (1 - (difference_percentage / 100.0))
                    new_price_subtotal = difference_amount
                else:
                    new_price_subtotal = line.price_total
                line.price_unit = new_price_subtotal / line.quantity
                line.price_subtotal = new_price_subtotal
            elif line.price_total != 0:
                line.price_unit = line.price_total / line.quantity
                line.price_subtotal = line.price_total
                line.tax_ids = False
            else:
                line.price_unit = 0
                line.price_subtotal = 0
