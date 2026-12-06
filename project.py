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
