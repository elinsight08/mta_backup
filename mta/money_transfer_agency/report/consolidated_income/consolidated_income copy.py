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
    
    # Get MTA Transactions data
    mta_data = get_mta_transactions(filters)
    data.extend(mta_data)
    
    # Add spacing
    data.append({
        "service": "",
        "amount": None,
        "income": None
    })
    
    # Get Agency Banking data
    ab_data = get_agency_banking_transactions(filters)
    data.extend(ab_data)
    
    return data

def get_mta_transactions(filters):
    """Get MTA Transactions data grouped by service"""
    conditions = get_mta_conditions(filters)
    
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
            {conditions}
        GROUP BY service
        ORDER BY service
    """.format(conditions=conditions)
    
    raw_data = frappe.db.sql(query, filters, as_dict=True)
    
    remittance_services = [
        "World Remit", "MamaMoney", "Ria", 
        "Access Forex", "Steward Remit", "Tx Money Transfer"
    ]
    wallet_services = ["Ecocash", "InnBucks", "Omari"]
    
    remittance_total_amount = 0
    remittance_total_income = 0
    wallet_total_amount = 0
    wallet_total_income = 0
    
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
            remittance_total_amount += amount
            remittance_total_income += income
    
    data.append({
        "service": "<b>Total</b>",
        "amount": remittance_total_amount,
        "income": remittance_total_income,
        "is_total_row": True
    })
    
    data.append({
        "service": "",
        "amount": None,
        "income": None
    })
    
    # Wallet Services section
    data.append({
        "service": "<b>Wallet Services</b>",
        "amount": None,
        "income": None,
        "is_header": True
    })
    
    for service in wallet_services:
        service_data = next((item for item in raw_data if item.service == service), None)
        if service_data:
            amount = flt(service_data.total_amount, 2)
            income = flt(service_data.total_income, 2)
            data.append({
                "service": service,
                "amount": amount,
                "income": income
            })
            wallet_total_amount += amount
            wallet_total_income += income
    
    data.append({
        "service": "<b>Total</b>",
        "amount": wallet_total_amount,
        "income": wallet_total_income,
        "is_total_row": True
    })
    
    return data

def get_agency_banking_transactions(filters):
    """Get Agency Banking transactions grouped by currency"""
    conditions = get_ab_conditions(filters)
    
    query = """
        SELECT 
            CONCAT(service, ' ', currency) as service_currency,
            currency,
            service,
            SUM(IFNULL(amount, 0)) as total_amount,
            SUM(IFNULL(income, 0)) as total_income
        FROM `tabAB Transaction`
        WHERE 
            docstatus = 1
            {conditions}
        GROUP BY service, currency
        ORDER BY currency, service
    """.format(conditions=conditions)
    
    raw_data = frappe.db.sql(query, filters, as_dict=True)
    
    if not raw_data:
        return []
    
    data = []
    
    # Group by currency
    currencies = {}
    for row in raw_data:
        currency = row.currency
        if currency not in currencies:
            currencies[currency] = []
        currencies[currency].append(row)
    
    # Add Agency Banking header
    data.append({
        "service": "<b>Agency Banking</b>",
        "amount": None,
        "income": None,
        "is_header": True,
        "is_main_header": True
    })
    
    # Process each currency group
    for currency in sorted(currencies.keys()):
        currency_total_amount = 0
        currency_total_income = 0
        
        # Add services for this currency
        for row in currencies[currency]:
            amount = flt(row.total_amount, 2)
            income = flt(row.total_income, 2)
            
            data.append({
                "service": row.service_currency,
                "amount": amount,
                "income": income
            })
            
            currency_total_amount += amount
            currency_total_income += income
        
        # Add currency total
        data.append({
            "service": "<b>Total</b>",
            "amount": currency_total_amount,
            "income": currency_total_income,
            "is_total_row": True
        })
        
        # Add spacing between currency groups
        if currency != sorted(currencies.keys())[-1]:
            data.append({
                "service": "",
                "amount": None,
                "income": None
            })
    
    return data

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

def get_ab_conditions(filters):
    """Build SQL conditions for AB Transaction"""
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