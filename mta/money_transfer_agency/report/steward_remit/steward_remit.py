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
            "fieldname": "pay_in",
            "label": _("Pay-In"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "pay_out",
            "label": _("Pay-Out"),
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

def get_data(filters):
    if not filters:
        filters = {}
    
    # Get user's assigned till from Teller doctype
    current_user = frappe.session.user
    assigned_till = frappe.db.get_value(
        "Teller",
        {"name": current_user},
        ["select_till", "branch"],
        as_dict=True
    )
    
    # Build conditions
    conditions = ["docstatus = 1", "service = 'Steward Remit'"]
    
    # Auto-filter by assigned till if user has one and no manual till filter
    if assigned_till and assigned_till.get("select_till") and not filters.get("till"):
        conditions.append(f"till = '{assigned_till.get('select_till')}'")
    
    # Auto-filter by assigned branch if user has one and no manual branch filter
    if assigned_till and assigned_till.get("branch") and not filters.get("branch"):
        conditions.append(f"branch = '{assigned_till.get('branch')}'")
    
    # Manual filters
    if filters.get("from_date"):
        conditions.append("posting_date >= %(from_date)s")
    
    if filters.get("to_date"):
        conditions.append("posting_date <= %(to_date)s")
    
    if filters.get("branch"):
        conditions.append("branch = %(branch)s")
    
    if filters.get("till"):
        conditions.append("till = %(till)s")
    
    where_clause = " AND ".join(conditions)
    
    # Fetch data from MTA Transactions
    transactions = frappe.db.sql(f"""
        SELECT 
            posting_date,
            customer_name,
            transaction_type,
            amount,
            income
        FROM 
            `tabMTA Transactions`
        WHERE 
            {where_clause}
        ORDER BY 
            posting_date ASC, creation ASC
    """, filters, as_dict=1)
    
    data = []
    
    # Totals tracking
    total_pay_in = 0
    total_pay_out = 0
    total_income = 0
    
    # Process transactions
    for txn in transactions:
        pay_in = None
        pay_out = None
        
        # Determine Pay-In or Pay-Out based on transaction_type
        if txn.transaction_type:
            transaction_type_lower = txn.transaction_type.lower()
            
            if transaction_type_lower == "cash-in":
                pay_in = flt(txn.amount, 2)
                total_pay_in += flt(txn.amount, 2)
            elif transaction_type_lower == "cash-out":
                pay_out = flt(txn.amount, 2)
                total_pay_out += flt(txn.amount, 2)
        
        # Track income
        income_amount = flt(txn.income, 2) if txn.income else 0
        if txn.income:
            total_income += income_amount
        
        row = {
            "posting_date": txn.posting_date,
            "customer_name": txn.customer_name,
            "pay_in": pay_in,
            "pay_out": pay_out,
            "income": income_amount if income_amount else None
        }
        
        data.append(row)
    
    # Add totals row
    if data:
        data.append({
            "posting_date": None,
            "customer_name": "<b>Total</b>",
            "pay_in": total_pay_in,
            "pay_out": total_pay_out,
            "income": total_income,
            "is_total": True
        })
    
    return data