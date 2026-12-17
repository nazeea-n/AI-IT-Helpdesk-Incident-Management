"""
Utility functions for ticket ID generation, date formatting, input validation, and UI badges.
"""

from datetime import datetime, timedelta
import re
from typing import Tuple, Dict, Any


def generate_ticket_id(last_counter: int = 0) -> str:
    """
    Generate ticket ID in format TKT-YYYY-XXXX.
    Example: TKT-2026-0051
    """
    year = datetime.now().year
    counter_str = f"{last_counter + 1:04d}"
    return f"TKT-{year}-{counter_str}"


def format_timestamp(dt: datetime = None) -> str:
    """Format datetime object into standard string 'YYYY-MM-DD HH:MM:SS'."""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def parse_timestamp(ts_str: str) -> datetime:
    """Parse timestamp string into datetime object."""
    if not ts_str:
        return datetime.now()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(ts_str, fmt)
        except ValueError:
            continue
    return datetime.now()


def validate_email(email: str) -> bool:
    """Validate email format using regex."""
    if not email:
        return False
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(pattern, email.strip()))


def validate_ticket_input(name: str, email: str, title: str, description: str) -> Tuple[bool, str]:
    """Validate user inputs for ticket submission."""
    if not name or len(name.strip()) < 2:
        return False, "Employee Name must be at least 2 characters long."
    if not validate_email(email):
        return False, "Please enter a valid email address (e.g. employee@company.corp)."
    if not title or len(title.strip()) < 5:
        return False, "Issue Title must be at least 5 characters long."
    if not description or len(description.strip()) < 10:
        return False, "Issue Description must be at least 10 characters long to allow proper analysis."
    return True, "Success"


def get_priority_color(priority: str) -> str:
    """Return color hex code or CSS badge style for priority."""
    colors = {
        "Critical": "#d9534f",  # Red
        "High": "#f0ad4e",      # Orange
        "Medium": "#5bc0de",    # Cyan
        "Low": "#5cb85c",       # Green
    }
    return colors.get(priority, "#6c757d")


def get_status_color(status: str) -> str:
    """Return color hex code for status."""
    colors = {
        "Open": "#f0ad4e",
        "In Progress": "#0275d8",
        "Resolved": "#5cb85c",
        "Closed": "#6c757d",
    }
    return colors.get(status, "#6c757d")


def get_sla_status_color(sla_status: str) -> str:
    """Return color hex code for SLA status."""
    colors = {
        "Within SLA": "#5cb85c",
        "Due Soon": "#f0ad4e",
        "Breached": "#d9534f",
        "Completed Within SLA": "#28a745",
        "Completed After SLA": "#dc3545",
    }
    return colors.get(sla_status, "#6c757d")
