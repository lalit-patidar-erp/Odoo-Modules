from odoo import _, api, fields, models
from odoo.exceptions import UserError

APPROVAL_GROUP = 'sale_order_approval.group_sale_order_approver'

# Fields whose modification invalidates a previous approval.
APPROVAL_RELEVANT_FIELDS = (
    'partner_id',
    'order_line',
    'client_order_ref',
    'validity_date',
    'pricelist_id',
    'fiscal_position_id',
    'payment_term_id',
    'user_id',
    'company_id',
    'currency_id',
)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    approval_state = fields.Selection(
        selection=[
            ('pending', 'Pending Approval'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        string='Approval Status',
        default='pending',
        copy=False,
        tracking=True,
        help="A sale order must be approved by a sales administrator before it can be confirmed.",
    )
    approved_by = fields.Many2one(
        comodel_name='res.users',
        string='Approved By',
        readonly=True,
        copy=False,
    )
    approved_date = fields.Datetime(
        string='Approval Date',
        readonly=True,
        copy=False,
    )
    approval_note = fields.Char(
        string='Approval Note',
        copy=False,
        help="Optional comment left by the approver.",
    )

    # ------------------------------------------------------------------
    # Buttons
    # ------------------------------------------------------------------
    def _check_approver(self):
        """Raise unless the current user belongs to the approver group."""
        if not self.env.user.has_group(APPROVAL_GROUP):
            raise UserError(
                _('Only a sales administrator can approve or reject a sale order.')
            )

    def action_approve(self):
        """Approve the order so that it becomes confirmable."""
        self._check_approver()
        for order in self:
            if order.state in ('sale', 'cancel', 'done'):
                raise UserError(
                    _('The order %s cannot be approved in its current state.', order.name)
                )
            if order.approval_state == 'approved':
                raise UserError(_('The order %s is already approved.', order.name))
        self.with_context(skip_approval_reset=True).write({
            'approval_state': 'approved',
            'approved_by': self.env.user.id,
            'approved_date': fields.Datetime.now(),
        })
        return True

    def action_reject(self):
        """Reject the order and send it back to the salesperson."""
        self._check_approver()
        for order in self:
            if order.state in ('sale', 'cancel', 'done'):
                raise UserError(
                    _('The order %s cannot be rejected in its current state.', order.name)
                )
        self.with_context(skip_approval_reset=True).write({
            'approval_state': 'rejected',
            'approved_by': False,
            'approved_date': False,
        })
        return True

    def action_reset_approval(self):
        """Send the order back to the 'Pending Approval' state."""
        self.with_context(skip_approval_reset=True).write({
            'approval_state': 'pending',
            'approved_by': False,
            'approved_date': False,
        })
        return True

    # ------------------------------------------------------------------
    # Server side validation
    # ------------------------------------------------------------------
    def action_confirm(self):
        """Block the confirmation of any order that has not been approved."""
        for order in self:
            if order.approval_state != 'approved':
                raise UserError(
                    _(
                        'The sale order %(name)s must be approved by a sales administrator '
                        'before it can be confirmed. Current approval status: %(status)s.',
                        name=order.name,
                        status=order.approval_state,
                    )
                )
        return super().action_confirm()

    def _action_confirm(self):
        """Confirmation performed by automated flows (e.g. eCommerce, EDI).

        Those flows bypass the interactive approval step, so they are allowed
        to confirm directly. Interactive confirmations go through
        :meth:`action_confirm` which enforces the approval.
        """
        return super()._action_confirm()

    # ------------------------------------------------------------------
    # Approval invalidation
    # ------------------------------------------------------------------
    def write(self, vals):
        """Any change to the content of an approved order invalidates the approval."""
        reset_approval = (
            not self.env.context.get('skip_approval_reset')
            and any(field in vals for field in APPROVAL_RELEVANT_FIELDS)
        )
        if reset_approval:
            for order in self:
                if order.approval_state == 'approved':
                    order.with_context(skip_approval_reset=True).write({
                        'approval_state': 'pending',
                        'approved_by': False,
                        'approved_date': False,
                    })
        return super().write(vals)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _is_approval_user(self):
        """Return True if the current user belongs to the approval group."""
        return self.env.user.has_group(APPROVAL_GROUP)
