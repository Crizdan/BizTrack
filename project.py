import json
import uuid
from dataclasses import dataclass
from datetime import date
from decimal import Decimal,InvalidOperation
from pathlib import Path

@dataclass
class Transaction:
    id: str
    transaction_type: str
    amount: Decimal
    category: str
    description: str
    transaction_date: date

@dataclass
class Budget:
    id: str
    category: str
    monthly_limit: Decimal
    month: str

INCOME_CATEGORIES = {"sales","services","other"}

EXPENSE_CATEGORIES ={
    "transport",
    "electricity",
    "rent",
    "inventory",
    "marketing",
    "salaries",
    "maintenance",
    "other",
}

#Application data paths 
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

TRANSACTIONS_FILE = DATA_DIR / "transactions.json"
BUDGETS_FILE = DATA_DIR / "budgets.json"

def create_transaction(
    transaction_type: str,
    amount: Decimal | str,
    category: str,
    description: str,
    transaction_date: date | str,
) -> Transaction:
    """Validate transaction details and create a Transaction object."""

    # Normalise text inputs
    transaction_type = transaction_type.strip().lower()
    category = category.strip().lower()
    description = description.strip()

    # Validate transaction type
    if transaction_type not in {"income", "expense"}:
        raise ValueError("Transaction type must be income or expense.")

    # Validate category
    allowed_categories = (
        INCOME_CATEGORIES
        if transaction_type == "income"
        else EXPENSE_CATEGORIES
    )

    if category not in allowed_categories:
        raise ValueError(
            f"Invalid category '{category}' for {transaction_type}."
        )

    # Validate description
    if not description:
        raise ValueError("Description cannot be empty.")

    # Convert amount to Decimal and validate it
    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Amount must be a valid number.") from None

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Amount cannot have more than two decimal places.")

    # Convert date strings into date objects
    if isinstance(transaction_date, str):
        try:
            transaction_date = date.fromisoformat(transaction_date)
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format.") from None

    if not isinstance(transaction_date, date):
        raise ValueError("Transaction date must be a valid date.")

    # Create and return the transaction
    return Transaction(
        id=str(uuid.uuid4()),
        transaction_type=transaction_type,
        amount=amount,
        category=category,
        description=description,
        transaction_date=transaction_date,
    )

def calculate_financial_summary(
    transactions: list[Transaction],
) -> dict[str, Decimal]:
    """Calculate total income, expenses, and net cash position."""

    total_income = Decimal("0.00")
    total_expenses = Decimal("0.00")

    for transaction in transactions:
        if transaction.transaction_type == "income":
            total_income += transaction.amount

        elif transaction.transaction_type == "expense":
            total_expenses += transaction.amount

    net_cash_position = total_income - total_expenses

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_cash_position": net_cash_position,
    }

def calculate_budget_status(
    budget: Budget,
    transactions: list[Transaction],
) -> dict[str, Decimal | bool]:
    """Calculate spending and remaining amount for a monthly budget."""

    total_spent = Decimal("0.00")

    for transaction in transactions:
        if (
            transaction.transaction_type == "expense"
            and transaction.category == budget.category
            and transaction.transaction_date.strftime("%Y-%m") == budget.month
        ):
            total_spent += transaction.amount

    remaining = budget.monthly_limit - total_spent

    return {
        "monthly_limit": budget.monthly_limit,
        "total_spent": total_spent,
        "remaining": remaining,
        "exceeded": total_spent > budget.monthly_limit,
    }

def save_transactions(
    transactions: list[Transaction],
    file_path: Path,
) -> None:
    """Save transactions to a JSON file."""

    records = []

    for transaction in transactions:
        records.append({
            "id": transaction.id,
            "transaction_type": transaction.transaction_type,
            "amount": str(transaction.amount),
            "category": transaction.category,
            "description": transaction.description,
            "transaction_date": transaction.transaction_date.isoformat(),
        })

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def load_transactions(file_path: Path) -> list[Transaction]:
    """Load transactions from a JSON file."""

    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    transactions = []

    for record in records:
        transactions.append(
            Transaction(
                id=record["id"],
                transaction_type=record["transaction_type"],
                amount=Decimal(record["amount"]),
                category=record["category"],
                description=record["description"],
                transaction_date=date.fromisoformat(
                    record["transaction_date"]
                ),
            )
        )

    return transactions

