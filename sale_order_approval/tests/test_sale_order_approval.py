from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged
from odoo.tools import mute_logger


@tagged('post_install', '-at_install')
class TestSaleOrderApproval(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env['res.partner'].create({'name': 'Approval Test Customer'})
        cls.product = cls.env['product.product'].create({
            'name': 'Approval Test Product',
            'type': 'consu',
            'list_price': 100.0,
            'sale_ok': True,
        })
        cls.approver_group = cls.env.ref('sale_order_approval.group_sale_order_approver')
        cls.salesman_group = cls.env.ref('sales_team.group_sale_salesman')
        cls.approver_user = cls.env['res.users'].create({
            'name': 'Sales Approver',
            'login': 'sale_approver_test',
            'groups_id': [(6, 0, [cls.approver_group.id, cls.salesman_group.id])],
        })
        cls.salesman_user = cls.env['res.users'].create({
            'name': 'Plain Salesman',
            'login': 'plain_salesman_test',
            'groups_id': [(6, 0, [cls.salesman_group.id])],
        })

    def _create_order(self):
        return self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'order_line': [(0, 0, {
                'product_id': self.product.id,
                'product_uom_qty': 1.0,
                'price_unit': 100.0,
            })],
        })

    def test_new_order_is_pending(self):
        order = self._create_order()
        self.assertEqual(order.approval_state, 'pending')

    def test_confirm_blocked_without_approval(self):
        order = self._create_order()
        with self.assertRaises(UserError):
            order.action_confirm()
        self.assertEqual(order.state, 'draft')

    def test_confirm_allowed_after_approval(self):
        order = self._create_order()
        order.with_user(self.approver_user).action_approve()
        self.assertEqual(order.approval_state, 'approved')
        self.assertEqual(order.approved_by, self.approver_user)
        order.action_confirm()
        self.assertEqual(order.state, 'sale')

    def test_reject_moves_back_to_pending_on_confirmation(self):
        order = self._create_order()
        order.with_user(self.approver_user).action_reject()
        self.assertEqual(order.approval_state, 'rejected')
        with self.assertRaises(UserError):
            order.action_confirm()

    def test_approve_requires_approver_group(self):
        order = self._create_order()
        with self.assertRaises(UserError):
            order.with_user(self.salesman_user).action_approve()

    def test_approval_reset_when_order_is_modified(self):
        order = self._create_order()
        order.with_user(self.approver_user).action_approve()
        self.assertEqual(order.approval_state, 'approved')
        order.write({'client_order_ref': 'MODIFIED-1'})
        self.assertEqual(order.approval_state, 'pending')

    def test_approval_reset_when_line_is_added(self):
        order = self._create_order()
        order.with_user(self.approver_user).action_approve()
        order.write({
            'order_line': [(0, 0, {
                'product_id': self.product.id,
                'product_uom_qty': 2.0,
                'price_unit': 100.0,
            })],
        })
        self.assertEqual(order.approval_state, 'pending')

    @mute_logger('odoo.addons.sale.models.sale_order')
    def test_confirm_via_rpc_blocked(self):
        """The confirmation must also be blocked when called through the ORM."""
        order = self._create_order()
        with self.assertRaises(UserError):
            order.with_user(self.salesman_user).action_confirm()
