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
            "fieldname": "reference",
            "label": _("Reference"),
            "fieldtype": "Data",
            "width": 120
        },
        {
            "fieldname": "customer_name",
            "label": _("Customer Name"),
            "fieldtype": "Data",
            "width": 150
        },
        {
            "fieldname": "branch",
            "label": _("Branch"),
            "fieldtype": "Data",
            "width": 100
        },
        {
            "fieldname": "airtime",
            "label": _("Airtime"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "cash_in",
            "label": _("Cash-In"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "cash_out",
            "label": _("Cash-Out"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "credit",
            "label": _("Credit"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "debit",
            "label": _("Debit"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "balance",
            "label": _("Balance"),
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

def get_opening_balance(filters):
    """
    Calculate opening balance from transactions before the from_date
    Opening Balance = Sum(Incoming) - Sum(Cash-In) before from_date
    """
    if not filters.get("from_date"):
        return 0.0
    
    # Build conditions for previous transactions
    conditions = ["docstatus = 1", "service = 'InnBucks'"]
    conditions.append("posting_date < %(from_date)s")
    
    # Get user's assigned till and branch
    current_user = frappe.session.user
    assigned_till = frappe.db.get_value(
        "Teller",
        {"owner": current_user},
        ["select_till", "branch"],
        as_dict=True
    )
    
    # Apply same filters as main query for consistency
    if assigned_till:
        if assigned_till.get("select_till") and not filters.get("till"):
            conditions.append(f"till = '{assigned_till.get('select_till')}'")
        if assigned_till.get("branch") and not filters.get("branch"):
            conditions.append(f"branch = '{assigned_till.get('branch')}'")
    
    if filters.get("branch"):
        conditions.append("branch = %(branch)s")
    
    if filters.get("till"):
        conditions.append("till = %(till)s")
    
    where_clause = " AND ".join(conditions)
    
    # Get all previous transactions
    previous_txns = frappe.db.sql(f"""
        SELECT 
            transaction_type,
            effect,
            amount
        FROM 
            `tabMTA Transactions`
        WHERE 
            {where_clause}
    """, filters, as_dict=1)
    
    # Calculate opening balance
    total_incoming = 0.0
    total_cash_in = 0.0
    
    for txn in previous_txns:
        # Sum all Incoming transactions
        if txn.effect == "Incoming":
            total_incoming += flt(txn.amount, 2)
        
        # Sum all Cash-In transactions
        if txn.transaction_type and txn.transaction_type.lower() == "cash-in":
            total_cash_in += flt(txn.amount, 2)
    
    # Opening Balance = Incoming - Cash-In
    opening_balance = total_incoming - total_cash_in
    
    return opening_balance

def get_data(filters):
    if not filters:
        filters = {}
    
    # Get user's assigned till from Teller doctype
    current_user = frappe.session.user
    assigned_till = frappe.db.get_value(
        "Teller",
        {"owner": current_user},
        ["select_till", "branch"],
        as_dict=True
    )
    
    # Build conditions
    conditions = ["docstatus = 1", "service = 'InnBucks'"]
    
    # Auto-filter by assigned till if user has one and no manual till filter
    if assigned_till and assigned_till.get("select_till") and not filters.get("till"):
        conditions.append(f"till = '{assigned_till.get('select_till')}'")
    
    # Auto-filter by assigned branch if user has one and no manual branch filter
    if assigned_till and assigned_till.get("branch") and not filters.get("branch"):
        conditions.append(f"branch = '{assigned_till.get('branch')}'")
    
    if filters.get("from_date"):
        conditions.append("posting_date >= %(from_date)s")
    
    if filters.get("to_date"):
        conditions.append("posting_date <= %(to_date)s")
    
    if filters.get("customer_name"):
        conditions.append("customer_name LIKE %(customer_name)s")
        filters["customer_name"] = f"%{filters.get('customer_name')}%"
    
    if filters.get("branch"):
        conditions.append("branch = %(branch)s")
    
    if filters.get("till"):
        conditions.append("till = %(till)s")
    
    where_clause = " AND ".join(conditions)
    
    # Fetch data from MTA Transaction
    transactions = frappe.db.sql(f"""
        SELECT 
            posting_date,
            name as reference,
            customer_name,
            phone_number,
            branch,
            transaction_type,
            effect,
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
    
    # Get opening balance
    opening_balance = get_opening_balance(filters)
    running_balance = opening_balance
    
    # Totals tracking
    total_airtime = 0
    total_cash_in = 0
    total_cash_out = 0
    total_credit = 0
    total_debit = 0
    total_income = 0
    
    # Add opening balance row if there's an opening balance
    if opening_balance != 0:
        data.append({
            "posting_date": filters.get("from_date"),
            "reference": "",
            "customer_name": "<b>Opening Balance</b>",
            "phone_number": "",
            "branch": "",
            "airtime": None,
            "cash_in": None,
            "cash_out": None,
            "credit": opening_balance if opening_balance > 0 else None,
            "debit": abs(opening_balance) if opening_balance < 0 else None,
            "balance": opening_balance,
            "income": None,
            "is_opening": True
        })
    
    # Process transactions
    for txn in transactions:
        row = {
            "posting_date": txn.posting_date,
            "reference": txn.reference,
            "customer_name": txn.customer_name,
            "phone_number": txn.phone_number,
            "branch": txn.branch,
            "airtime": None,
            "cash_in": None,
            "cash_out": None,
            "credit": None,
            "debit": None,
            "balance": None,
            "income": txn.income
        }
        
        # Populate based on transaction_type
        if txn.transaction_type:
            transaction_type_lower = txn.transaction_type.lower()
            
            if transaction_type_lower == "cash-in":
                row["cash_in"] = flt(txn.amount, 2)
                total_cash_in += flt(txn.amount, 2)
            elif transaction_type_lower == "airtime":
                row["airtime"] = flt(txn.amount, 2)
                total_airtime += flt(txn.amount, 2)
            else:
                row["cash_out"] = flt(txn.amount, 2)
                total_cash_out += flt(txn.amount, 2)
        
        # Credit (Incoming) or Debit (Outgoing) based on effect
        if txn.effect == "Incoming":
            row["credit"] = flt(txn.amount, 2)
            total_credit += flt(txn.amount, 2)
        elif txn.effect == "Outgoing":
            row["debit"] = flt(txn.amount, 2)
            total_debit += flt(txn.amount, 2)
        
        # Track income
        income_amount = flt(txn.income, 2) if txn.income else 0
        if txn.income:
            total_income += income_amount
        
        # Calculate balance: Opening Balance + Credit (Incoming) - Cash-In - Airtime - Debit + Income
        credit_amount = row["credit"] or 0
        cash_out_amount = row["cash_out"] or 0
        airtime_amount = row["airtime"] or 0
        cash_in_amount = row["cash_in"] or 0
        debit_amount = row["debit"] or 0
        
        running_balance = running_balance + credit_amount + cash_out_amount - airtime_amount - cash_in_amount - debit_amount + income_amount
        row["balance"] = flt(running_balance, 2)
        
        data.append(row)
    
    # Add totals row
    if data:
        data.append({
            "posting_date": None,
            "reference": "",
            "customer_name": "<b>Total</b>",
            "phone_number": "",
            "branch": "",
            "airtime": total_airtime,
            "cash_in": total_cash_in,
            "cash_out": total_cash_out,
            "credit": total_credit,
            "debit": total_debit,
            "balance": running_balance,
            "income": total_income,
            "is_total": True
        })
    
    return data