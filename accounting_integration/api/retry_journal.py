import frappe
from accounting_integration.utils.validators import validate_entry
from accounting_integration.utils.validators import prepare_parties


@frappe.whitelist()
def retry_failed_journal(log_name):

    log = frappe.get_doc("Bulk JE Failure Log", log_name)

    entry = frappe.parse_json(log.je_payload)

    try:
        validate_entry(entry)
        prepare_parties(entry)

        if entry.get("cheque_no") and not entry.get("cheque_date"):
            entry["cheque_date"] = entry.get("posting_date")

        doc = frappe.get_doc({
            "doctype": "Journal Entry",
            **entry
        })

        doc.insert(ignore_permissions=True)
        doc.submit()

        log.status = "Resolved"
        log.journal_entry_created = doc.name
        log.error_message = None
        log.save(ignore_permissions=True)

        return {
            "status": "success",
            "journal_entry": doc.name
        }

    except Exception as e:

        log.error_message = str(e)
        log.status = "Failed"
        log.save(ignore_permissions=True)

        return {
            "status": "failed",
            "error": str(e)
        }
