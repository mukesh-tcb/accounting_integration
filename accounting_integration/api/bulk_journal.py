import frappe
from frappe import _
from accounting_integration.services.bulk_processor import process_bulk_entries

MAX_BATCH_SIZE = 50


@frappe.whitelist()
def bulk_create_journal_entries():

    data = frappe.request.get_json()

    if not data:
        frappe.throw(_("No JSON body received"))

    entries = data.get("entries")

    if not entries:
        frappe.throw(_("No Journal Entries provided"))

    if len(entries) > MAX_BATCH_SIZE:
        frappe.throw(_(f"Maximum {MAX_BATCH_SIZE} entries allowed per request"))

    result = process_bulk_entries(entries)

    return result
