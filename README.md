BizTrack — Small Business Financial Manager

Video Demo: [INSERT VIDEO URL]

Description

BizTrack is a command-line financial management application built with Python to help small business owners track their income, expenses, and monthly budgets. It was developed as my final project for Harvard University's CS50's Introduction to Programming with Python (CS50P).

The application addresses a simple but important problem: small businesses need a straightforward way to monitor their financial activities, understand their cash position, and keep spending within planned limits. BizTrack provides these capabilities through an easy-to-use command-line interface, with all monetary values handled in Nigerian naira (₦).

Users can record and manage financial transactions, generate financial summaries, review monthly reports, and create budgets for different expense categories. The application calculates spending against each budget automatically using recorded expense transactions.

Features

- Transaction Management: Record income and expenses, view all transactions, search using keywords and filters, edit existing records, and delete transactions.
- Financial Summary: Calculate total income, total expenses, and net cash position.
- Monthly Reports: Generate reports showing monthly income, expenses, net cash position, and spending by expense category.
- Budget Management: Create, view, edit, and delete monthly budgets for expense categories.
- Budget Monitoring: Compare actual expenses against monthly budget limits and identify exceeded budgets.
- Data Persistence: Store transactions and budgets locally using JSON files, allowing records to remain available between application sessions.
- Input Validation: Validate transaction amounts, dates, categories, and budget information to prevent invalid records.

Technologies and Libraries

- Python: Core programming language.
- JSON: Local data storage and persistence.
- Decimal: Accurate financial calculations without floating-point precision issues.
- Dataclasses: Structured representation of transactions and budgets.
- UUID: Generation of unique transaction and budget identifiers.
- Pathlib: File and directory management.
- Pytest: Automated testing of application functions.

Project Structure

- "project.py" — Contains the application logic, data models, financial calculations, persistence functions, and command-line interface.
- "test_project.py" — Contains automated tests for the application's core functions.
- "requirements.txt" — Lists the external Python dependencies required for testing.
- "data/" — Stores the JSON files used for transaction and budget records.
- ".gitignore" — Excludes virtual environments, Python cache files, test cache files, and local financial data from version control.

Installation and Setup

Requirements

- Python 3.10 or later.
- Git.
- pip.

1. Clone the repository

git clone 
cd BizTrack https://github.com/Crizdan/BizTrack.git

2. Create a virtual environment

python -m venv .venv

3. Activate the virtual environment

On Windows PowerShell:

.venv\Scripts\Activate.ps1

On macOS or Linux:

source .venv/bin/activate

4. Install dependencies

pip install -r requirements.txt

Usage

Run the application from the project directory:

python project.py

Follow the interactive menu to record transactions, view financial summaries, generate reports, and manage monthly budgets.

BizTrack stores its data locally in JSON files inside the "data/" directory. These files are created and updated as records are saved.

Running Tests

To run the automated test suite:

pytest -v

Design Decisions

Several design decisions were made to keep BizTrack reliable, maintainable, and appropriate for its intended use.

JSON for persistence: JSON provides a lightweight way to store structured data locally without requiring an external database or additional infrastructure.

Decimal for financial calculations: Financial applications require accurate monetary calculations. Python's "Decimal" was chosen instead of floating-point numbers to avoid precision issues.

Dataclasses for data models: The "Transaction" and "Budget" classes use dataclasses to represent structured records clearly and reduce unnecessary boilerplate.

Command-line interface: A CLI was selected to keep the project focused on Python programming concepts, application logic, validation, and data management rather than spending development time on a graphical interface.

Automated testing: Pytest was used to test important application functions and verify that core calculations and operations behave as expected.

Scope and Limitations

BizTrack is designed as a lightweight, local financial tracking tool for small businesses. It uses cash-based transaction tracking and is not intended to replace professional accounting software.

The current version supports Nigerian naira only and does not include cloud synchronisation, multiple users, bank integrations, inventory management, or formal accounting features.