frappe.query_reports["Access Forex"] = {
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