# Copyright (c) 2025, Tafadzwa Barwa and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt

def execute(filters=None):
    """Return columns and data for the report."""
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    """Return columns for the report."""
    return [
        {
            "label": _("Service"),
            "fieldname": "service",
            "fieldtype": "Data",
            "width": 200
        },
        {
            "label": _("Amount"),
            "fieldname": "amount",
            "fieldtype": "Currency",
            "width": 150
        },
        {
            "label": _("Income"),
            "fieldname": "income",
            "fieldtype": "Currency",
            "width": 150
        }
    ]

def get_data(filters):
    """Return data for the report."""
    if not filters:
        filters = {}

    data = []
    
    # Get Remittance data (World Remit, MamaMoney, Ria - USD only)
    remit_data, usd_total_amount, usd_total_income = get_remittance_transactions(filters)
    data.extend(remit_data)

    # Add grand total at the top
    grand_totals = []
    
    # USD Grand Total
    grand_totals.append({
        "service": "<b>GRAND TOTAL (USD)</b>",
        "amount": usd_total_amount,
        "income": usd_total_income,
        "is_grand_total": True
    })
    
    # Add spacing after grand total
    grand_totals.append({
        "service": "",
        "amount": None,
        "income": None
    })

    # Combine grand total with the rest of the data
    final_data = grand_totals + data

    return final_data

def get_remittance_transactions(filters):
    """Get Remittance data for World Remit, MamaMoney, and Ria - USD only"""
    conditions = get_mta_conditions(filters)

    # Only select the three remittance services and USD currency
    query = """
        SELECT
            service,
            SUM(IFNULL(amount, 0)) as total_amount,
            SUM(IFNULL(income, 0)) as total_income
        FROM `tabMTA Transactions`
        WHERE
            docstatus = 1
            AND (effect IS NULL OR effect = '')
            AND ignore_validate = 0
            AND service IN ('World Remit', 'MamaMoney', 'Ria')
            AND currency = 'USD'
            {conditions}
        GROUP BY service
        ORDER BY service
    """.format(conditions=conditions)

    raw_data = frappe.db.sql(query, filters, as_dict=True)

    remittance_services = ["World Remit", "MamaMoney", "Ria"]

    total_amount = 0
    total_income = 0

    data = []

    # Remittances section
    data.append({
        "service": "<b>Remittances</b>",
        "amount": None,
        "income": None,
        "is_header": True
    })

    for service in remittance_services:
        service_data = next((item for item in raw_data if item.service == service), None)
        if service_data:
            amount = flt(service_data.total_amount, 2)
            income = flt(service_data.total_income, 2)
            
            data.append({
                "service": service,
                "amount": amount,
                "income": income
            })
            
            total_amount += amount
            total_income += income

    # Add total for remittances
    data.append({
        "service": "<b>Total (USD)</b>",
        "amount": total_amount,
        "income": total_income,
        "is_total_row": True
    })

    return data, total_amount, total_income

def get_mta_conditions(filters):
    """Build SQL conditions for MTA Transactions"""
    conditions = ""

    if filters.get("from_date"):
        conditions += " AND posting_date >= %(from_date)s"

    if filters.get("to_date"):
        conditions += " AND posting_date <= %(to_date)s"

    if filters.get("branch"):
        conditions += " AND branch = %(branch)s"

    if filters.get("till"):
        conditions += " AND till = %(till)s"

    return conditions