def save_budgets(
    budgets: list[Budget],
    file_path: Path,
) -> None:
    """Save budgets to a JSON file."""

    records = []

    for budget in budgets:
        records.append({
            "id": budget.id,
            "category": budget.category,
            "monthly_limit": str(budget.monthly_limit),
            "month": budget.month,
        })

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def load_budgets(file_path: Path) -> list[Budget]:
    """Load budgets from a JSON file."""

    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    budgets = []

    for record in records:
        budgets.append(
            Budget(
                id=record["id"],
                category=record["category"],
                monthly_limit=Decimal(record["monthly_limit"]),
                month=record["month"],
            )
        )

    return budgets


def search_transactions(
    transactions: list[Transaction],
    keyword: str | None = None,
    transaction_type: str | None = None,
    category: str | None = None,
    month: str | None = None,
) -> list[Transaction]:
    """Search transactions using optional filters."""

    results = transactions

    if keyword:
        keyword = keyword.strip().lower()

        results = [
            transaction for transaction in results
            if keyword in transaction.description.lower()
            or keyword in transaction.category.lower()
        ]

    if transaction_type:
        transaction_type = transaction_type.strip().lower()

        results = [
            transaction for transaction in results
            if transaction.transaction_type == transaction_type
        ]

    if category:
        category = category.strip().lower()

        results = [
            transaction for transaction in results
            if transaction.category == category
        ]

    if month:
        results = [
            transaction for transaction in results
            if transaction.transaction_date.strftime("%Y-%m") == month
        ]

    return results

def edit_transaction(
    transactions: list[Transaction],
    transaction_id: str,
    transaction_type: str | None = None,
    amount: Decimal | str | None = None,
    category: str | None = None,
    description: str | None = None,
    transaction_date: date | str | None = None,
) -> Transaction:
    """Edit an existing transaction while preserving its ID."""

    for index, transaction in enumerate(transactions):
        if transaction.id == transaction_id:

            updated_transaction = create_transaction(
                transaction_type if transaction_type is not None else transaction.transaction_type,
                amount if amount is not None else transaction.amount,
                category if category is not None else transaction.category,
                description if description is not None else transaction.description,
                transaction_date if transaction_date is not None else transaction.transaction_date,
            )

            # Preserve the original transaction ID
            updated_transaction.id = transaction.id

            # Replace the original only after successful validation
            transactions[index] = updated_transaction

            return updated_transaction

    raise ValueError("Transaction not found.")

def delete_transaction(
    transactions: list[Transaction],
    transaction_id: str,
) -> Transaction:
    """Delete a transaction using its unique ID."""

    for index, transaction in enumerate(transactions):
        if transaction.id == transaction_id:
            deleted_transaction = transactions.pop(index)
            return deleted_transaction

    raise ValueError("Transaction not found.")

def create_budget(
    budgets: list[Budget],
    category: str,
    monthly_limit: Decimal | str,
    month: str,
) -> Budget:
    """Validate and create a monthly expense budget."""

    category = category.strip().lower()
    month = month.strip()

    # Validate expense category
    if category not in EXPENSE_CATEGORIES:
        raise ValueError("Invalid expense category.")

    # Validate monthly limit
    try:
        monthly_limit = Decimal(str(monthly_limit))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Budget limit must be a valid number.") from None

    if not monthly_limit.is_finite() or monthly_limit <= 0:
        raise ValueError("Budget limit must be greater than zero.")

    if monthly_limit != monthly_limit.quantize(Decimal("0.01")):
        raise ValueError("Budget limit cannot have more than two decimal places.")

    # Validate month format
    try:
        date.fromisoformat(f"{month}-01")
    except ValueError:
        raise ValueError("Month must be in YYYY-MM format.") from None

    # Prevent duplicate budgets for the same category and month
    for budget in budgets:
        if budget.category == category and budget.month == month:
            raise ValueError(
                f"A budget already exists for {category} in {month}."
            )

    return Budget(
        id=str(uuid.uuid4()),
        category=category,
        monthly_limit=monthly_limit,
        month=month,
    )

