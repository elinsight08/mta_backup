# Copyright (c) 2025, Tafadzwa Barwa and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import today
from frappe.utils import flt

def execute(filters: dict | None = None):
    """Return columns and data for the report.

    This is the main entry point for the report. It accepts the filters as a
    dictionary and should return columns and data. It is called by the framework
    every time the report is refreshed or a filter is updated.
    """
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns() -> list[dict]:
    """Return columns for the report.

    One field definition per column, just like a DocType field definition.
    """
    return [
        {
            "label": _("Service"),
            "fieldname": "service",
            "fieldtype": "Data",
            "width": 300
        },
        {
            "label": _("Total Pay-In"),
            "fieldname": "total_cash_in",
            "fieldtype": "Currency",
            "width": 150
        },
        {
            "label": _("Total Pay-Out"),
            "fieldname": "total_cash_out",
            "fieldtype": "Currency",
            "width": 150
        },
        {
            "label": _("Total Income"),
            "fieldname": "total_income",
            "fieldtype": "Currency",
            "width": 150
        }
    ]

def get_data(filters) -> list[list]:
    """Return data for the report.

    The report data is a list of rows, with each row being a list of cell values.
    """
    # Get the date from filters or use today
    date = filters.get("date") if filters else today()
    if not filters:
        filters = {}

    data = []

    # Get Tyche Remittance data (Transaction doctype)
    tr_data = get_tyche_remittance_transactions(filters)
    data.extend(tr_data)

    wallet_services = get_wallet_services_transactions(filters)
    data.extend(wallet_services)

    agency_services = get_agency_services_transactions(filters)
    data.extend(agency_services)

    capex_services = capex_services_transactions(filters)
    data.extend(capex_services)

    b2b_bdc_services = back_to_back_bdc_transactions(filters)
    data.extend(b2b_bdc_services)

    # Add spacing
    data.append({
        "service": "",
        "total_cash_in": None,
        "total_cash_out": None,
        "total_income": None
    })

    return data

def get_tr_conditions(filters):
    """Build SQL conditions for Transaction (Tyche Remittance)"""
    conditions = ""

    # if filters.get("from_date"):
    #     conditions += " AND posting_date >= %(from_date)s"

    # if filters.get("to_date"):
    #     conditions += " AND posting_date <= %(to_date)s"

    # if filters.get("branch"):
    #     conditions += " AND created_branch = %(branch)s"

    if filters.get("till"):
        conditions += " AND created_till = %(till)s"

    return conditions


# Function to calculate totals for the day
def calculate_totals(till):
	cash_in = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabTransaction`
		WHERE owner=%s AND cash_in=1 AND posting_date = %s
	""", (frappe.session.user, today()))[0][0]

	cash_out = frappe.db.sql("""
		SELECT COALESCE(SUM(receiver_amount), 0) FROM `tabTransaction`
		WHERE withdrawn_by=%s AND cash_out=1 AND withdrawal_date = %s
	""", (frappe.session.user, today()))[0][0]

	allocations = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabFloat Allocation`
		WHERE to_till=%s AND posting_date = %s AND docstatus=1 AND destination_type = 'Till'
	""", (till, today()))[0][0]

	from_til_allocations = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabFloat Allocation`
		WHERE from_till=%s AND posting_date = %s AND docstatus=1 AND source_type = 'Till'
	""", (till, today()))[0][0]

	charges = frappe.db.sql("""
		SELECT COALESCE(SUM(charge), 0) FROM `tabTransaction`
		WHERE owner=%s AND cash_in=1 AND posting_date = %s
	""", (frappe.session.user, today()))[0][0]

	return cash_in, cash_out, allocations, charges, from_til_allocations

def get_tyche_remittance_transactions(filters):
    """Get Tyche Remittance data from Transaction doctype"""
    conditions = get_tr_conditions(filters)
    till = 'Test Till2'
    cash_in, cash_out, allocations, charges, from_til_allocations = calculate_totals(till)


    total_cash_in = flt(cash_in, 2)
    total_cash_out = flt(cash_out, 2)
    total_income = flt(charges, 2)

    # # Only return data if there are actual transactions
    # if total_cash_in == 0 and total_cash_out == 0:
    #     return []

    data = []

    # Tyche Remittance section
    data.append({
        "service": "<b>Remittance Services (USD)</b>",
        "total_cash_in": None,
        "total_cash_out": None,
        "total_income": None,
        "is_header": True
    })

    data.append({
        "service": "Tyche Remittance",
        "total_cash_in": total_cash_in,
        "total_cash_out": total_cash_out,
        "total_income": total_income
    })


    return data


def get_wallet_services_conditions(filters):
    """Build SQL conditions for MTA Transactions"""
    # till = 'Test Till2'
    conditions = ''

    return conditions

