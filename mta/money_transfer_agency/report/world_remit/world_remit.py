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
            "fieldname": "amount",
            "label": _("Amount"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "income",
            "label": _("Income"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "commission",
            "label": _("Comm"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "admin",
            "label": _("Admin"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "cwl",
            "label": _("Cwl"),
            "fieldtype": "Currency",
            "width": 100
        }
    ]

def get_data(filters):
    conditions = ["service = 'World Remit'", "docstatus = 1"]
    
    # Get user's assigned till from Teller doctype
    current_user = frappe.session.user
    assigned_till = frappe.db.get_value(
        "Teller",
        {"name": current_user},
        ["select_till", "branch"],
        as_dict=True
    )
    
    # Auto-filter by assigned till if user has one and no manual till filter
    if assigned_till and assigned_till.get("select_till") and not filters.get("till"):
        conditions.append(f"till = '{assigned_till.get('select_till')}'")
    
    # Auto-filter by assigned branch if user has one and no manual branch filter
    if assigned_till and assigned_till.get("branch") and not filters.get("branch"):
        conditions.append(f"branch = '{assigned_till.get('branch')}'")
    
    # Manual filters override auto-filters
    if filters.get("from_date"):
        conditions.append(f"posting_date >= '{filters.get('from_date')}'")
    
    if filters.get("to_date"):
        conditions.append(f"posting_date <= '{filters.get('to_date')}'")
    
    if filters.get("till"):
        conditions.append(f"till = '{filters.get('till')}'")
    
    if filters.get("branch"):
        conditions.append(f"branch = '{filters.get('branch')}'")
    
    where_clause = " AND ".join(conditions)
    
    data = frappe.db.sql(f"""
        SELECT 
            posting_date,
            customer_name,
            amount,
            income,
            commission,
            admin,
            cwl
        FROM 
            `tabMTA Transactions`
        WHERE 
            {where_clause}
        ORDER BY 
            posting_date ASC
    """, as_dict=1)
    
    # Add total row
    if data:
        total_amount = sum(flt(row.get('amount', 0)) for row in data)
        total_income = sum(flt(row.get('income', 0)) for row in data)
        total_commission = sum(flt(row.get('commission', 0)) for row in data)
        total_admin = sum(flt(row.get('admin', 0)) for row in data)
        total_cwl = sum(flt(row.get('cwl', 0)) for row in data)
        
        data.append({
            "posting_date": None,
            "customer_name": "<b>Total</b>",
            "amount": total_amount,
            "income": total_income,
            "commission": total_commission,
            "admin": total_admin,
            "cwl": total_cwl,
            "is_total_row": True
        })
    
    return data