# Copyright (c) 2025, Tafadzwa Barwa and contributors
# For license information, please see license.txt
import frappe
from frappe import _
from frappe.utils import flt

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    report_summary = get_report_summary(data)
    return columns, data, None, None, report_summary

def get_columns():
    return [
        {
            "label": _("Till"),
            "fieldname": "title",
            "fieldtype": "Link",
            "options": "Till",
            "width": 200
        },
        {
            "label": _("Branch"),
            "fieldname": "branch",
            "fieldtype": "Link",
            "options": "Branch",
            "width": 200
        },
        {
            "label": _("Ecocash Float"),
            "fieldname": "ecocash_float",
            "fieldtype": "Currency",
            "width": 200
        },
        {
            "label": _("InnBucks Float"),
            "fieldname": "innbucks_float",
            "fieldtype": "Currency",
            "width": 200
        },
        {
            "label": _("Omari Float"),
            "fieldname": "omari_float",
            "fieldtype": "Currency",
            "width": 200
        },
        {
            "label": _("Smile Cash Wallet Float"),
            "fieldname": "smile_float",
            "fieldtype": "Currency",
            "width": 200
        },
        {
            "label": _("Cash Balance"),
            "fieldname": "current_balance",
            "fieldtype": "Currency",
            "width": 200
        }
    ]

def get_data(filters):
    current_user = frappe.session.user
    
    # Get user's assigned till and branch from Teller doctype
    teller_info = frappe.db.get_value(
        "Teller",
        {"name": current_user},
        ["select_till", "branch"],
        as_dict=True
    )
    
    assigned_till = teller_info.get("select_till") if teller_info else None
    assigned_branch = teller_info.get("branch") if teller_info else None
    
    # Build conditions and values
    conditions = []
    values = {}
    
    # Determine till filter - this restricts which tills are shown
    if filters and filters.get("till"):
        # Manual till filter - show only this till
        conditions.append("t.name = %(filtered_till)s")
        values["filtered_till"] = filters.get("till")
        till_for_balance = filters.get("till")
    elif assigned_till:
        # Use user's assigned till from Teller - show only this till
        conditions.append("t.name = %(assigned_till)s")
        values["assigned_till"] = assigned_till
        till_for_balance = assigned_till
    else:
        # No till restriction - apply branch filter if available
        if filters and filters.get("branch"):
            # Manual branch filter
            conditions.append("t.branch = %(branch)s")
            values["branch"] = filters.get("branch")
        elif assigned_branch:
            # Use user's assigned branch from Teller
            conditions.append("t.branch = %(assigned_branch)s")
            values["assigned_branch"] = assigned_branch
        till_for_balance = None
    
    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    
    # Current balance is always shown from Till doctype (no need for CASE statement since we're filtering tills)
    current_balance_case = "COALESCE(t.current_balance, 0) as current_balance"
    
    # Query: Join Till with Branch to get float values from Branch doctype
    query = """
        SELECT
            t.name,
            t.title,
            t.branch,
            COALESCE(b.ecocash_float, 0) as ecocash_float,
            COALESCE(b.innbucks_float, 0) as innbucks_float,
            COALESCE(b.omari_float, 0) as omari_float,
            COALESCE(b.smile_float, 0) as smile_float,
            {current_balance_case}
        FROM `tabTill` t
        LEFT JOIN `tabBranch` b ON t.branch = b.name
        {where_clause}
        ORDER BY t.title
    """.format(
        current_balance_case=current_balance_case,
        where_clause=where_clause
    )
    
    data = frappe.db.sql(query, values, as_dict=1)
    
    # Add a total row at the bottom
    if data:
        total_row = {
            "name": "",
            "title": "Total",
            "branch": "",
            "ecocash_float": sum(flt(row.get('ecocash_float', 0)) for row in data),
            "innbucks_float": sum(flt(row.get('innbucks_float', 0)) for row in data),
            "omari_float": sum(flt(row.get('omari_float', 0)) for row in data),
            "smile_float": sum(flt(row.get('smile_float', 0)) for row in data),
            "current_balance": sum(flt(row.get('current_balance', 0)) for row in data),
            "is_total_row": True
        }
        data.append(total_row)
    
    return data

def get_report_summary(data):
    """Generate report summary with total floats"""
    if not data:
        return []
    
    # Filter out the total row from calculations
    filtered_data = [row for row in data if not row.get('is_total_row')]
    
    if not filtered_data:
        return []
    
    # Initialize totals
    total_ecocash = 0
    total_innbucks = 0
    total_omari = 0
    total_smile = 0
    total_cash_balance = 0
    
    # Calculate totals - sum all tills
    for row in filtered_data:
        total_ecocash += flt(row.get('ecocash_float', 0))
        total_innbucks += flt(row.get('innbucks_float', 0))
        total_omari += flt(row.get('omari_float', 0))
        total_smile += flt(row.get('smile_float', 0))
        total_cash_balance += flt(row.get('current_balance', 0))
    
    # Debug print to verify calculation
    print("=" * 50)
    print(f"Number of tills: {len(filtered_data)}")
    print(f"Total Cash Balance: {total_cash_balance}")
    for row in filtered_data:
        print(f"Till: {row.get('title')}, Cash Balance: {row.get('current_balance')}")
    print("=" * 50)
    
    # Calculate grand total (all floats + cash balance)
    grand_total = total_ecocash + total_innbucks + total_omari + total_smile + total_cash_balance
    
    # Create summary items
    summary = [
        {
            "value": total_ecocash,
            "indicator": "Green",
            "label": _("Total Ecocash Float"),
            "datatype": "Currency"
        },
        {
            "value": total_innbucks,
            "indicator": "Blue",
            "label": _("Total InnBucks Float"),
            "datatype": "Currency"
        },
        {
            "value": total_omari,
            "indicator": "Orange",
            "label": _("Total Omari Float"),
            "datatype": "Currency"
        },
        {
            "value": total_smile,
            "indicator": "Purple",
            "label": _("Total Smile Float"),
            "datatype": "Currency"
        },
        {
            "value": total_cash_balance,
            "indicator": "Red",
            "label": _("Total Cash Balance"),
            "datatype": "Currency"
        },
        {
            "value": grand_total,
            "indicator": "Gray",
            "label": _("Grand Total (All Balances)"),
            "datatype": "Currency"
        }
    ]
    
    return summary