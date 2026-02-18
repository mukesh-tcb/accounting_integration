// Copyright (c) 2026, Mukesh Kumar - TCB Infotech and contributors
// For license information, please see license.txt

frappe.ui.form.on('Bulk JE Failure Log', {

    refresh: function(frm) {

        if (frm.doc.status !== "Resolved") {

            frm.add_custom_button("Retry", function() {

                frappe.call({
                    method: "accounting_integration.api.retry_journal.retry_failed_journal",
                    args: {
                        log_name: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message.status === "success") {
                            frappe.msgprint("Journal Entry Created Successfully");
                            frm.reload_doc();
                        } else {
                            frappe.msgprint("Retry Failed");
                            frm.reload_doc();
                        }
                    }
                });

            });
        }
    }
});
