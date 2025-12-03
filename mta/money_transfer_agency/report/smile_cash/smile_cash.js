// Copyright (c) 2025, Tafadzwa Barwa and contributors
// For license information, please see license.txt

frappe.query_reports["Smile Cash"] = {
	 "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.month_start(),
            "reqd": 1,
            "width": "80px"
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.month_end(),
            "reqd": 1,
            "width": "80px"
        },
        {
            "fieldname": "customer_name",
            "label": __("Customer"),
            "fieldtype": "Link",
            "options": "Customer",
            "width": "80px"
        },
        {
            "fieldname": "branch",
            "label": __("Branch"),
            "fieldtype": "Link",
            "options": "Branch",
            "width": "80px"
        },
        {
            "fieldname": "transaction_type",
            "label": __("Transaction Type"),
            "fieldtype": "Select",
            "options": "\nCash-In\nCash-Out",
            "width": "80px"
        }
    ],

    "formatter": function(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);
        
        // Highlight opening balance row
        if (data && data.is_opening) {
            value = `<span style="font-weight: bold;">${value}</span>`;
        }
        
        // Color coding for amounts
        if (column.fieldname === "balance") {
            if (data && data.balance < 0) {
                value = `<span style="color: red;">${value}</span>`;
            } else if (data && data.balance > 0) {
                value = `<span style="color: green;">${value}</span>`;
            }
        }
        
        return value;
    },

    // "onload": function(report) {
    //     // Add any custom onload functionality here
    //     report.page.add_inner_button(__("Export Detailed Report"), function() {
    //         frappe.call({
    //             method: "your_app.your_module.report.smile_cash_wallet_report.smile_cash_wallet_report.export_detailed_report",
    //             args: {
    //                 filters: report.get_values()
    //             },
    //             callback: function(r) {
    //                 if(r.message) {
    //                     window.open(r.message, '_blank');
    //                 }
    //             }
    //         });
    //     });
    // }
};