def edit_budget(
    budgets: list[Budget],
    budget_id: str,
    category: str | None = None,
    monthly_limit: Decimal | str | None = None,
    month: str | None = None,
) -> Budget:
    """Edit an existing budget while preserving its ID."""

    for index, budget in enumerate(budgets):
        if budget.id == budget_id:

            # Exclude the current budget when checking for duplicates
            other_budgets = [
                item for item in budgets if item.id != budget_id
            ]

            updated_budget = create_budget(
                other_budgets,
                category if category is not None else budget.category,
                monthly_limit if monthly_limit is not None else budget.monthly_limit,
                month if month is not None else budget.month,
            )

            # Preserve the original ID
            updated_budget.id = budget.id

            budgets[index] = updated_budget

            return updated_budget

    raise ValueError("Budget not found.")
def edit_budget(
    budgets: list[Budget],
    budget_id: str,
    category: str | None = None,
    monthly_limit: Decimal | str | None = None,
    month: str | None = None,
) -> Budget:
    """Edit an existing budget while preserving its ID."""

    for index, budget in enumerate(budgets):
        if budget.id == budget_id:

            # Exclude the current budget when checking for duplicates
            other_budgets = [
                item for item in budgets if item.id != budget_id
            ]

            updated_budget = create_budget(
                other_budgets,
                category if category is not None else budget.category,
                monthly_limit if monthly_limit is not None else budget.monthly_limit,
                month if month is not None else budget.month,
            )

            # Preserve the original ID
            updated_budget.id = budget.id

            budgets[index] = updated_budget

            return updated_budget

    raise ValueError("Budget not found.")

def delete_budget(
    budgets: list[Budget],
    budget_id: str,
) -> Budget:
    """Delete a budget using its unique ID."""

    for index, budget in enumerate(budgets):
        if budget.id == budget_id:
            return budgets.pop(index)

    raise ValueError("Budget not found.")

def generate_monthly_report(
    transactions: list[Transaction],
    month: str,
) -> dict:
    """Generate a financial report for a selected month."""

    # Validate month
    try:
        date.fromisoformat(f"{month}-01")
    except ValueError:
        raise ValueError("Month must be in YYYY-MM format.") from None

    # Select transactions belonging to the requested month
    monthly_transactions = [
        transaction for transaction in transactions
        if transaction.transaction_date.strftime("%Y-%m") == month
    ]

    # Calculate monthly financial summary
    summary = calculate_financial_summary(monthly_transactions)

    # Calculate expenses grouped by category
    category_spending = {}

    for transaction in monthly_transactions:
        if transaction.transaction_type == "expense":
            category = transaction.category

            category_spending[category] = (
                category_spending.get(category, Decimal("0.00"))
                + transaction.amount
            )

    return {
        "month": month,
        "total_income": summary["total_income"],
        "total_expenses": summary["total_expenses"],
        "net_cash_position": summary["net_cash_position"],
        "category_spending": category_spending,
        "transaction_count": len(monthly_transactions),
    }
def generate_budget_report(
    budgets: list[Budget],
    transactions: list[Transaction],
    month: str
) -> list[dict]:
    """Generate a report comparing monthly budgets with actual spending."""

    try:
        date.fromisoformat(f"{month}-01")
    except ValueError:
        raise ValueError("Month must be in YYYY-MM format.") from None

    monthly_budgets = [
        budget for budget in budgets
        if budget.month == month
    ]

    report = []

    for budget in monthly_budgets:
        status = calculate_budget_status(budget, transactions)

        report.append({
            "category": budget.category,
            "monthly_limit": status["monthly_limit"],
            "total_spent": status["total_spent"],
            "remaining": status["remaining"],
            "exceeded": status["exceeded"],
        })

    return report

