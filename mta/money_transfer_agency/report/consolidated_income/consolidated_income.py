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
    
    # Initialize grand totals
    usd_total_amount = 0
    usd_total_income = 0
    zwl_total_amount = 0
    zwl_total_income = 0

    # Get MTA Transactions data with currency information
    mta_data, mta_usd_total, mta_usd_income, mta_zwl_total, mta_zwl_income = get_mta_transactions(filters)
    data.extend(mta_data)
    
    usd_total_amount += mta_usd_total
    usd_total_income += mta_usd_income
    zwl_total_amount += mta_zwl_total
    zwl_total_income += mta_zwl_income

    # Add spacing
    data.append({
        "service": "",
        "amount": None,
        "income": None
    })

    # Get Tyche Remittance data (Transaction doctype)
    tr_data, tr_usd_total, tr_usd_income, tr_zwl_total, tr_zwl_income = get_tyche_remittance_transactions(filters)
    data.extend(tr_data)
    
    usd_total_amount += tr_usd_total
    usd_total_income += tr_usd_income
    zwl_total_amount += tr_zwl_total
    zwl_total_income += tr_zwl_income

    # Add spacing
    data.append({
        "service": "",
        "amount": None,
        "income": None
    })

    # Get Agency Banking data
    ab_data, ab_usd_total, ab_usd_income, ab_zwl_total, ab_zwl_income = get_agency_banking_transactions(filters)
    data.extend(ab_data)
    
    usd_total_amount += ab_usd_total
    usd_total_income += ab_usd_income
    zwl_total_amount += ab_zwl_total
    zwl_total_income += ab_zwl_income

    # Add grand totals at the top
    grand_totals = []
    
    # USD Grand Total
    grand_totals.append({
        "service": "<b>GRAND TOTAL (USD)</b>",
        "amount": usd_total_amount,
        "income": usd_total_income,
        "is_grand_total": True
    })
    
    # ZWIGGrand Total
    grand_totals.append({
        "service": "<b>GRAND TOTAL (ZWIG)</b>",
        "amount": zwl_total_amount,
        "income": zwl_total_income,
        "is_grand_total": True
    })
    
    # Add spacing after grand totals
    grand_totals.append({
        "service": "",
        "amount": None,
        "income": None
    })

    # Combine grand totals with the rest of the data
    final_data = grand_totals + data

    return final_data

