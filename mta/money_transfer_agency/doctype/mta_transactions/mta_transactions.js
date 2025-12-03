frappe.ui.form.on("MTA Transactions", {
    refresh(frm) {


        handle_field_visibility(frm);


         if (frm.is_new() && !frm.doc.posting_date) {
            frm.set_value('posting_date', frappe.datetime.get_today());
        }



        
    },
    
    service(frm) {
        handle_field_visibility(frm);
    },

   
});

function handle_field_visibility(frm) {
    const hideFieldsForServices = ['World Remit', 'Ria', 'MamaMoney', 'DSTV'];
    const ecocashServices = ['Ecocash', 'ZESA', 'InnBucks', 'Omari', 'CBZ Bank', 'Steward Remit', 'Smile Cash Wallet'];
    
    if (hideFieldsForServices.includes(frm.doc.service)) {
        // Hide both fields for these services
        frm.toggle_display('transaction_type', false);
        frm.toggle_display('region', false);
        frm.toggle_display('phone_number', false);
        
    } else if (ecocashServices.includes(frm.doc.service)) {
        // Show transaction_type, hide region for these services
        frm.toggle_display('transaction_type', true);
        frm.toggle_display('region', false);
        frm.toggle_reqd('transaction_type', true);
        
        // Show phone_number only for Ecocash
        if (frm.doc.service === 'Ecocash') {
            frm.toggle_display('phone_number', true);
            frm.toggle_reqd('phone_number', true);
        } else {
            frm.toggle_display('phone_number', false);
            frm.toggle_reqd('phone_number', false);
        }
        
    } else {
        // Show both fields for all other services, hide phone_number
        frm.toggle_display('transaction_type', true);
        // frm.toggle_reqd('transaction_type', true);
        frm.toggle_display('region', true);
        frm.toggle_display('phone_number', false);
    }
}