def get_wallet_services_transactions(filters):
    """Get MTA Transactions data grouped by service with commission handling"""
    wallet_services = ["Ecocash", "InnBucks", "Omari", "Smile Cash Wallet"]
    only_withdrawal_services = ["World Remit", "MamaMoney", "Ria" ]
    remittance_services = ["Access Forex", "Steward Remit", "Tx Money Transfer"]
    # eco_cash_in, eco_cash_out = wallet_calculate_totals()

    data = []


    for service in only_withdrawal_services:
        cash_in, cash_out, airtime, deposit, withdrawal, income, commission= for_withdrawal_calculate_totals(service)
        total_cash_in = flt(0, 2)
        total_cash_out = flt(cash_out, 2)
        total_income = flt(income, 2)


        data.append({
			"service": service,
			"total_cash_in": total_cash_in ,
			"total_cash_out": total_cash_out,
			"total_income": total_income
		})

    for service in remittance_services:
        cash_in, cash_out, airtime, deposit, withdrawal, income, commission= wallet_calculate_totals(service)
        total_cash_in = flt(cash_in, 2)
        total_cash_out = flt(cash_out, 2)
        total_income = flt(income, 2)


        data.append({
            "service": service,
            "total_cash_in": total_cash_in,
            "total_cash_out": total_cash_out,
            "total_income": total_income
        })
    data.append({
		"service": "<b>Wallet Services (USD)</b>",
		"total_cash_in": None,
		"total_cash_out": None,
		"total_income": None,
		"is_header": True
	})
    # Wallet Services section
    for service in wallet_services:
        cash_in, cash_out, airtime, deposit, withdrawal, income, commission= wallet_calculate_totals(service)
        total_cash_in = flt(cash_in, 2)
        total_cash_out = flt(cash_out, 2)
        airtime = flt(airtime, 2)
        total_income = flt(income, 2)
        if service == "Smile Cash Wallet":
            total_income += flt(commission, 2)

        # if total_cash_in == 0 and total_cash_out == 0:
        #     continue

        data.append({
			"service": service,
			"total_cash_in": total_cash_in + airtime + withdrawal,
			"total_cash_out": total_cash_out + deposit,
			"total_income": total_income
		})

    return data

def back_to_back_bdc_transactions(filters):
	cash_in, cash_out, income = back_to_back_bdc_calculate_totals("USD")
	data = []
	data.append({
		"service": f"<b>Bureau De Change (Back to Back)</b>",
		"total_cash_in": None,
		"total_cash_out": None,
		"total_income": None,
		"is_header": True
	})
	data.append({
			"service": f"Bureau De Change (USD) ",
			"total_cash_in": cash_in,
			"total_cash_out": cash_out,
			"total_income": income
		})

	return data

def  capex_services_transactions(filters):
	"""Get Capex Transactions data grouped by service with commission handling"""
	data = []
	data.append({
		"service": "<b>Capex & Opex Expenses</b>",
		"total_cash_in": None,
		"total_cash_out": None,
		"total_income": None,
		"is_header": True
	})
	# Wallet Services section
	withdrawal = capex_calculate_totals('USD')
	data.append({
			"service": f"Expenses (USD) ",
			"total_cash_in": 0,
			"total_cash_out": withdrawal,
			"total_income": 0
		})
	withdrawal = capex_calculate_totals('ZWIG')
	data.append({
			"service": f"Expenses (ZWIG) ",
			"total_cash_in": 0,
			"total_cash_out": withdrawal,
			"total_income": 0
		})

	return data

def get_agency_services_transactions(filters):
    """Get AB Transactions data grouped by service with commission handling"""
    agency_services = ["ZB Bank", "CBZ Bank", "ZESA - CBZ",  "ZESA - ZB", "DSTV - CBZ", "DSTV - ZB", "School Fees - CBZ", "School Fees - ZB"]


    data = []

    data.append({
		"service": "<b>Agency Banking (USD)</b>",
		"total_cash_in": None,
		"total_cash_out": None,
		"total_income": None,
		"is_header": True
	})

    # Wallet Services section
    for service in agency_services:
        deposit, withdrawal, income = agency_banking_calculate_totals(service, 'USD')


        data.append({
			"service": f"{service} ",
			"total_cash_in": deposit,
			"total_cash_out": withdrawal,
			"total_income": income
		})
    deposit_zwl_amount = 0
    withdrawal_zwl_amount = 0
    income_zwl_amount = 0
    data.append({
		"service": "<b>Agency Banking (ZWIG)</b>",
		"total_cash_in": None,
		"total_cash_out": None,
		"total_income": None,
		"is_header": True
	})
    for service in agency_services:
        deposit, withdrawal, income = agency_banking_calculate_totals(service, 'ZWIG')
        deposit_zwl_amount += deposit
        withdrawal_zwl_amount += withdrawal
        income_zwl_amount += income
        print("=====servdeposit_zwl_amountice=====", deposit_zwl_amount)
        data.append({
			"service": f"{service}",
			"total_cash_in": deposit,
			"total_cash_out": withdrawal,
			"total_income": income
		})


    return data