def get_mta_transactions(filters):
    """Get MTA Transactions data grouped by service with commission handling"""
    conditions = get_mta_conditions(filters)

    query = """
        SELECT
            service,
            currency,
            SUM(IFNULL(amount, 0)) as total_amount,
            SUM(IFNULL(income, 0)) as total_income,
            SUM(IFNULL(commission, 0)) as total_commission
        FROM `tabMTA Transactions`
        WHERE
            docstatus = 1
            AND (effect IS NULL OR effect = '')
            AND ignore_validate = 0
            {conditions}
        GROUP BY service, currency
        ORDER BY service
    """.format(conditions=conditions)

    raw_data = frappe.db.sql(query, filters, as_dict=True)

    # Updated remittance_services to include Tyche Remittance
    remittance_services = [
        "World Remit", "MamaMoney", "Ria",
        "Access Forex", "Steward Remit", "Tx Money Transfer", 
        "Tyche Remittance"
    ]
    wallet_services = ["Ecocash", "InnBucks", "Omari", "Smile Cash Wallet"]

    remittance_usd_amount = 0
    remittance_usd_income = 0
    remittance_zwl_amount = 0
    remittance_zwl_income = 0
    
    wallet_usd_amount = 0
    wallet_usd_income = 0
    wallet_zwl_amount = 0
    wallet_zwl_income = 0

    data = []

    # Remittances section
    data.append({
        "service": "<b>Remittances</b>",
        "amount": None,
        "income": None,
        "is_header": True
    })

    for service in remittance_services:
        service_data_list = [item for item in raw_data if item.service == service]
        for service_data in service_data_list:
            amount = flt(service_data.total_amount, 2)
            income = flt(service_data.total_income, 2)
            currency = service_data.currency
            
            data.append({
                "service": f"{service} ({currency})",
                "amount": amount,
                "income": income
            })
            
            if currency == 'USD':
                remittance_usd_amount += amount
                remittance_usd_income += income
            elif currency == 'ZWIG':
                remittance_zwl_amount += amount
                remittance_zwl_income += income

    # Add USD total for remittances
    data.append({
        "service": "<b>Total (USD)</b>",
        "amount": remittance_usd_amount,
        "income": remittance_usd_income,
        "is_total_row": True
    })
    
    # Add ZWIGtotal for remittances if there are ZWIGtransactions
    if remittance_zwl_amount > 0 or remittance_zwl_income > 0:
        data.append({
            "service": "<b>Total (ZWIG)</b>",
            "amount": remittance_zwl_amount,
            "income": remittance_zwl_income,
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
        service_data_list = [item for item in raw_data if item.service == service]
        for service_data in service_data_list:
            amount = flt(service_data.total_amount, 2)
            income = flt(service_data.total_income, 2)
            commission = flt(service_data.total_commission, 2)
            currency = service_data.currency
            
            # Special handling for Smile Cash Wallet - add commission to income
            if service == "Smile Cash Wallet":
                income = income + commission
            
            data.append({
                "service": f"{service} ({currency})",
                "amount": amount,
                "income": income
            })
            
            if currency == 'USD':
                wallet_usd_amount += amount
                wallet_usd_income += income
            elif currency == 'ZWIG':
                wallet_zwl_amount += amount
                wallet_zwl_income += income

    # Add USD total for wallet services
    data.append({
        "service": "<b>Total (USD)</b>",
        "amount": wallet_usd_amount,
        "income": wallet_usd_income,
        "is_total_row": True
    })
    
    # Add ZWIGtotal for wallet services if there are ZWIGtransactions
    if wallet_zwl_amount > 0 or wallet_zwl_income > 0:
        data.append({
            "service": "<b>Total (ZWIG)</b>",
            "amount": wallet_zwl_amount,
            "income": wallet_zwl_income,
            "is_total_row": True
        })

    # Calculate MTA section totals
    mta_usd_total = remittance_usd_amount + wallet_usd_amount
    mta_usd_income = remittance_usd_income + wallet_usd_income
    mta_zwl_total = remittance_zwl_amount + wallet_zwl_amount
    mta_zwl_income = remittance_zwl_income + wallet_zwl_income

    return data, mta_usd_total, mta_usd_income, mta_zwl_total, mta_zwl_income

def get_tyche_remittance_transactions(filters):
    """Get Tyche Remittance data from Transaction doctype with currency"""
    conditions = get_tr_conditions(filters)

    query = """
        SELECT
            currency,
            SUM(IFNULL(amount, 0)) as total_amount,
            SUM(IFNULL(charge, 0)) as total_income
        FROM `tabTransaction`
        WHERE
            docstatus = 1
            AND transaction_status = 'Completed'
            {conditions}
        GROUP BY currency
    """.format(conditions=conditions)

    results = frappe.db.sql(query, filters, as_dict=True)

    if not results:
        return [], 0, 0, 0, 0

    data = []
    usd_total_amount = 0
    usd_total_income = 0
    zwl_total_amount = 0
    zwl_total_income = 0

    # Tyche Remittance section
    data.append({
        "service": "<b>Tyche Remittance</b>",
        "amount": None,
        "income": None,
        "is_header": True
    })

    for result in results:
        currency = result.currency
        amount = flt(result.total_amount, 2)
        income = flt(result.total_income, 2)

        data.append({
            "service": f"Tyche Remittance ({currency})",
            "amount": amount,
            "income": income
        })

        if currency == 'USD':
            usd_total_amount += amount
            usd_total_income += income
        elif currency == 'ZWIG':
            zwl_total_amount += amount
            zwl_total_income += income

    # Add totals by currency
    if usd_total_amount > 0 or usd_total_income > 0:
        data.append({
            "service": "<b>Total (USD)</b>",
            "amount": usd_total_amount,
            "income": usd_total_income,
            "is_total_row": True
        })
    
    if zwl_total_amount > 0 or zwl_total_income > 0:
        data.append({
            "service": "<b>Total (ZWIG)</b>",
            "amount": zwl_total_amount,
            "income": zwl_total_income,
            "is_total_row": True
        })

    return data, usd_total_amount, usd_total_income, zwl_total_amount, zwl_total_income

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
        return [], 0, 0, 0, 0

    data = []
    usd_total_amount = 0
    usd_total_income = 0
    zwl_total_amount = 0
    zwl_total_income = 0

    # Add Agency Banking header
    data.append({
        "service": "<b>Agency Banking</b>",
        "amount": None,
        "income": None,
        "is_header": True,
        "is_main_header": True
    })

    # Process each currency group
    for currency in ['USD', 'ZWIG']:
        currency_data = [row for row in raw_data if row.currency == currency]
        if not currency_data:
            continue
            
        currency_total_amount = 0
        currency_total_income = 0

        # Add services for this currency
        for row in currency_data:
            amount = flt(row.total_amount, 2)
            income = flt(row.total_income, 2)

            data.append({
                "service": row.service_currency,
                "amount": amount,
                "income": income
            })

            currency_total_amount += amount
            currency_total_income += income

            # Add to grand totals
            if currency == 'USD':
                usd_total_amount += amount
                usd_total_income += income
            elif currency == 'ZWIG':
                zwl_total_amount += amount
                zwl_total_income += income

        # Add currency total
        data.append({
            "service": f"<b>Total ({currency})</b>",
            "amount": currency_total_amount,
            "income": currency_total_income,
            "is_total_row": True
        })

        # Add spacing between currency groups
        if currency != 'ZWIG' and any(row for row in raw_data if row.currency == 'ZWIG'):
            data.append({
                "service": "",
                "amount": None,
                "income": None
            })

    return data, usd_total_amount, usd_total_income, zwl_total_amount, zwl_total_income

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

def get_tr_conditions(filters):
    """Build SQL conditions for Transaction (Tyche Remittance)"""
    conditions = ""

    if filters.get("from_date"):
        conditions += " AND posting_date >= %(from_date)s"

    if filters.get("to_date"):
        conditions += " AND posting_date <= %(to_date)s"

    if filters.get("branch"):
        conditions += " AND created_branch = %(branch)s"

    if filters.get("till"):
        conditions += " AND created_till = %(till)s"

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