// Copyright (c) 2025, Tafadzwa Barwa and contributors
// For license information, please see license.txt

frappe.query_reports["Tx Money Transfer"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.month_start(),
            "reqd": 1,
            "width": "100px"
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1,
            "width": "100px"
        },
        {
            "fieldname": "branch",
            "label": __("Branch"),
            "fieldtype": "Link",
            "options": "Branch",
            "width": "100px"
        },
        {
            "fieldname": "till",
            "label": __("Till"),
            "fieldtype": "Link",
            "options": "Teller",
            "width": "100px",
            "get_query": function() {
                return {
                    filters: {
                        "docstatus": 1
                    }
                };
            }
        },
        {
            "fieldname": "customer_name",
            "label": __("Customer Name"),
            "fieldtype": "Data",
            "width": "120px"
        },
        // {
        //     "fieldname": "region",
        //     "label": __("Region"),
        //     "fieldtype": "Select",
        //     "options": "\nLocal\nInternational",
        //     "width": "120px"
        // }
    ]
};