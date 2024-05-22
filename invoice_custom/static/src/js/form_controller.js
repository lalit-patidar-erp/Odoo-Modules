/** @odoo-module */

import { registry } from '@web/core/registry';

import { formView } from '@web/views/form/form_view';
import { FormController } from '@web/views/form/form_controller';

export class InvoiceFormController extends FormController {
    setup() {
        super.setup();
    }

    getActionMenuItems() {
        const menuItems = super.getActionMenuItems();

        if (this.model.root.data.state == 'posted') {
            const deleteAction = menuItems.other.find((item) => item.key === "archive");
            const index = menuItems.other.indexOf(deleteAction);
            menuItems.other.splice(index, 1);
        }
        return menuItems;
    }
}

registry.category('views').add('invoice_custom_form', {
    ...formView,
    Controller: InvoiceFormController,
});
