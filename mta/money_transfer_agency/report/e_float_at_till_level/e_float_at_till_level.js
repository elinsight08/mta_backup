// Copyright (c) 2025, Tafadzwa Barwa and contributors
// For license information, please see license.txt

frappe.query_reports["E Float At Till Level"] = {
	 "filters": [
        {
            "fieldname": "branch",
            "label": __("Branch"),
            "fieldtype": "Link",
            "options": "Branch",
            "width": "80"
        },
		{
            "fieldname": "till",
            "label": __("Till"),
            "fieldtype": "Link",
            "options": "Till",
            "width": "80"
        }
    ]
};
