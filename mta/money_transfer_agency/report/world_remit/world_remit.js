// Copyright (c) 2025, Tafadzwa Barwa and contributors
// For license information, please see license.txt

frappe.query_reports["World Remit"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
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
            "fieldname": "till",
            "label": __("Till"),
            "fieldtype": "Link",
            "options": "Till",
            "width": "100px"
        },
        {
            "fieldname": "branch",
            "label": __("Branch"),
            "fieldtype": "Link",
            "options": "Branch",
            "width": "100px"
        }
    ],
    
    "formatter": function(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);
        
        // Highlight negative values in red for admin and cwl columns
        if (column.fieldname === "admin" || column.fieldname === "cwl") {
            if (data[column.fieldname] < 0) {
                value = "<span style='color:red'>" + value + "</span>";
            }
        }
        
        // Highlight commission in green
        if (column.fieldname === "commission" && data[column.fieldname] > 0) {
            value = "<span style='color:green'>" + value + "</span>";
        }
        
        return value;
    },
    
    "onload": function(report) {
        // Add custom buttons if needed
        // report.page.add_inner_button(__("Export"), function() {
        //     frappe.query_report.export_report();
        // });
    }
};