#Adding a currency formatter
def format_currency(amount: Decimal) -> str:
    """Format an amount as Nigerian naira."""
    return f"₦{amount:,.2f}"

def record_transaction_cli(transactions: list[Transaction]) -> bool:
    """Collect transaction details and add a validated transaction."""

    print("\n--- RECORD TRANSACTION ---")

    transaction_type = input("Transaction type (income/expense): ").strip().lower()

    if transaction_type == "income":
        categories = INCOME_CATEGORIES
    elif transaction_type == "expense":
        categories = EXPENSE_CATEGORIES
    else:
        print("Invalid transaction type.")
        return False

    print(f"Available categories: {', '.join(sorted(categories))}")

    category = input("Category: ").strip().lower()
    description = input("Description: ").strip()

    try:
        try:
            amount = Decimal(input("Amount (₦): ").strip())
        except InvalidOperation:
            print("\nUnable to record transaction: Amount must be valid, e.g. 25000 or 25000.50")
            pause()
            return False
        transaction_date = input(
            "Date (YYYY-MM-DD): "
        ).strip()

        transaction = create_transaction(
            transaction_type,
            amount,
            category,
            description,
            transaction_date,
        )

        transactions.append(transaction)

        print("\nTransaction recorded successfully!")
        print(f"Amount: {format_currency(transaction.amount)}")
        print(f"ID: {transaction.id}")

        return True

    except (ValueError, InvalidOperation) as error:
        print(f"\nUnable to record transaction: {error}")
        pause()
        return False

def display_transactions(transactions: list[Transaction],pause_message: str = "Press Enter to return to the main menu...") -> None:
    """Display all recorded transactions."""

    print("\n--- ALL TRANSACTIONS ---")

    if not transactions:
        print("No transactions recorded yet.")
        pause(pause_message)
        return

    for transaction in sorted(
        transactions,
        key=lambda item: item.transaction_date,
        reverse=True,
    ):
        print("-" * 40)
        print(f"ID:          {transaction.id}")
        print(f"Type:        {transaction.transaction_type.title()}")
        print(f"Amount:      {format_currency(transaction.amount)}")
        print(f"Category:    {transaction.category.title()}")
        print(f"Description: {transaction.description}")
        print(f"Date:        {transaction.transaction_date}")

    print("-" * 40)
    print(f"Total records: {len(transactions)}")

    pause(pause_message)

def search_transactions_cli(
    transactions: list[Transaction],
) -> None:
    """Collect search filters and display matching transactions."""

    print("\n--- SEARCH TRANSACTIONS ---")
    print("Leave any field empty to skip that filter.\n")

    keyword = input("Keyword (description/category): ").strip() or None

    transaction_type = input(
        "Transaction type (income/expense): "
    ).strip().lower() or None

    category = input("Category: ").strip().lower() or None

    month = input("Month (YYYY-MM): ").strip() or None

    try:
        results = search_transactions(
            transactions,
            keyword=keyword,
            transaction_type=transaction_type,
            category=category,
            month=month,
        )

        print(f"\nFound {len(results)} matching transaction(s).")

        display_transactions(results)

    except ValueError as error:
        print(f"\nSearch failed: {error}")
        pause()

