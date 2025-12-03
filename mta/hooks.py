app_name = "mta"
app_title = "MTA Service"
app_publisher = "Tafadzwa Barwa"
app_description = "Money Transfer Agency service"
app_email = "t.barwa95@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "mta",
# 		"logo": "/assets/mta/logo.png",
# 		"title": "Money Transfer Agency",
# 		"route": "/mta",
# 		"has_permission": "mta.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/mta/css/mta.css"
# app_include_js = "/assets/mta/js/mta.js"

# include js, css files in header of web template
# web_include_css = "/assets/mta/css/mta.css"
# web_include_js = "/assets/mta/js/mta.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "mta/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "mta/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "mta.utils.jinja_methods",
# 	"filters": "mta.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "mta.install.before_install"
# after_install = "mta.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "mta.uninstall.before_uninstall"
# after_uninstall = "mta.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "mta.utils.before_app_install"
# after_app_install = "mta.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "mta.utils.before_app_uninstall"
# after_app_uninstall = "mta.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "mta.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"mta.tasks.all"
# 	],
# 	"daily": [
# 		"mta.tasks.daily"
# 	],
# 	"hourly": [
# 		"mta.tasks.hourly"
# 	],
# 	"weekly": [
# 		"mta.tasks.weekly"
# 	],
# 	"monthly": [
# 		"mta.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "mta.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "mta.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "mta.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["mta.utils.before_request"]
# after_request = ["mta.utils.after_request"]

# Job Events
# ----------
# before_job = ["mta.utils.before_job"]
# after_job = ["mta.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"mta.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

fixtures = ["MTA Service"]

doc_events = {
    "MTA Transactions": {
		"on_submit": "mta.money_transfer_agency.doctype.mta_transactions.mta_transactions.update_ewallet_and_cash_balance",
		# "on_cancel": "mta.money_transfer_agency.doctype.mta_transactions.mta_transactions.cancel_mta_transaction",
	},
}


# Add this to your existing hooks.py file
scheduler_events = {
    "daily": [
        "mta.money_transfer_agency.doctype.mta_service_configuration.mta_service_configuration.process_service_configurations"
    ]
}

# Or if you want it to run multiple times per day:
# scheduler_events = {
#     "hourly": [
#         "your_app_name.your_module.doctype.mta_service_configuration.mta_service_configuration.process_service_configurations"
#     ]
# }

# Or run at specific time (e.g., 8 AM daily):
# scheduler_events = {
#     "cron": {
#         "0 8 * * *": [
#             "your_app_name.your_module.doctype.mta_service_configuration.mta_service_configuration.process_service_configurations"
#         ]
#     }
# }
