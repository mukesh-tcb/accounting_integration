import frappe
from accounting_integration.utils.validators import validate_entry
from accounting_integration.utils.validators import prepare_parties


def process_bulk_entries(entries):

    results = []

    for idx, entry in enumerate(entries):

        result = {
            "index": idx,
            "status": "success",
            "journal_entry": None,
            "error": None
        }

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
            result["journal_entry"] = doc.name

        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)

        results.append(result)

    frappe.db.commit()

    return {
        "total": len(entries),
        "success": len([r for r in results if r["status"] == "success"]),
        "failed": len([r for r in results if r["status"] == "failed"]),
        "results": results
    }