def edit_transaction_cli(
    transactions: list[Transaction],
) -> bool:
    """Collect updated transaction details from the user."""

    print("\n--- EDIT TRANSACTION ---")

    if not transactions:
        print("No transactions available to edit.")
        pause()
        return False

    display_transactions(transactions,pause_message="Press Enter to continue editing...")

    transaction_id = input(
        "\nEnter the transaction ID to edit: "
    ).strip()

    existing = next(
        (item for item in transactions if item.id == transaction_id),
        None,
    )

    if existing is None:
        print("Transaction not found.")
        pause()
        return False

    print("\nLeave a field empty to keep its current value.")

    print(f"\nCurrent type: {existing.transaction_type}")
    transaction_type = input("New type: ").strip().lower() or None

    print(f"\nCurrent amount: {format_currency(existing.amount)}")
    amount_input = input("New amount: ").strip()

    print(f"\nCurrent category: {existing.category}")
    category = input("New category: ").strip().lower() or None

    print(f"\nCurrent description: {existing.description}")
    description = input("New description: ").strip() or None

    print(f"\nCurrent date: {existing.transaction_date}")
    date_input = input("New date (YYYY-MM-DD): ").strip()

    try:
        try:
            amount = Decimal(amount_input) if amount_input else None
        except InvalidOperation:
            raise ValueError("Amount must be a valid number,e.g. 25000 or 25000.50 .") from None

        edit_transaction(
            transactions,
            transaction_id,
            transaction_type=transaction_type,
            amount=amount,
            category=category,
            description=description,
            transaction_date=date_input or None,
        )

        print("\nTransaction updated successfully!")
        return True

    except (ValueError, InvalidOperation) as error:
        print(f"\nUnable to update transaction: {error}")
        pause("Press Enter to return to the main menu...")
        return False

def delete_transaction_cli(
    transactions: list[Transaction],
) -> bool:
    """Delete a transaction after user confirmation."""

    print("\n--- DELETE TRANSACTION ---")

    if not transactions:
        print("No transactions available to delete.")
        pause()
        return False

    display_transactions(
        transactions,
        pause_message="Press Enter to continue with deletion..."
    )

    transaction_id = input(
        "\nEnter the transaction ID to delete: "
    ).strip()

    existing = next(
        (item for item in transactions if item.id == transaction_id),
        None,
    )

    if existing is None:
        print("Transaction not found.")
        pause()
        return False

    print("\nTransaction selected:")
    print(f"Type: {existing.transaction_type.title()}")
    print(f"Amount: {format_currency(existing.amount)}")
    print(f"Category: {existing.category.title()}")
    print(f"Description: {existing.description}")
    print(f"Date: {existing.transaction_date}")

    confirmation = input(
        "\nAre you sure you want to permanently delete this transaction? (y/n): "
    ).strip().lower()

    if confirmation != "y":
        print("\nDeletion cancelled.")
        pause()
        return False

    try:
        deleted = delete_transaction(transactions, transaction_id)

        print(
            f"\nTransaction '{deleted.description}' "
            "deleted successfully!"
        )
        return True

    except ValueError as error:
        print(f"\nUnable to delete transaction: {error}")
        pause()
        return False

def display_financial_summary(
    transactions: list[Transaction],
) -> None:
    """Display the overall financial summary."""

    print("\n--- FINANCIAL SUMMARY ---")

    if not transactions:
        print("No financial records available yet.")
        pause()
        return

    summary = calculate_financial_summary(transactions)

    print("-" * 40)
    print(f"Total Income:       {format_currency(summary['total_income'])}")
    print(f"Total Expenses:     {format_currency(summary['total_expenses'])}")
    print("-" * 40)
    print(f"Net Cash Position:  {format_currency(summary['net_cash_position'])}")
    print("-" * 40)

    if summary["net_cash_position"] > Decimal("0"):
        print("Financial position: Positive")
    elif summary["net_cash_position"] < Decimal("0"):
        print("Financial position: Negative")
    else:
        print("Financial position: Balanced")

    pause()

def display_monthly_report(
    transactions: list[Transaction],
) -> None:
    """Display a financial report for a selected month."""

    print("\n--- MONTHLY FINANCIAL REPORT ---")

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        report = generate_monthly_report(transactions, month)

        print(f"\nFINANCIAL REPORT: {report['month']}")
        print("-" * 45)

        print(f"Total Income:       {format_currency(report['total_income'])}")
        print(f"Total Expenses:     {format_currency(report['total_expenses'])}")
        print(f"Net Cash Position:  {format_currency(report['net_cash_position'])}")

        print("-" * 45)
        print("EXPENSES BY CATEGORY")

        if report["category_spending"]:
            for category, amount in sorted(
                report["category_spending"].items()
            ):
                print(f"{category.title():<20} {format_currency(amount)}")
        else:
            print("No expenses recorded for this month.")

        print("-" * 45)
        print(f"Total Transactions: {report['transaction_count']}")

        pause()

    except ValueError as error:
        print(f"\nUnable to generate report: {error}")
        pause()

