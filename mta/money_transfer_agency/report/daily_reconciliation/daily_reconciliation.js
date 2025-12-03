frappe.query_reports["Daily Reconciliation"] = {
    filters: [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1
        }
    ],

    onload: function(report) {
        // Add custom button to create reconciliation from report data
        report.page.add_inner_button(__("Create Reconciliation"), function() {
            // Get the current report data
            let data = frappe.query_report.data;
            let date = frappe.query_report.get_filter_value('date') || frappe.datetime.get_today();

            // Check if there's data to create reconciliation
            if (!data || data.length === 0) {
                frappe.msgprint(__("No data available to create reconciliation"));
                return;
            }

            frappe.confirm(
                __('Create Daily Reconciliation for {0} with {1} entries?', [date, data.length]),
                function() {
                    frappe.call({
                        method: "mta.money_transfer_agency.report.daily_reconciliation.daily_reconciliation.create_daily_reconciliation",
                        args: {
                            date: date,
                            report_data: data
                        },
                        freeze: true,
                        freeze_message: __("Creating Reconciliation..."),
                        callback: function(r) {
                            if (r.message) {
                                // Refresh the report
                                frappe.query_report.refresh();

                                // Open the created document
                                frappe.set_route("Form", "Daily Reconciliation", r.message);
                            }
                        }
                    });
                }
            );
        }).addClass('btn tf-daily-reconciliation-btn');
    }
};
