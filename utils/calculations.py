"""
Analytical calculations and KPI calculation rules for Library Management Analytics.
Provides business logic for overdue items, circulation metrics, and query traceability.
"""

from datetime import datetime, date
from typing import Dict, Any, List
import pandas as pd


def calculate_due_date(issue_date_val: date, period_days: int = 14) -> date:
    """Calculates due date given issue date and loan period."""
    return issue_date_val + pd.Timedelta(days=period_days)


def calculate_overdue_days(due_date_str: str, return_date_str: str = None) -> int:
    """
    Calculates overdue days:
    - If book is not yet returned: Current Date - Due Date (if > 0)
    - If book was returned: Return Date - Due Date (if > 0)
    - Otherwise returns 0.
    """
    try:
        due = datetime.strptime(str(due_date_str)[:10], "%Y-%m-%d").date()
        if return_date_str and pd.notna(return_date_str) and str(return_date_str).strip() != "":
            ret = datetime.strptime(str(return_date_str)[:10], "%Y-%m-%d").date()
            diff = (ret - due).days
        else:
            today = date.today()
            diff = (today - due).days
        return max(0, diff)
    except Exception:
        return 0


def get_kpi_traceability_info() -> Dict[str, Dict[str, str]]:
    """
    Returns SQL logic and calculation formulas for every KPI indicator for full data traceability.
    """
    return {
        "Total Books": {
            "Formula": "COUNT(*) for book records; SUM(total_copies) for physical copies.",
            "SQL": "SELECT COUNT(*) AS total_titles, COALESCE(SUM(total_copies), 0) AS total_physical_copies FROM Books;",
            "Description": "Counts catalog records and the total number of physical copies."
        },
        "Total Registered Members": {
            "Formula": "COUNT(*) from Members; count rows with status = 'Active' for active members.",
            "SQL": "SELECT COUNT(*) AS total_members, COALESCE(SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END), 0) AS active_members FROM Members;",
            "Description": "Counts all registered members and members whose status is Active."
        },
        "Total Books Issued": {
            "Formula": "COUNT(issue_id) from Transactions table.",
            "SQL": "SELECT COUNT(*) AS total_issued FROM Transactions;",
            "Description": "Lifetime total circulation cycles recorded across all academic sessions."
        },
        "Currently Borrowed Books": {
            "Formula": "COUNT(issue_id) WHERE return_date IS NULL.",
            "SQL": "SELECT COUNT(*) FROM Transactions WHERE return_date IS NULL;",
            "Description": "Books currently in circulation outside the physical library."
        },
        "Overdue Books": {
            "Formula": "COUNT(issue_id) WHERE return_date IS NULL AND CURRENT_DATE > due_date.",
            "SQL": "SELECT COUNT(*) FROM Transactions WHERE return_date IS NULL AND date('now') > date(due_date);",
            "Description": "Unreturned loans whose recorded due date is before today. The due date is set when the loan is issued."
        },
        "Total Books Returned": {
            "Formula": "COUNT(issue_id) WHERE return_date IS NOT NULL.",
            "SQL": "SELECT COUNT(*) FROM Transactions WHERE return_date IS NOT NULL;",
            "Description": "Historical loans successfully checked back into library inventory."
        }
    }


def compute_circulation_rates(total_copies: int, currently_borrowed: int) -> Dict[str, float]:
    """Computes utilization rate of the library collection."""
    if total_copies == 0:
        return {"utilization_rate": 0.0, "availability_rate": 0.0}
    utilization = round((currently_borrowed / total_copies) * 100, 2)
    availability = round(100.0 - utilization, 2)
    return {
        "utilization_rate": utilization,
        "availability_rate": availability
    }
