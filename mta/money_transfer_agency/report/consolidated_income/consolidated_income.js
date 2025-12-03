// Copyright (c) 2025, Tafadzwa Barwa and contributors
// For license information, please see license.txt

frappe.query_reports["Consolidated Income"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            "reqd": 1
        },
        {
            "fieldname": "to_date", 
            "label": __("To Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1
        },
        {
            "fieldname": "branch",
            "label": __("Branch"),
            "fieldtype": "Link",
            "options": "Branch"
        },
        {
            "fieldname": "till",
            "label": __("Till"),
            "fieldtype": "Link", 
            "options": "Till"
        }
    ],
    
    "formatter": function (value, row, column, data, default_formatter) {
        if (data && data.is_header) {
            if (column.fieldname === 'service') {
                return '<div style="font-weight: bold; background-color: #e3f2fd; color: #1976d2; padding: 8px;">' + value + '</div>';
            }
            return '';
        }
        
        if (data && data.is_total_row) {
            if (column.fieldname === 'service') {
                return '<div style="font-weight: bold; background-color: #f5f5f5; padding: 8px;">' + value + '</div>';
            }
            if (column.fieldname === 'amount' || column.fieldname === 'income') {
                return '<div style="font-weight: bold; background-color: #f5f5f5; padding: 8px;">' + format_currency(value, frappe.defaults.get_default("currency")) + '</div>';
            }
        }
        
        if ((column.fieldname === 'amount' || column.fieldname === 'income') && value !== null && !isNaN(value)) {
            return format_currency(value, frappe.defaults.get_default("currency"));
        }
        
        if (data && data.service === '' && value === null) {
            return '';
        }
        
        return default_formatter(value, row, column, data);
    }
};