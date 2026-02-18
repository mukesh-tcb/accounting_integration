import frappe


def validate_entry(entry):

    if not entry.get("voucher_type"):
        raise Exception("voucher_type missing")

    if not entry.get("company"):
        raise Exception("company missing")

    if not entry.get("posting_date"):
        raise Exception("posting_date missing")

    if not entry.get("accounts"):
        raise Exception("accounts missing")

    total_debit = 0
    total_credit = 0

    for row in entry.get("accounts"):

        account_name = row.get("account")

        if not frappe.db.exists("Account", account_name):
            raise Exception(f"Account {account_name} not found")

        acc = frappe.get_cached_doc("Account", account_name)

        if acc.is_group:
            raise Exception(f"Account {account_name} is Group Account")

        if acc.account_type in ["Payable", "Receivable"]:
            if not row.get("party_type") or not row.get("party"):
                raise Exception(
                    f"Party required for {account_name}"
                )

        total_debit += row.get("debit_in_account_currency", 0)
        total_credit += row.get("credit_in_account_currency", 0)

    if round(total_debit, 2) != round(total_credit, 2):
        raise Exception("Debit and Credit mismatch")


def prepare_parties(entry):

    for row in entry.get("accounts", []):

        party_type = row.get("party_type")
        party = row.get("party")

        if not party_type or not party:
            continue

        if party_type == "Supplier":
            if not frappe.db.exists("Supplier", party):
                create_supplier(party)

        if party_type == "Customer":
            if not frappe.db.exists("Customer", party):
                create_customer(party)


def create_supplier(name):

    supplier = frappe.get_doc({
        "doctype": "Supplier",
        "supplier_name": name,
        "supplier_group": "All Supplier Groups"
    })

    supplier.insert(ignore_permissions=True)


def create_customer(name):

    customer = frappe.get_doc({
        "doctype": "Customer",
        "customer_name": name,
        "customer_group": "All Customer Groups",
        "territory": "All Territories"
    })

    customer.insert(ignore_permissions=True)
