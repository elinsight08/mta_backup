
import frappe
from frappe.model.document import Document
import logging
from typing import Dict, Any, Optional, Tuple
from frappe import _

logger = logging.getLogger(__name__)
# Constants for better maintainability
REMIT_SERVICES = {"World Remit", "MamaMoney", "Ria", "Steward Remit"}
EWALLET_SERVICES = {"Ecocash", "InnBucks", "Omari", "Tx Money Transfer", "Access Forex", "Smile Cash Wallet"}
AIRTIME_SERVICES = {"Ecocash", "Omari"}

# Service to float field mapping - only for services that have float fields
FLOAT_FIELD_MAP = {
    "Ecocash": "ecocash_float",
    "InnBucks": "innbucks_float",
    "Omari": "omari_float",
    "Smile Cash Wallet": "smile_float",
}

COMMISSION_FLOAT_FIELD_MAP = {
    "InnBucks": "innbucks_float",
    "Smile Cash Wallet": "smile_float",
}

class MTATransactions(Document):
    """Enhanced MTA Transaction document with improved performance and security."""
    # Cache for service documents to avoid repeated database calls
    _service_cache: Dict[str, Any] = {}

    def get_service_doc(self) -> Optional[Any]:
        """Get service document with caching to improve performance."""
        if not self.service:
            return None

        if self.service not in self._service_cache:
            try:
                self._service_cache[self.service] = frappe.get_doc("MTA Service", self.service)
            except frappe.DoesNotExistError:
                frappe.throw(f"MTA Service '{self.service}' not found")

        return self._service_cache[self.service]

    def _evaluate_formula_safely(self, formula: str, formula_type: str) -> float:
        """
        Safely evaluate mathematical formulas with security restrictions.

        Args:
            formula: The formula string to evaluate
            formula_type: Type of formula for error reporting

        Returns:
            float: Result of formula evaluation
        """
        if not formula:
            return 0.0

        # Allowed names for formula evaluation (security measure)
        allowed_names = {
            "cashin_amount": 0,
            "cashout_amount": 0,
            "airtime_amount": 0,
            "int_cash_in_amnt": 0,
            "int_cash_out_amnt": 0,
            "amount": self.amount or 0,
            "__builtins__": {},
            # Math functions
            "abs": abs, "min": min, "max": max, "round": round,
            "pow": pow, "sum": sum
        }

        try:
            # Update allowed_names with current formula context
            result = eval(formula, {"__builtins__": {}}, allowed_names)
            return float(result) if result is not None else 0.0
        except (ValueError, TypeError, SyntaxError, NameError) as e:
            logger.error(f"Formula evaluation error in {formula_type}: {str(e)}")
            frappe.throw(f"Invalid {formula_type} formula in service: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in {formula_type} formula: {str(e)}")
            frappe.throw(f"Error evaluating {formula_type} formula")




    def validate_till_negative_balance(self):
        """Ensure till has sufficient balance for the transaction"""

        # Get till manager and selected till
        branch_manager = BranchManager()
        selected_branch = branch_manager.get_branch()

        if not selected_branch:
            frappe.throw(_("No till selected for the transaction."))

        # Get transaction amount
        amount = float(self.amount or 0)
        print("__________________________amount_1___________________",amount)

        # Get service float field mapping
        service_float_field = FLOAT_FIELD_MAP.get(self.service)
        print("__________________________service_float_field____________________",service_float_field)

        # Check if service has a float field
        if service_float_field:
            # Get service float balance
            service_float = branch_manager.get_float_balance(service_float_field)
            print("__________________________service_float____________________",service_float)

            # Validate for Cash-In or Airtime
            if self.transaction_type in ["Cash-In", "Airtime"]:
                print("__________________________amount____________________",amount)
                if service_float < amount:
                    frappe.throw(_(
                        f"Insufficient {self.service} float balance. "
                        f"Required: {amount}, Available: {service_float}"
                    ))

        # For Cash-Out or services not in FLOAT_FIELD_MAP, check current balance
        else:
            till_manager = TillManager()
            select_till = till_manager.get_till()
                        
            # Get current cash balance
            current_balance = till_manager.get_till_balance("current_balance")

            # Validate cash balance (for Cash-Out or any service not in FLOAT_FIELD_MAP)
            if current_balance < amount:
                frappe.throw(_(
                    f"Insufficient cash balance in till {select_till}. "
                    f"Required: {amount}, Available: {current_balance}"
                ))



    def before_save(self):
        till_manager = TillManager()
        self.till =  till_manager.get_till()

    def _get_transaction_amounts(self) -> Dict[str, float]:
        """
        Get transaction amounts based on region and transaction type.

        Returns:
            dict: Dictionary containing all amount variables for formula evaluation
        """
        amounts = {
            "cashin_amount": 0,
            "cashout_amount": 0,
            "airtime_amount": 0,
            "int_cash_in_amnt": 0,
            "int_cash_out_amnt": 0
        }

        transaction_amount = self.amount or 0

        if self.region == "International":
            if self.transaction_type == "Cash-In":
                amounts["int_cash_in_amnt"] = transaction_amount
                logger.debug("International Cash-In transaction processed")
            elif self.transaction_type == "Cash-Out":
                amounts["int_cash_out_amnt"] = transaction_amount
                logger.debug("International Cash-Out transaction processed")

        elif self.region == "Local":
            transaction_mapping = {
                "Cash-In": "cashin_amount",
                "Cash-Out": "cashout_amount",
                "Airtime": "airtime_amount"
            }

            if self.transaction_type in transaction_mapping:
                amounts[transaction_mapping[self.transaction_type]] = transaction_amount

        return amounts

    def _replace_formula_variables(self, formula: str, amounts: Dict[str, float]) -> str:
        """
        Replace variables in formula with actual values.

        Args:
            formula: Original formula string
            amounts: Dictionary of variable amounts

        Returns:
            str: Formula with replaced variables
        """
        result_formula = formula

        # Replace amount variables
        for var_name, var_value in amounts.items():
            result_formula = result_formula.replace(var_name, str(var_value))

        # Replace generic 'amount' if still present
        result_formula = result_formula.replace("amount", str(self.amount or 0))

        return result_formula

    def calculate_income(self) -> float:
        """Calculate income based on service formula and transaction details."""
        if not (self.service and self.amount):
            return 0.0

        service_doc = self.get_service_doc()
        if not service_doc or not service_doc.income_formula:
            return 0.0

        amounts = self._get_transaction_amounts()
        formula = self._replace_formula_variables(service_doc.income_formula, amounts)

        logger.debug(f"Income formula after replacement: {formula}")
        return self._evaluate_formula_safely(formula, "income")

    def calculate_commission_formula(self) -> float:
        """Calculate commission based on service formula."""
        if not (self.service and self.amount):
            return 0.0

        service_doc = self.get_service_doc()
        if not service_doc or not service_doc.commission_formula:
            return 0.0

        formula = service_doc.commission_formula.replace("amount", str(self.amount))
        return self._evaluate_formula_safely(formula, "commission")

    def calculate_admin_formula(self) -> float:
        """Calculate admin fee based on service formula."""
        if not (self.service and self.amount):
            return 0.0

        service_doc = self.get_service_doc()
        if not service_doc or not service_doc.admin_formula:
            return 0.0

        formula = service_doc.admin_formula.replace("amount", str(self.amount))
        return self._evaluate_formula_safely(formula, "admin")

    def calculate_cwl_formula(self) -> float:
        """Calculate CWL (Customer Wallet Limit) based on service formula."""
        if not (self.service and self.amount):
            return 0.0

        service_doc = self.get_service_doc()
        if not service_doc or not service_doc.cwl_formula:
            return 0.0

        formula = service_doc.cwl_formula.replace("amount", str(self.amount))
        return self._evaluate_formula_safely(formula, "cwl")

    def calculate_all_formulas(self) -> Dict[str, float]:
        """
        Calculate all formulas in one go for better performance.

        Returns:
            dict: Dictionary containing all calculated values
        """
        return {
            "income": self.calculate_income(),
            "commission": self.calculate_commission_formula(),
            "admin": self.calculate_admin_formula(),
            "cwl": self.calculate_cwl_formula()
        }

    def validate(self):
        if self.service == "Smile Cash Wallet" and self.transaction_type == "Airtime":
            frappe.throw("Smile Cash Wallet does not support Airtime transactions.")
        if self.service == "InnBucks" and self.transaction_type == "Airtime":
            frappe.throw("InnBucks does not support Airtime transactions.")
        
        if self.ignore_validate:
            return
        till_manager = TillManager()
        till_manager._cache_selected_till()
        self.validate_till_negative_balance()


        # Validate required fields
        if not self.service:
            frappe.throw("Service is required")

        if not self.amount or self.amount <= 0:
            frappe.throw("Amount must be greater than 0")

        if self.region not in ["Local", "International"]:
            frappe.throw("Region must be either 'Local' or 'International'")

        # Calculate all values efficiently
        try:
            calculated_values = self.calculate_all_formulas()
            self.income = calculated_values["income"]
            self.commission = calculated_values["commission"]
            self.admin = calculated_values["admin"]
            self.cwl = calculated_values["cwl"]

            logger.info(f"Calculated values for transaction {self.name}: {calculated_values}")

        except Exception as e:
            logger.error(f"Error calculating formulas for transaction {self.name}: {str(e)}")
            raise

    @classmethod
    def clear_service_cache(cls):
        """Clear the service document cache."""
        cls._service_cache.clear()
        logger.info("Service cache cleared")

    def on_update(self):
        """Hook called after document update."""
        # Clear cache for this specific service to ensure fresh data
        if self.service in self._service_cache:
            del self._service_cache[self.service]




