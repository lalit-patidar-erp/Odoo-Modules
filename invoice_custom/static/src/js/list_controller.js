/** @odoo-module */

import { registry } from '@web/core/registry';

import { listView } from '@web/views/list/list_view';
import { ListController } from '@web/views/list/list_controller';

export class InvoiceListController extends ListController {
    setup() {
        super.setup();
    }

    getActionMenuItems() {
        const menuItems = super.getActionMenuItems();

        const posted_invoices = this.model.root.selection.filter((record) => record.data.state == 'posted');
        if (posted_invoices.length > 0) {
            const deleteAction = menuItems.other.find((item) => item.key === "archive");
            const index = menuItems.other.indexOf(deleteAction);
            menuItems.other.splice(index, 1);
        }
        return menuItems;
    }
}

registry.category('views').add('invoice_custom_list', {
    ...listView,
    Controller: InvoiceListController,
});
