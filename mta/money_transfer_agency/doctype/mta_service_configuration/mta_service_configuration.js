// Copyright (c) 2025, Tafadzwa Barwa and contributors
// For license information, please see license.txt

frappe.ui.form.on("MTA Service Configuration", {
    refresh(frm) {
        frm.set_query("service", function() {
            return {
                filters: [
                    ["MTA Service", "auto_commission", "=", 1],
                    // ["Service", "disabled", "=", 0]  // Additional filter
                ]
            };
        });
    },

    // You can also set it on setup to apply on form load
    setup(frm) {
        frm.set_query("service", function() {
            return {
                filters: {
                    "auto_commission": 1
                }
            };
        });
    }
});
