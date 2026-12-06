import json
import uuid
from dataclasses import dataclass
from datetime import date
from decimal import Decimal,InvalidOperation
from pathlib import Path

@dataclass
class Transaction:
    id: str
    Transaction_type: str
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