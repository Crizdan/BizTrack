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
    search_transactions,
    edit_transaction,
    delete_transaction,
    create_budget,
    edit_budget,
    delete_budget,
    generate_monthly_report,
    generate_budget_report,
    format_currency,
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

def test_edit_transaction():
    transaction = create_transaction(
        "expense",
        "20000",
        "electricity",
        "Electricity bill",
        "2026-12-06",
    )

    transactions = [transaction]
    original_id = transaction.id

    updated = edit_transaction(
        transactions,
        original_id,
        amount="25000",
        description="Corrected electricity bill",
    )

    assert updated.amount == Decimal("25000")
    assert updated.description == "Corrected electricity bill"
    assert updated.id == original_id
    assert transactions[0] == updated


def test_edit_transaction_invalid_amount():
    transaction = create_transaction(
        "expense",
        "20000",
        "electricity",
        "Electricity bill",
        "2026-12-06",
    )

    transactions = [transaction]

    with pytest.raises(ValueError):
        edit_transaction(
            transactions,
            transaction.id,
            amount="-5000",
        )

    # Original transaction remains unchanged
    assert transactions[0].amount == Decimal("20000")


def test_delete_transaction():
    transaction = create_transaction(
        "expense",
        "20000",
        "electricity",
        "Electricity bill",
        "2026-12-06",
    )

    transactions = [transaction]

    deleted = delete_transaction(transactions, transaction.id)

    assert deleted.id == transaction.id
    assert len(transactions) == 0


def test_delete_transaction_not_found():
    with pytest.raises(ValueError):
        delete_transaction([], "non-existent-id")

def test_create_budget():
    budgets = []

    budget = create_budget(
        budgets,
        "electricity",
        "50000.00",
        "2026-12",
    )

    assert isinstance(budget, Budget)
    assert budget.category == "electricity"
    assert budget.monthly_limit == Decimal("50000.00")
    assert budget.month == "2026-12"
    assert budget.id


def test_create_budget_invalid_category():
    with pytest.raises(ValueError):
        create_budget([], "sales", "50000", "2026-12")


def test_create_budget_invalid_amount():
    with pytest.raises(ValueError):
        create_budget([], "electricity", "-5000", "2026-12")


def test_create_budget_invalid_month():
    with pytest.raises(ValueError):
        create_budget([], "electricity", "50000", "December 2026")


def test_create_budget_duplicate():
    budgets = [
        Budget(
            id="budget-001",
            category="electricity",
            monthly_limit=Decimal("50000"),
            month="2026-12",
        )
    ]

    with pytest.raises(ValueError):
        create_budget(
            budgets,
            "electricity",
            "60000",
            "2026-12",
        )

def test_edit_budget():
    budget = Budget(
        id="budget-001",
        category="electricity",
        monthly_limit=Decimal("50000"),
        month="2026-12",
    )

    budgets = [budget]

    updated = edit_budget(
        budgets,
        "budget-001",
        monthly_limit="75000",
    )

    assert updated.id == "budget-001"
    assert updated.monthly_limit == Decimal("75000")
    assert updated.category == "electricity"
    assert budgets[0] == updated


def test_edit_budget_duplicate():
    budgets = [
        Budget(
            id="budget-001",
            category="electricity",
            monthly_limit=Decimal("50000"),
            month="2026-12",
        ),
        Budget(
            id="budget-002",
            category="rent",
            monthly_limit=Decimal("100000"),
            month="2026-12",
        ),
    ]

    with pytest.raises(ValueError):
        edit_budget(
            budgets,
            "budget-002",
            category="electricity",
        )


def test_delete_budget():
    budget = Budget(
        id="budget-001",
        category="electricity",
        monthly_limit=Decimal("50000"),
        month="2026-12",
    )

    budgets = [budget]

    deleted = delete_budget(budgets, "budget-001")

    assert deleted.id == "budget-001"
    assert len(budgets) == 0


def test_delete_budget_not_found():
    with pytest.raises(ValueError):
        delete_budget([], "non-existent-id")

def test_generate_monthly_report():
    transactions = [
        create_transaction(
            "income", "500000", "sales",
            "Product sales", "2026-12-01"
        ),
        create_transaction(
            "expense", "120000", "rent",
            "Shop rent", "2026-12-02"
        ),
        create_transaction(
            "expense", "60000", "electricity",
            "Electricity bill", "2026-12-03"
        ),
        create_transaction(
            "income", "200000", "services",
            "Service payment", "2027-01-02"
        ),
    ]

    report = generate_monthly_report(transactions, "2026-12")

    assert report["total_income"] == Decimal("500000")
    assert report["total_expenses"] == Decimal("180000")
    assert report["net_cash_position"] == Decimal("320000")
    assert report["transaction_count"] == 3

    assert report["category_spending"]["rent"] == Decimal("120000")
    assert report["category_spending"]["electricity"] == Decimal("60000")


def test_generate_monthly_report_empty():
    report = generate_monthly_report([], "2026-12")

    assert report["total_income"] == Decimal("0.00")
    assert report["total_expenses"] == Decimal("0.00")
    assert report["net_cash_position"] == Decimal("0.00")
    assert report["category_spending"] == {}
    assert report["transaction_count"] == 0


def test_generate_monthly_report_invalid_month():
    with pytest.raises(ValueError):
        generate_monthly_report([], "December 2026")
def test_generate_budget_report():
    budgets = [
        create_budget([], "rent", Decimal("100000"), "2026-12"),
        create_budget([], "transport", Decimal("30000"), "2026-12"),
        create_budget([], "electricity", Decimal("25000"), "2026-12"),
        create_budget([], "rent", Decimal("120000"), "2027-01"),
    ]

    transactions = [
        create_transaction(
            "expense", Decimal("80000"), "rent",
            "December rent", "2026-12-05"
        ),
        create_transaction(
            "expense", Decimal("35000"), "transport",
            "Transport expenses", "2026-12-10"
        ),
        create_transaction(
            "expense", Decimal("15000"), "electricity",
            "Electricity bill", "2026-12-15"
        ),
    ]

    report = generate_budget_report(budgets, transactions, "2026-12")

    assert len(report) == 3

    rent = next(item for item in report if item["category"] == "rent")
    transport = next(item for item in report if item["category"] == "transport")
    electricity = next(item for item in report if item["category"] == "electricity")

    assert rent["monthly_limit"] == Decimal("100000")
    assert rent["total_spent"] == Decimal("80000")
    assert rent["remaining"] == Decimal("20000")
    assert rent["exceeded"] is False

    assert transport["monthly_limit"] == Decimal("30000")
    assert transport["total_spent"] == Decimal("35000")
    assert transport["remaining"] == Decimal("-5000")
    assert transport["exceeded"] is True

    assert electricity["monthly_limit"] == Decimal("25000")
    assert electricity["total_spent"] == Decimal("15000")
    assert electricity["remaining"] == Decimal("10000")
    assert electricity["exceeded"] is False

def test_generate_budget_report_empty():
    report = generate_budget_report([],[],"2026-12")

    assert report == []

def test_generate_budget_report_invalid_month():
    with pytest.raises(ValueError, match="Month must be in YYYY-MM format"):
        generate_budget_report([], [], "2026-13")

def test_format_currency():
    assert format_currency(Decimal("150000")) == "₦150,000.00"
    assert format_currency(Decimal("2500.50")) == "₦2,500.50"
    assert format_currency(Decimal("0")) == "₦0.00"