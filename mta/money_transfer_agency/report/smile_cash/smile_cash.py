# Copyright (c) 2025, Your Company
# License: MIT

import frappe
from frappe import _
from frappe.utils import flt

def execute(filters=None):
    """
    Smile Cash Wallet Report
    Shows wallet transactions with running balance
    """
    columns = get_columns()
    data = get_data(filters)
    
    return columns, data


def get_columns():
    """Define report columns"""
    return [
        {
            "fieldname": "posting_date",
            "label": _("Posting Date"),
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
            "fieldname": "branch",
            "label": _("Branch"),
            "fieldtype": "Data",
            "width": 120
        },
        {
            "fieldname": "cash_in",
            "label": _("Cash In"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "cash_out",
            "label": _("Cash Out"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "commission",
            "label": _("Commission"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "credit",
            "label": _("Credit"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "debit",
            "label": _("Debit"),
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "fieldname": "balance",
            "label": _("Balance"),
            "fieldtype": "Currency",
            "width": 130
        }
    ]


def get_opening_balance(filters):
    """
    Calculate opening balance from transactions before the from_date
    Opening Balance = Sum(Incoming) - Sum(Outgoing) before from_date
    """
    if not filters.get("from_date"):
        return 0.0
    
    # Build conditions for previous transactions
    conditions = ["docstatus = 1", "service = 'Smile Cash Wallet'"]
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
            effect,
            amount
        FROM 
            `tabMTA Transactions`
        WHERE 
            {where_clause}
    """, filters, as_dict=1)
    
    # Calculate opening balance
    total_incoming = 0.0
    total_outgoing = 0.0
    
    for txn in previous_txns:
        effect = txn.get('effect')
        amount = flt(txn.get('amount', 0), 2)
        
        if effect == "Incoming":
            total_incoming += amount
        elif effect == "Outgoing":
            total_outgoing += amount
    
    # Opening Balance = Incoming - Outgoing
    opening_balance = total_incoming - total_outgoing
    
    return opening_balance


def get_data(filters):
    """Fetch and process data"""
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
    conditions = ["docstatus = 1", "service = 'Smile Cash Wallet'"]
    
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
    
    if filters.get("transaction_type"):
        conditions.append("transaction_type = %(transaction_type)s")
    
    where_clause = " AND ".join(conditions)
    
    # Query to get all relevant transactions
    query = """
    SELECT 
        name,
        posting_date,
        customer_name,
        branch,
        transaction_type,
        effect,
        amount,
        income,
        commission,
        (COALESCE(income, 0) + COALESCE(commission, 0)) as total_commission,
        ignore_validate,
        currency,
        till
    FROM 
        `tabMTA Transactions`
    WHERE 
        {where_clause}
    ORDER BY 
        posting_date, creation
""".format(where_clause=where_clause)  
    
    raw_data = frappe.db.sql(query, filters, as_dict=1)
    
    # Get opening balance from historical transactions
    opening_balance = get_opening_balance(filters)
    
    # Process data
    processed_data = []
    running_balance = opening_balance
    
    # Initialize totals
    total_cash_in = 0
    total_cash_out = 0
    total_commission = 0
    total_credit = 0
    total_debit = 0
    
    # Add opening balance row
    if opening_balance != 0:
        processed_data.append({
            'posting_date': filters.get("from_date"),
            'customer_name': '<b>Opening Balance</b>',
            'branch': None,
            'cash_in': None,
            'cash_out': None,
            'commission': None,
            'credit': opening_balance if opening_balance > 0 else None,
            'debit': abs(opening_balance) if opening_balance < 0 else None,
            'balance': opening_balance,
            'is_opening': True
        })
    
    # Group transactions by customer and date for better organization
    customer_transactions = {}
    
    for row in raw_data:
        customer = row.get('customer_name')
        posting_date = row.get('posting_date')
        branch = row.get('branch')
        
        key = f"{customer}_{branch}_{posting_date}"
        if key not in customer_transactions:
            customer_transactions[key] = {
                'customer_name': customer,
                'posting_date': posting_date,
                'branch': branch,
                'transactions': []
            }
        customer_transactions[key]['transactions'].append(row)
    
    # Process each customer's transactions by date
    for key, customer_data in sorted(customer_transactions.items(), 
                                   key=lambda x: (x[1]['posting_date'], x[1]['customer_name'])):
        customer = customer_data['customer_name']
        posting_date = customer_data['posting_date']
        branch = customer_data['branch']
        transactions = customer_data['transactions']
        
        cash_in_total = 0
        cash_out_total = 0
        commission_total = 0
        credit_total = 0
        debit_total = 0
        
        for trans in transactions:
            trans_type = trans.get('transaction_type')
            effect = trans.get('effect')
            actual_amount = trans.get('amount', 0)
            total_commission_amount = trans.get('total_commission', 0)
            
            # Track transaction type totals
            if trans_type == 'Cash-In':
                cash_in_total += actual_amount
                # Cash-In: DEDUCT from balance (money going out to customer)
                running_balance -= actual_amount
            elif trans_type == 'Cash-Out':
                cash_out_total += actual_amount
                # Cash-Out: ADD to balance (money coming in from customer)
                running_balance += actual_amount
            elif trans_type == 'Float-In':
                # Float-In: handled by effect
                pass
            elif trans_type == 'Float-Out':
                # Float-Out: handled by effect
                pass
            
            # Track commission
            commission_total += total_commission_amount
            # Commission: ADD to balance (income)
            running_balance += total_commission_amount
            
            # Track Credit/Debit based on effect
            if effect == "Incoming":
                credit_total += actual_amount
                # Incoming: ADD to balance (money coming in)
                running_balance += actual_amount
            elif effect == "Outgoing":
                debit_total += actual_amount
                # Outgoing: DEDUCT from balance (money going out)
                running_balance -= actual_amount
        
        # Update grand totals
        total_cash_in += cash_in_total
        total_cash_out += cash_out_total
        total_commission += commission_total
        total_credit += credit_total
        total_debit += debit_total
        
        # Add customer summary row for the date
        processed_data.append({
            'posting_date': posting_date,
            'customer_name': customer,
            'branch': branch,
            'cash_in': cash_in_total if cash_in_total > 0 else None,
            'cash_out': cash_out_total if cash_out_total > 0 else None,
            'commission': commission_total if commission_total != 0 else None,
            'credit': credit_total if credit_total > 0 else None,
            'debit': debit_total if debit_total > 0 else None,
            'balance': running_balance
        })
    
    # Add totals row at the end
    if processed_data:
        processed_data.append({
            'posting_date': None,
            'customer_name': '<b>Totals</b>',
            'branch': None,
            'cash_in': total_cash_in,
            'cash_out': total_cash_out,
            'commission': total_commission,
            'credit': total_credit,
            'debit': total_debit,
            'balance': running_balance,
            'is_total': True
        })
    
    return processed_data


def get_report_summary(data, filters):
    """
    Add summary cards at the top of the report
    """
    if not data:
        return []
    
    # Get final balance (last row before totals)
    final_balance = data[-2].get('balance', 0) if len(data) > 1 else 0
    
    # Calculate totals from the totals row
    totals_row = None
    for row in data:
        if row.get('is_total'):
            totals_row = row
            break
    
    if totals_row:
        total_cash_in = totals_row.get('cash_in', 0)
        total_cash_out = totals_row.get('cash_out', 0)
        total_commission = totals_row.get('commission', 0)
        total_credit = totals_row.get('credit', 0)
        total_debit = totals_row.get('debit', 0)
    else:
        total_cash_in = 0
        total_cash_out = 0
        total_commission = 0
        total_credit = 0
        total_debit = 0
    
    return [
        {
            "value": final_balance,
            "label": _("Current Balance"),
            "datatype": "Currency",
            "currency": "USD"
        },
        {
            "value": total_cash_in,
            "label": _("Total Cash In"),
            "datatype": "Currency",
            "currency": "USD"
        },
        {
            "value": total_cash_out,
            "label": _("Total Cash Out"),
            "datatype": "Currency",
            "currency": "USD"
        },
        {
            "value": total_commission,
            "label": _("Total Commission"),
            "datatype": "Currency",
            "currency": "USD"
        },
        {
            "value": total_credit,
            "label": _("Total Credit"),
            "datatype": "Currency",
            "currency": "USD"
        },
        {
            "value": total_debit,
            "label": _("Total Debit"),
            "datatype": "Currency",
            "currency": "USD"
        }
    ]