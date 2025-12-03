# import frappe
# Copyright (c) 2025, Tafadzwa Barwa and contributors
# For license information, please see license.txt

# import frappe
# Copyright (c) 2025, Tafadzwa Barwa and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {
            "label": _("Branch"),
            "fieldname": "branch",
            "fieldtype": "Link",
            "options": "Branch",
            "width": 200
        },
        {
            "label": _("CBZ - ZWG Account"),
            "fieldname": "zig_account_number",
            "fieldtype": "Data",
            "width": 200
        },
        {
            "label": _("CBZ - USD Account"),
            "fieldname": "usd_account_number",
            "fieldtype": "Data",
            "width": 200
        },
        {
            "label": _("USD Amount"),
            "fieldname": "usd_amount",
            "fieldtype": "Currency",
            "width": 200
        },
        {
            "label": _("ZWG Amount"),
            "fieldname": "zwg_amount",
            "fieldtype": "Currency",
            "width": 200
        },
        {
			"label": _("Current Balance (USD)"),
			"fieldname": "current_balance",
			"fieldtype": "Currency",
			"width": 200
		}
    ]

def get_data(filters):
    # Build conditions based on filters
    conditions = []
    values = {}

    # Add branch filter if provided
    if filters and filters.get("branch"):
        conditions.append("b.name = %(branch)s")
        values["branch"] = filters.get("branch")


    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""

    # Updated query with proper table name and filtering
    query = """
        SELECT
            b.name as branch,
            bb.zig_account_number,
            bb.usd_account_number,
            SUM(IFNULL(bb.usd_amount, 0)) as usd_amount,
            SUM(IFNULL(bb.zig_amount, 0)) as zwg_amount,
            b.current_balance
        FROM `tabBranch` b
        LEFT JOIN `tabBank` bb ON b.name = bb.parent
        {where_clause}
        GROUP BY b.name, bb.zig_account_number, bb.usd_account_number
        ORDER BY b.name
    """.format(where_clause=where_clause)

    data = frappe.db.sql(query, values, as_dict=1)
    return data
