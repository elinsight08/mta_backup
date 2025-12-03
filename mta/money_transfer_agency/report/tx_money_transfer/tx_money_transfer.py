# Copyright (c) 2025, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {
            "fieldname": "posting_date",
            "label": _("Date"),
            "fieldtype": "Date",
            "width": 100
        },
        {
            "fieldname": "customer_name",
            "label": _("Customer Name"),
            "fieldtype": "Data",
            "width": 150
        },
        {
            "fieldname": "local_payin",
            "label": _("Local Pay-in"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "local_payout",
            "label": _("Local Pay-out"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "international_payin",
            "label": _("International Pay-in"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "international_payout",
            "label": _("International Pay-out"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "income",
            "label": _("Income"),
            "fieldtype": "Currency",
            "width": 100
        }
    ]

def get_user_assigned_till_and_branch():
    """Get user's assigned till and branch from Teller doctype"""
    current_user = frappe.session.user
    
    try:
        # Get the most recent active Teller assignment for the user
        assigned_till = frappe.db.get_value(
            "Teller",
            {"email": current_user},
            ["select_till", "branch"],
            as_dict=True,
            order_by="creation desc"
        )
        
        return assigned_till
        
    except Exception as e:
        # frappe.log_error(f"Error fetching user's assigned till: {str(e)}")
        return None

def get_data(filters=None):
    if not filters:
        filters = {}
    
    # Get user's assigned till and branch for auto-filtering
    assigned_till_info = get_user_assigned_till_and_branch()
    
    # Build conditions
    conditions = ["service = 'Tx Money Transfer'", "docstatus = 1"]
    
    # Auto-filter logic
    auto_filter_applied = False
    if assigned_till_info:
        # User has assigned till/branch - apply auto-filters if no manual filters
        
        # Auto-filter by till
        if assigned_till_info.get("select_till") and not filters.get("till"):
            conditions.append(f"till = '{assigned_till_info.get('select_till')}'")
            auto_filter_applied = True
            # frappe.msgprint(_("Auto-filtered by your assigned till: {0}").format(assigned_till_info.get("select_till")), alert=True, indicator="blue")
        
        # Auto-filter by branch
        if assigned_till_info.get("branch") and not filters.get("branch"):
            conditions.append(f"branch = '{assigned_till_info.get('branch')}'")
            auto_filter_applied = True
            # frappe.msgprint(_("Auto-filtered by your assigned branch: {0}").format(assigned_till_info.get("branch")), alert=True, indicator="blue")
    else:
        # User has no assigned till/branch - show all records
        # frappe.msgprint(_("No assigned till found. Showing all Tx Money Transfer records."), alert=True, indicator="yellow")
        pass
    
    # Apply manual filters (these override auto-filters)
    if filters.get("from_date"):
        conditions.append("posting_date >= %(from_date)s")
    
    if filters.get("to_date"):
        conditions.append("posting_date <= %(to_date)s")
    
    if filters.get("customer_name"):
        conditions.append("customer_name LIKE %(customer_name)s")
        filters["customer_name"] = f"%{filters.get('customer_name')}%"
    
    if filters.get("region"):
        conditions.append("region = %(region)s")
    
    # Manual branch filter overrides auto-filter
    if filters.get("branch"):
        # Remove any auto-applied branch filter
        conditions = [c for c in conditions if not c.startswith("branch = '")]
        conditions.append("branch = %(branch)s")
        if auto_filter_applied:
            pass
            # frappe.msgprint(_("Manual branch filter applied, overriding auto-filter."), alert=True, indicator="green")
    
    # Manual till filter overrides auto-filter
    if filters.get("till"):
        # Remove any auto-applied till filter
        conditions = [c for c in conditions if not c.startswith("till = '")]
        conditions.append("till = %(till)s")
        if auto_filter_applied:
            frappe.msgprint(_("Manual till filter applied, overriding auto-filter."), alert=True, indicator="green")
    
    where_clause = " AND ".join(conditions)
    
    # Fetch data from MTA Transaction
    transactions = frappe.db.sql(f"""
        SELECT
            posting_date,
            customer_name,
            region,
            transaction_type,
            amount,
            income,
            branch,
            till
        FROM
            `tabMTA Transactions`
        WHERE
            {where_clause}
        ORDER BY
            posting_date ASC, creation ASC
    """, filters, as_dict=1)
    
    data = []
    
    # Totals tracking
    total_local_payin = 0
    total_local_payout = 0
    total_international_payin = 0
    total_international_payout = 0
    total_income = 0
    
    # Process transactions
    for txn in transactions:
        row = {
            "posting_date": txn.posting_date,
            "customer_name": txn.customer_name,
            "local_payin": None,
            "local_payout": None,
            "international_payin": None,
            "international_payout": None,
            "income": txn.income
        }
        
        # Track income
        if txn.income:
            total_income += flt(txn.income, 2)
        
        # Determine column based on region and transaction_type
        if txn.region and txn.transaction_type:
            region_lower = txn.region.lower()
            transaction_type_lower = txn.transaction_type.lower()
            
            # Local transactions
            if region_lower == "local":
                if transaction_type_lower == "cash-in":
                    row["local_payin"] = flt(txn.amount, 2)
                    total_local_payin += flt(txn.amount, 2)
                elif transaction_type_lower == "cash-out":
                    row["local_payout"] = flt(txn.amount, 2)
                    total_local_payout += flt(txn.amount, 2)
            
            # International transactions
            elif region_lower == "international":
                if transaction_type_lower == "cash-in":
                    row["international_payin"] = flt(txn.amount, 2)
                    total_international_payin += flt(txn.amount, 2)
                elif transaction_type_lower == "cash-out":
                    row["international_payout"] = flt(txn.amount, 2)
                    total_international_payout += flt(txn.amount, 2)
        
        data.append(row)
    
    # Add totals row
    if data:
        data.append({
            "posting_date": None,
            "customer_name": "<b>Total</b>",
            "local_payin": total_local_payin,
            "local_payout": total_local_payout,
            "international_payin": total_international_payin,
            "international_payout": total_international_payout,
            "income": total_income,
            "is_total": True
        })
    
    # Show appropriate message based on results
    # if not transactions:
    #     if auto_filter_applied:
    #         frappe.msgprint(_("No Tx Money Transfer transactions found for your assigned till/branch in the selected period."), alert=True, indicator="orange")
    #     else:
    #         frappe.msgprint(_("No Tx Money Transfer transactions found for the selected filters."), alert=True, indicator="orange")
    
    return data