def get_user_teller_info():
    """Get teller information for current user"""
    return frappe.db.get_value(
        "Teller",
        {"email": frappe.session.user},
        ["select_till", "branch"],
        as_dict=True
    ) or {}
    


@frappe.whitelist()
def create_mta_transaction(service, customer_name, amount, transaction_type, posting_date):
    """
    Create a new MTA Transaction via API
    """
    try:
        teller_info = get_user_teller_info()
        selected_till = teller_info.get("select_till")
        selected_branch = teller_info.get("branch")
        # Validate required fields
        if not all([service, customer_name, amount, transaction_type]):
            frappe.throw(_("All fields are required"))

        # Get selected till
        # selected_till = frappe.db.get_value("Teller",
        #                                    filters={"email": frappe.session.user},
        #                                    fieldname="select_till")

        if not selected_till:
            frappe.throw(_("You must have a till selected to perform this action."))

        # Convert amount to float for calculations
        transaction_amount = float(amount)

        # Check float sufficiency for Outgoing transactions
        if transaction_type == "Outgoing":
            branch_doc = frappe.get_doc("Branch", selected_branch)

            if service == "Ecocash":
                current_float = branch_doc.get("ecocash_float", 0)
                if current_float < transaction_amount:
                    frappe.throw(_(f"Insufficient Ecocash float. Available: {current_float}, Required: {transaction_amount}"))

            elif service == "InnBucks":
                current_float = branch_doc.get("innbucks_float", 0)
                if current_float < transaction_amount:
                    frappe.throw(_(f"Insufficient InnBucks float. Available: {current_float}, Required: {transaction_amount}"))

            elif service == "Omari":
                current_float = branch_doc.get("omari_float", 0)
                if current_float < transaction_amount:
                    frappe.throw(_(f"Insufficient Omari float. Available: {current_float}, Required: {transaction_amount}"))
            elif service == "Smile Cash Wallet":
                current_float = branch_doc.get("smile_float", 0)
                if current_float < transaction_amount:
                    frappe.throw(_(f"Insufficient Smile float. Available: {current_float}, Required: {transaction_amount}"))


        # Create new MTA Transaction document
        doc = frappe.new_doc('MTA Transactions')
        doc.service = service
        doc.customer_name = customer_name
        doc.amount = transaction_amount
        doc.effect = transaction_type
        doc.posting_date = posting_date
        doc.ignore_validate = 1
        doc.branch = frappe.db.get_value("User", frappe.session.user, "branch")
        doc.till = selected_till
        doc.docstatus = 1

        # Insert and save the document
        doc.insert(ignore_permissions=True)
        doc.submit()  # Optional: if you want to submit the document

        frappe.db.commit()

        return {
            "success": True,
            "message": "Transaction created successfully",
            "name": doc.name,
            "data": {
                "service": doc.service,
                "customer_name": doc.customer_name,
                "amount": doc.amount,
                "transaction_type": doc.transaction_type
            }
        }

    except Exception as e:
        frappe.log_error(f"Error creating MTA Transaction: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }





class BranchManager:
    """Helper class to manage till operations"""

    def __init__(self):
        self.branch = None
        self.select_till = None
        self._cache_selected_branch()

    def _cache_selected_branch(self):
        """Cache the selected till to avoid repeated DB queries"""
        fiel_type = frappe.db.get_value(
        "Teller",
        {"email": frappe.session.user},
        ["select_till", "branch"],
        as_dict=True
        )
        
        self.branch = fiel_type.get("branch")
        self.selected_till = fiel_type.get("select_till")
        
        
        if not self.branch:
            frappe.throw(_("You must have a till selected to perform this action."))
    def get_branch(self) :
        """Get the currently selected till"""
        return self.branch

    def get_float_balance(self, field_name: str = "current_balance") -> float:
        """Get current balance for a specific field"""
        return frappe.db.get_value("Branch", self.branch, field_name) or 0

    def update_float_balance(self, field_name: str, new_balance: float):
        """Update till balance for a specific field"""
        frappe.db.set_value("Branch", self.branch, field_name, new_balance)

    def adjust_balance(self, field_name: str, amount: float, operation: str):
        """Adjust balance by amount (add or subtract)"""
        current_balance = self.get_float_balance(field_name)

        if operation == "add":
            new_balance = current_balance + amount
        elif operation == "subtract":
            new_balance = current_balance - amount
            print("___________________________current_balance__________________",current_balance)
            if current_balance < amount:
                frappe.throw(_(f"There is insufficient {field_name.replace('_', ' ')} in the till {self.selected_till} for this transaction."))
        else:
            raise ValueError(f"Invalid operation: {operation}")

        self.update_float_balance(field_name, new_balance)

        # Log the balance change for audit trail
        frappe.logger().info(
            f"Till ==== {self.selected_till}: {field_name} {operation}ed {amount}. "
            f"Previous: {current_balance}, New: {new_balance}"
        )



class TillManager:
    """Helper class to manage till operations"""

    def __init__(self):
        self.selected_till = None
        self._cache_selected_till()

    def _cache_selected_till(self):
        """Cache the selected till to avoid repeated DB queries"""
        self.selected_till = frappe.db.get_value(
            "Teller",
            filters={"email": frappe.session.user},
            fieldname="select_till"
        )
        if not self.selected_till:
            frappe.throw(_("You must have a till selected to perform this action."))
    def get_till(self) :
        """Get the currently selected till"""
        return self.selected_till

    def get_till_balance(self, field_name: str = "current_balance") -> float:
        """Get current balance for a specific field"""
        return frappe.db.get_value("Till", self.selected_till, field_name) or 0

    def update_till_balance(self, field_name: str, new_balance: float):
        """Update till balance for a specific field"""
        frappe.db.set_value("Till", self.selected_till, field_name, new_balance)

    def adjust_balance(self, field_name: str, amount: float, operation: str):
        """Adjust balance by amount (add or subtract)"""
        current_balance = self.get_till_balance(field_name)

        if operation == "add":
            new_balance = current_balance + amount
        elif operation == "subtract":
            new_balance = current_balance - amount
            print("___________________________current_balance__________________",current_balance)
            if current_balance < amount:
                frappe.throw(_(f"There is insufficient {field_name.replace('_', ' ')} in the till {self.selected_till} for this transaction."))
        else:
            raise ValueError(f"Invalid operation: {operation}")

        self.update_till_balance(field_name, new_balance)

        # Log the balance change for audit trail
        frappe.logger().info(
            f"Till {self.selected_till}: {field_name} {operation}ed {amount}. "
            f"Previous: {current_balance}, New: {new_balance}"
        )

def update_ewallet_and_cash_balance(doc, method):
    """
    Update e-wallet and cash balance before submitting the transaction.
    Optimized version with better structure and error handling.
    """
    frappe.logger().info(
        f"Processing transaction - Effect: {doc.effect}, Amount: {doc.amount}, "
        f"Service: {doc.service}, Type: {doc.transaction_type}, Customer: {doc.customer_name}"
    )

    try:
        branch_manager =  BranchManager()
        till_manager = TillManager()

        # Handle transactions without effect (null/empty effect)
        if not doc.effect:
            _handle_no_effect_transactions(doc, till_manager)

        # Handle outgoing transactions
        elif doc.effect == "Outgoing":
            _handle_outgoing_transactions(doc, branch_manager)

        # Handle incoming transactions
        elif doc.effect == "Incoming":
            _handle_incoming_transactions(doc,branch_manager)
            # _handle_cash_incoming_transactions(doc, till_manager)
            # _handle_cash_airtime_transaction(doc, till_manager)

        # Commit all changes at once
        frappe.db.commit()
        frappe.logger().info(f"Successfully processed transaction {doc.name}")

    except Exception as e:
        frappe.db.rollback()  # Rollback on error
        error_msg = f"Error updating balances for MTA Transaction {doc.name}: {str(e)}"
        frappe.log_error(error_msg, "MTA Transaction Balance Update Error")
        frappe.throw(_("Error updating balances: {0}").format(str(e)))

def _handle_no_effect_transactions(doc, till_manager: TillManager):
    """Handle transactions with no effect specified"""

    # Handle remittance services (decrease current balance)
    if doc.service in REMIT_SERVICES:
        till_manager.adjust_balance("current_balance", doc.amount, "subtract")

    # Handle e-wallet services
    elif doc.service in EWALLET_SERVICES:
        branch_manager = BranchManager()
        _handle_ewallet_transaction(doc, branch_manager)

def _handle_ewallet_transaction(doc, branch_manager: BranchManager):
    """Handle e-wallet transactions based on transaction type"""
    till_manager = TillManager()
    if doc.transaction_type == "Cash-In":
        # Increase cash balance and decrease service float
        
        till_manager.adjust_balance("current_balance", doc.amount, "add")
        if doc.service in FLOAT_FIELD_MAP:
            float_field = FLOAT_FIELD_MAP[doc.service]
            branch_manager.adjust_balance(float_field, doc.amount, "subtract")
            print("__________________________________________tfa________________")
            if doc.service in COMMISSION_FLOAT_FIELD_MAP:
                commission = doc.commission
                if doc.service == "Smile Cash Wallet":
                    commission = doc.income
                branch_manager.adjust_balance(float_field, commission, "add")

    elif doc.transaction_type == "Cash-Out":
        # Decrease cash balance and increase service float
        till_manager.adjust_balance("current_balance", doc.amount, "subtract")
        if doc.service in FLOAT_FIELD_MAP:
            float_field = FLOAT_FIELD_MAP[doc.service]
            branch_manager.adjust_balance(float_field, doc.amount, "add")
            if doc.service in COMMISSION_FLOAT_FIELD_MAP:
                commission = doc.commission
                branch_manager.adjust_balance(float_field, commission, "add")


    elif doc.transaction_type == "Airtime" and doc.service in AIRTIME_SERVICES:
        _handle_airtime_transaction(doc, branch_manager)
        _handle_cash_airtime_transaction(doc, till_manager)




def _handle_cash_airtime_transaction(doc, till_manager: TillManager):
    """Handle airtime transactions"""
    if doc.service not in FLOAT_FIELD_MAP:
        return

    # Add to current balance and subtract from service float
    till_manager.adjust_balance("current_balance", doc.amount, "add")
    
    
def _handle_airtime_transaction(doc, branch_manager: BranchManager):
    """Handle airtime transactions"""
    if doc.service not in FLOAT_FIELD_MAP:
        return

     

    float_field = FLOAT_FIELD_MAP[doc.service]
    branch_manager.adjust_balance(float_field, doc.amount, "subtract")

def _handle_outgoing_transactions(doc, branch_manager: BranchManager):
    """Handle outgoing transactions - decrease service float"""
    if doc.service in FLOAT_FIELD_MAP:
        float_field = FLOAT_FIELD_MAP[doc.service]
        branch_manager.adjust_balance(float_field, doc.amount, "subtract")

def _handle_incoming_transactions(doc, branch_manager: BranchManager):
    """Handle incoming transactions - increase service float"""
    if doc.service in FLOAT_FIELD_MAP:
        float_field = FLOAT_FIELD_MAP[doc.service]
        branch_manager.adjust_balance(float_field, doc.amount, "add")
        
def _handle_cash_incoming_transactions(doc, till_manager: TillManager):
    """Handle cash incoming transactions - increase current balance"""
    till_manager.adjust_balance("current_balance", doc.amount, "add")

# Additional utility functions for better maintainability

def validate_transaction_data(doc):
    """Validate transaction data before processing"""
    required_fields = ['amount', 'service']

    for field in required_fields:
        if not getattr(doc, field, None):
            frappe.throw(_("Field {0} is required").format(field))

    if doc.amount <= 0:
        frappe.throw(_("Transaction amount must be greater than zero"))

def get_transaction_summary(doc) -> Dict[str, Any]:
    """Get a summary of the transaction for logging/audit purposes"""
    return {
        'transaction_id': doc.name,
        'service': doc.service,
        'transaction_type': getattr(doc, 'transaction_type', None),
        'effect': doc.effect,
        'amount': doc.amount,
        'customer': getattr(doc, 'customer_name', None),
        'user': frappe.session.user,
        'timestamp': frappe.utils.now()
    }

# Hook function that can be called before submit
def before_submit_handler(doc, method):
    """
    Main handler that can be used in hooks.py
    """
    validate_transaction_data(doc)
    update_ewallet_and_cash_balance(doc, method)