def create_budget_cli(budgets: list[Budget]) -> bool:
    """Collect details and create a monthly budget."""

    print("\n--- CREATE MONTHLY BUDGET ---")

    print(f"Available expense categories: {', '.join(sorted(EXPENSE_CATEGORIES))}")

    category = input("\nExpense category: ").strip().lower()
    amount_input = input("Monthly budget limit (₦): ").strip()
    month = input("Month (YYYY-MM): ").strip()

    try:
        amount = Decimal(amount_input)

        budget = create_budget(
            budgets,
            category,
            amount,
            month,
        )

        budgets.append(budget)

        print("\nMonthly budget created successfully!")
        print(f"Category: {budget.category.title()}")
        print(f"Monthly limit: {format_currency(budget.monthly_limit)}")
        print(f"Month: {budget.month}")

        return True

    except InvalidOperation:
        print("\nUnable to create budget: Enter a valid numeric amount.")
        pause()
        return False

    except ValueError as error:
        print(f"\nUnable to create budget: {error}")
        pause()
        return False

def display_budget_report(
    budgets: list[Budget],
    transactions: list[Transaction],
) -> None:
    """Display budget performance for a selected month."""

    print("\n--- MONTHLY BUDGET REPORT ---")

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        report = generate_budget_report(
            budgets,
            transactions,
            month,
        )

        if not report:
            print(f"\nNo budgets found for {month}.")
            pause()
            return

        print(f"\nBUDGET REPORT: {month}")
        print("=" * 45)

        for item in report:
            print(f"\nCategory: {item['category'].title()}")
            print(f"Budget limit: {format_currency(item['monthly_limit'])}")
            print(f"Amount spent: {format_currency(item['total_spent'])}")
            print(f"Remaining: {format_currency(item['remaining'])}")

            if item["exceeded"]:
                print("Status: BUDGET EXCEEDED!")
            else:
                print("Status: Within budget")

            print("-" * 45)

        pause()

    except ValueError as error:
        print(f"\nUnable to generate budget report: {error}")
        pause()

def display_budgets(
    budgets: list[Budget],
    pause_message: str = "Press Enter to return to the main menu..."
) -> None:
    """Display all recorded budgets."""

    print("\n--- ALL BUDGETS ---")

    if not budgets:
        print("No budgets created yet.")
        pause(pause_message)
        return

    for budget in budgets:
        print("-" * 40)
        print(f"ID:            {budget.id}")
        print(f"Category:      {budget.category.title()}")
        print(f"Monthly limit: {format_currency(budget.monthly_limit)}")
        print(f"Month:         {budget.month}")

    print("-" * 40)
    print(f"Total budgets: {len(budgets)}")

    pause(pause_message)

def edit_budget_cli(budgets: list[Budget]) -> bool:
    """Collect updated budget details from the user."""

    print("\n--- EDIT BUDGET ---")

    if not budgets:
        print("No budgets available to edit.")
        pause()
        return False

    display_budgets(
        budgets,
        pause_message="Press Enter to continue editing..."
    )

    budget_id = input("\nEnter the budget ID to edit: ").strip()

    existing = next(
        (item for item in budgets if item.id == budget_id),
        None,
    )

    if existing is None:
        print("Budget not found.")
        pause()
        return False

    print("\nLeave a field empty to keep its current value.")

    print(f"\nCurrent category: {existing.category}")
    category = input("New category: ").strip().lower() or None

    print(f"\nCurrent monthly limit: {format_currency(existing.monthly_limit)}")
    amount_input = input("New monthly limit: ").strip()

    print(f"\nCurrent month: {existing.month}")
    month = input("New month (YYYY-MM): ").strip() or None

    try:
        amount = Decimal(amount_input) if amount_input else None

        if not category and amount is None and not month:
            print("\nNo changes were made to the budget.")
            pause()
            return False
        
        edit_budget(
            budgets,
            budget_id,
            category=category,
            monthly_limit=amount,
            month=month,
        )

        print("\nBudget updated successfully!")
        return True

    except InvalidOperation:
        print("\nUnable to update budget: Enter a valid numeric amount.")
        pause()
        return False

    except ValueError as error:
        print(f"\nUnable to update budget: {error}")
        pause()
        return False

