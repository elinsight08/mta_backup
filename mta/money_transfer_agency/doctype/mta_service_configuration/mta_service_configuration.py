# Copyright (c) 2025, Tafadzwa Barwa and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, nowdate, add_days

class MTAServiceConfiguration(Document):
    def before_insert(self):
        self.set_next_trigger_date()

    def validate(self):
        self.validate_trigger_date()

    def validate_trigger_date(self):
        """Validate that trigger_date is current or future date"""
        if self.trigger_date:
            trigger_date = getdate(self.trigger_date)
            today = getdate(nowdate())

            if trigger_date < today:
                frappe.throw(_("Trigger Date cannot be in the past. Please select current or future date."))

    def set_next_trigger_date(self):
        """Set next_trigger_date same as trigger_date if not set"""
        if self.trigger_date and not self.next_trigger_date:
            self.next_trigger_date = self.trigger_date

# Add a field in MTA Service Configuration doctype: frequency (Select: Daily, Weekly, Monthly)

# def process_service_configurations():
#     """
#     Process all MTA Service Configurations where next_trigger_date matches current date
#     and update corresponding MTA Transactions
#     """
#     from frappe.utils import add_days, add_months

#     today = getdate(nowdate())

#     configs = frappe.get_all(
#         "MTA Service Configuration",
#         filters={
#             "next_trigger_date": today,
#             "docstatus": ["!=", 2]
#         },
#         fields=["name", "service", "next_trigger_date", "frequency"]
#     )

#     if not configs:
#         return

#     for config in configs:
#         try:
#             # Update transactions
#             update_transactions_for_service(config.service, today)

#             # Calculate next trigger date based on frequency
#             doc = frappe.get_doc("MTA Service Configuration", config.name)

#             if config.frequency == "Daily":
#                 doc.next_trigger_date = add_days(today, 1)
#             elif config.frequency == "Weekly":
#                 doc.next_trigger_date = add_days(today, 7)
#             elif config.frequency == "Monthly":
#                 doc.next_trigger_date = add_months(today, 1)
#             else:
#                 # Default to next day
#                 doc.next_trigger_date = add_days(today, 1)

#             doc.save(ignore_permissions=True)

#         except Exception as e:
#             frappe.log_error(
#                 title=f"Error processing MTA Service Configuration: {config.name}",
#                 message=frappe.get_traceback()
#             )

#     frappe.db.commit()

@frappe.whitelist()
def process_service_configurations():
    """
    Process all MTA Service Configurations where next_trigger_date matches current date
    and update corresponding MTA Transactions
    """
    today = getdate(nowdate())

    # Get all configurations where next_trigger_date is today
    configs = frappe.get_all(
        "MTA Service Configuration",
        filters={
            "next_trigger_date": today
            # "docstatus": ["!=", 2]  # Exclude cancelled documents
        },
        fields=["name", "service", "next_trigger_date"]
    )

    if not configs:
        frappe.logger().info("No MTA Service Configurations to process today")
        return

    processed_count = 0
    error_count = 0

    for config in configs:
        try:
            # Update transactions for this service
            update_transactions_for_service(config.service, today)

            # Update the configuration's next_trigger_date
            # You can implement your logic here for the next trigger date
            # For example, add 1 day, 1 month, etc.
            doc = frappe.get_doc("MTA Service Configuration", config.name)
            doc.next_trigger_date = add_days(today, 1)  # Example: next day
            doc.save(ignore_permissions=True)

            processed_count += 1
            frappe.logger().info(f"Processed configuration: {config.name}")

        except Exception as e:
            error_count += 1
            frappe.log_error(
                title=f"Error processing MTA Service Configuration: {config.name}",
                message=frappe.get_traceback()
            )

    frappe.db.commit()

    # Log summary
    frappe.logger().info(
        f"MTA Service Configuration Processing Complete - "
        f"Processed: {processed_count}, Errors: {error_count}"
    )

    return {
        "processed": processed_count,
        "errors": error_count
    }


def update_transactions_for_service(service, new_trigger_date):
    """
    Update trigger_date for all MTA Transactions with the given service
    """
    # Get all transactions for this service
    transactions = frappe.get_all(
        "MTA Transactions",
        filters={
            "service": service,
            "docstatus": ["=", 1]  # Exclude cancelled documents
        },
        fields=["name"]
    )

    if not transactions:
        frappe.logger().info(f"No transactions found for service: {service}")
        return

    # Update trigger_date for all transactions
    for transaction in transactions:
        try:
            doc = frappe.get_doc("MTA Transactions", transaction.name)
            doc.trigger_date = new_trigger_date
            doc.save(ignore_permissions=True)

        except Exception as e:
            frappe.log_error(
                title=f"Error updating MTA Transaction: {transaction.name}",
                message=frappe.get_traceback()
            )

    frappe.logger().info(
        f"Updated {len(transactions)} transactions for service: {service}"
    )