def back_to_back_bdc_calculate_totals(currency):

	cash_in = frappe.db.sql("""
		SELECT COALESCE(SUM(amount_sold), 0) FROM `tabTransaction BDC`
		WHERE owner=%s AND posting_date = %s AND docstatus=1 AND status='Completed' AND selling_currency=%s
	""", (frappe.session.user, today(), currency))[0][0]

	cash_out = frappe.db.sql("""
		SELECT COALESCE(SUM(total_to_receive), 0) FROM `tabTransaction BDC`
		WHERE owner=%s AND posting_date = %s AND docstatus=1 AND status='Completed' AND selling_currency=%s
	""", (frappe.session.user, today(), currency))[0][0]

	income = frappe.db.sql("""
		SELECT COALESCE(SUM(margin), 0) FROM `tabTransaction BDC`
		WHERE owner=%s AND posting_date = %s AND docstatus=1 AND status='Completed' AND selling_currency=%s
	""", (frappe.session.user, today(), currency))[0][0]

	return cash_in, cash_out, income

def agency_banking_calculate_totals(service, currency):

	deposit = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabAB Transaction`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1 AND transaction_type='Cash-In' AND currency=%s
	""", (frappe.session.user, today(), service, currency))[0][0]

	withdrawal = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabAB Transaction`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1 AND transaction_type='' AND currency=%s
	""", (frappe.session.user, today(), service, currency))[0][0]

	income = frappe.db.sql("""
		SELECT COALESCE(SUM(income), 0) FROM `tabAB Transaction`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1 AND currency=%s
	""", (frappe.session.user, today(), service, currency))[0][0]



	return deposit, withdrawal, income

def capex_calculate_totals(currency):
	withdrawal = frappe.db.sql("""
		SELECT COALESCE(SUM(expense_amount), 0) FROM `tabExpense Management`
		WHERE owner=%s AND expense_date = %s AND  docstatus=1  AND currency=%s
	""", (frappe.session.user, today(), currency))[0][0]

	return withdrawal

def wallet_calculate_totals(service):
	cash_in = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND transaction_type='Cash-In' AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	cash_out = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND transaction_type='Cash-Out' AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	airtime = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND transaction_type='Airtime' AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	deposit = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND ignore_validate=1 AND posting_date = %s AND service=%s AND docstatus=1 AND effect='Incoming'
	""", (frappe.session.user, today(), service))[0][0]

	withdrawal = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND ignore_validate=1 AND posting_date = %s AND service=%s AND docstatus=1 AND effect='Outgoing'
	""", (frappe.session.user, today(), service))[0][0]

	income = frappe.db.sql("""
		SELECT COALESCE(SUM(income), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	commission = frappe.db.sql("""
		SELECT COALESCE(SUM(commission), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	return cash_in, cash_out, airtime, deposit, withdrawal, income, commission

def for_withdrawal_calculate_totals(service):
	cash_in = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s  AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	cash_out = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	airtime = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND transaction_type='Airtime' AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	deposit = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND ignore_validate=1 AND posting_date = %s AND service=%s AND docstatus=1 AND effect='Incoming'
	""", (frappe.session.user, today(), service))[0][0]

	withdrawal = frappe.db.sql("""
		SELECT COALESCE(SUM(amount), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND ignore_validate=1 AND posting_date = %s AND service=%s AND docstatus=1 AND effect='Outgoing'
	""", (frappe.session.user, today(), service))[0][0]

	income = frappe.db.sql("""
		SELECT COALESCE(SUM(income), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	commission = frappe.db.sql("""
		SELECT COALESCE(SUM(commission), 0) FROM `tabMTA Transactions`
		WHERE owner=%s AND posting_date = %s AND service=%s AND docstatus=1
	""", (frappe.session.user, today(), service))[0][0]

	return cash_in, cash_out, airtime, deposit, withdrawal, income, commission


@frappe.whitelist()
def create_daily_reconciliation(date, report_data):
    """Create a new Daily Reconciliation document from report data"""
    try:
        import json

        # Parse the report data if it's a string
        if isinstance(report_data, str):
            report_data = json.loads(report_data)
            print(report_data)

        # Check if reconciliation already exists for this date
        # if frappe.db.exists("Daily Reconciliation", {"posting_date": date}):
        #     frappe.throw(_("Reconciliation already exists for {0}").format(date))

        # # Create new reconciliation document
        # doc = frappe.new_doc("Daily Reconciliation")
        # doc.posting_date = date

        # # Add child table entries from report data
        # # Assuming you have a child table field called "reconciliation_details"
        # for row in report_data:
        #     child = doc.append("reconciliation_details", {})
        #     child.branch = row[0]
        #     child.currency = row[1]
        #     child.opening_balance = row[2]
        #     child.total_in = row[3]
        #     child.total_out = row[4]
        #     child.closing_balance = row[5]

        # doc.insert()
        # frappe.db.commit()

        frappe.msgprint(_("Daily Reconciliation created successfully"))
        # return doc.name

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), _("Daily Reconciliation Creation Error"))
        frappe.throw(_("Error creating reconciliation: {0}").format(str(e)))