def delete_budget_cli(budgets: list[Budget]) -> bool:
    """Delete a budget after user confirmation."""

    print("\n--- DELETE BUDGET ---")

    if not budgets:
        print("No budgets available to delete.")
        pause()
        return False

    display_budgets(
        budgets,
        pause_message="Press Enter to continue with deletion..."
    )

    budget_id = input("\nEnter the budget ID to delete: ").strip()

    existing = next(
        (item for item in budgets if item.id == budget_id),
        None,
    )

    if existing is None:
        print("Budget not found.")
        pause()
        return False

    print("\nSelected budget:")
    print(f"Category: {existing.category.title()}")
    print(f"Monthly limit: {format_currency(existing.monthly_limit)}")
    print(f"Month: {existing.month}")

    confirmation = input(
        "\nAre you sure you want to permanently delete this budget? (y/n): "
    ).strip().lower()

    if confirmation != "y":
        print("\nDeletion cancelled.")
        pause()
        return False

    try:
        deleted = delete_budget(budgets, budget_id)

        print(f"\nBudget for {deleted.category} deleted successfully!")
        return True

    except ValueError as error:
        print(f"\nUnable to delete budget: {error}")
        pause()
        return False

def pause(message: str = "Pres Enter to return to the main menu") -> None:
    """Wait for the user before returning to the main menu"""
    input(f"\n{message}")

def display_menu() -> None:
    """Display the BizTrack main menu."""

    print("\n" + "=" * 40)
    print("             BIZTRACK")
    print("   Small Business Financial Manager")
    print("=" * 40)

    print("\nTRANSACTIONS")
    print("1. Record a transaction")
    print("2. View all transactions")
    print("3. Search transactions")
    print("4. Edit a transaction")
    print("5. Delete a transaction")

    print("\nFINANCIAL OVERVIEW")
    print("6. View financial summary")
    print("7. Generate monthly report")

    print("\nBUDGET MANAGEMENT")
    print("8. Create monthly budget")
    print("9. View budget report")
    print("10. Edit budget")
    print("11. Delete budget")

    print("\n0. Exit")
    print("=" * 40)

def main() -> None:
    """Run the BizTrack command-line application."""
    transactions = load_transactions(TRANSACTIONS_FILE)
    budgets = load_budgets(BUDGETS_FILE)

    while True:
        display_menu()

        choice = input("Select an option: ").strip()

        if choice == "0":
            print("\nThank you for using BizTrack. Goodbye!")
            break

        elif choice == "1":
            if record_transaction_cli(transactions):
                save_transactions(transactions,TRANSACTIONS_FILE)
                pause()

        elif choice == "2":
            display_transactions(transactions)

        elif choice == "3":
            search_transactions_cli(transactions)

        elif choice == "4":
            if edit_transaction_cli(transactions):
                save_transactions(transactions,TRANSACTIONS_FILE)
                pause()
        elif choice == "5":
            if delete_transaction_cli(transactions):
                save_transactions(transactions,TRANSACTIONS_FILE)
                pause()

        elif choice == "6":
            display_financial_summary(transactions)
            
        elif choice == "7":
            display_monthly_report(transactions)

        elif choice == "8":
            if create_budget_cli(budgets):
                save_budgets(budgets, BUDGETS_FILE)
                pause()

        elif choice == "9":
            display_budget_report(budgets,transactions)

        elif choice == "10":
            if edit_budget_cli(budgets):
                save_budgets(budgets,BUDGETS_FILE)
                pause()

        elif choice == "11":
            if delete_budget_cli(budgets):
                save_budgets(budgets,BUDGETS_FILE)
                pause()

        else:
            print("\nInvalid option. Please select a valid menu number.")

if __name__ == "__main__":
    main()