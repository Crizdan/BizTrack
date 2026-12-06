from datetime import date
from decimal import Decimal
import pytest
from pathlib import Path
from project import(
    Budget,
    Transaction,
    create_transaction,
    calculate_financial_summary,
    calculate_budget_status,
    save_transactions,
    load_transactions,
    save_budgets,
    load_budgets,
    search_transactions
)


def test_create_transaction():
    transaction = create_transaction(
        "income",
        "150000.00",
        "sales",
        "Product sales",
        "2026-12-06",
    )

    assert isinstance(transaction, Transaction)
    assert transaction.transaction_type == "income"
    assert transaction.amount == Decimal("150000.00")
    assert transaction.category == "sales"
    assert transaction.description == "Product sales"
    assert transaction.transaction_date == date(2026, 12, 6)
    assert transaction.id


def test_create_transaction_invalid_type():
    with pytest.raises(ValueError):
        create_transaction(
            "transfer",
            "10000",
            "sales",
            "Invalid transaction",
            "2026-12-06",
        )


def test_create_transaction_invalid_amount():
    with pytest.raises(ValueError):
        create_transaction(
            "income",
            "-5000",
            "sales",
            "Invalid amount",
            "2026-12-06",
        )


def test_create_transaction_invalid_category():
    with pytest.raises(ValueError):
        create_transaction(
            "expense",
            "5000",
            "sales",
            "Invalid category",
            "2026-12-06",
        )


def test_calculate_financial_summary():
    transactions = [
        create_transaction("income", "500000", "sales", "Sales", "2026-12-01"),
        create_transaction("expense", "120000", "rent", "Rent", "2026-12-02"),
        create_transaction("expense", "60000", "electricity", "Electricity", "2026-12-03"),
    ]

    summary = calculate_financial_summary(transactions)

    assert summary["total_income"] == Decimal("500000.00")
    assert summary["total_expenses"] == Decimal("180000.00")
    assert summary["net_cash_position"] == Decimal("320000.00")


def test_calculate_financial_summary_empty():
    summary = calculate_financial_summary([])

    assert summary["total_income"] == Decimal("0.00")
    assert summary["total_expenses"] == Decimal("0.00")
    assert summary["net_cash_position"] == Decimal("0.00")


def test_calculate_budget_status():
    budget = Budget(
        id="budget-001",
        category="electricity",
        monthly_limit=Decimal("50000.00"),
        month="2026-12",
    )

    transactions = [
        create_transaction("expense", "20000", "electricity", "First bill", "2026-12-02"),
        create_transaction("expense", "15000", "electricity", "Second bill", "2026-12-05"),
        create_transaction("expense", "10000", "rent", "Shop rent", "2026-12-06"),
        create_transaction("expense", "8000", "electricity", "January bill", "2027-01-02"),
    ]

    status = calculate_budget_status(budget, transactions)

    assert status["monthly_limit"] == Decimal("50000.00")
    assert status["total_spent"] == Decimal("35000.00")
    assert status["remaining"] == Decimal("15000.00")
    assert status["exceeded"] is False


def test_calculate_budget_status_exceeded():
    budget = Budget(
        id="budget-002",
        category="electricity",
        monthly_limit=Decimal("50000.00"),
        month="2026-12",
    )

    transactions = [
        create_transaction("expense", "60000", "electricity", "Electricity bills", "2026-12-05"),
    ]

    status = calculate_budget_status(budget, transactions)

    assert status["total_spent"] == Decimal("60000.00")
    assert status["remaining"] == Decimal("-10000.00")
    assert status["exceeded"] is True


def test_transaction_persistence(tmp_path):
    file_path = tmp_path / "transactions.json"

    transaction = create_transaction(
        "income",
        "150000.00",
        "sales",
        "Product sales",
        "2026-12-06",
    )

    save_transactions([transaction], file_path)
    loaded = load_transactions(file_path)

    assert len(loaded) == 1
    assert loaded[0].id == transaction.id
    assert loaded[0].amount == Decimal("150000.00")
    assert isinstance(loaded[0].amount, Decimal)
    assert loaded[0].transaction_date == date(2026, 12, 6)


def test_budget_persistence(tmp_path):
    file_path = tmp_path / "budgets.json"

    budget = Budget(
        id="budget-001",
        category="electricity",
        monthly_limit=Decimal("50000.00"),
        month="2026-12",
    )

    save_budgets([budget], file_path)
    loaded = load_budgets(file_path)

    assert len(loaded) == 1
    assert loaded[0].id == budget.id
    assert loaded[0].monthly_limit == Decimal("50000.00")
    assert isinstance(loaded[0].monthly_limit, Decimal)
    assert loaded[0].month == "2026-12"

def test_search_transactions():
    transactions = [
        create_transaction(
            "income", "150000", "sales",
            "Product sales", "2026-12-01"
        ),
        create_transaction(
            "expense", "20000", "electricity",
            "Electricity bill", "2026-12-05"
        ),
        create_transaction(
            "expense", "50000", "rent",
            "Shop rent", "2026-12-06"
        ),
        create_transaction(
            "expense", "15000", "electricity",
            "Electricity bill", "2027-01-03"
        ),
    ]

    # Search by keyword
    results = search_transactions(
        transactions, keyword="electricity"
    )
    assert len(results) == 2

    # Search by transaction type
    results = search_transactions(
        transactions, transaction_type="income"
    )
    assert len(results) == 1

    # Combine category and month filters
    results = search_transactions(
        transactions,
        category="electricity",
        month="2026-12",
    )
    assert len(results) == 1
    assert results[0].amount == Decimal("20000")