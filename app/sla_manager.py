"""
SLA Manager for IT Incident Management System.
Calculates SLA deadlines based on priority, computes time remaining, detects breaches, and manages escalations.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Tuple
from app.utils import parse_timestamp, format_timestamp

# SLA Hours by Priority
SLA_HOURS_MAP = {
    "Critical": 2,
    "High": 4,
    "Medium": 8,
    "Low": 24
}


def calculate_sla_deadline(created_at_str: str, priority: str) -> Tuple[str, int]:
    """
    Calculate SLA deadline string and SLA target hours based on priority.
    Returns: (sla_deadline_str, sla_hours)
    """
    created_dt = parse_timestamp(created_at_str)
    hours = SLA_HOURS_MAP.get(priority, 8)
    deadline_dt = created_dt + timedelta(hours=hours)
    return format_timestamp(deadline_dt), hours


def evaluate_sla_status(
    created_at_str: str,
    sla_deadline_str: str,
    status: str,
    resolved_at_str: str = None
) -> Dict[str, Any]:
    """
    Evaluate actual SLA status based on creation time, deadline, current status, and resolution time.
    Returns dictionary with: sla_status, time_remaining_str, is_breached, is_escalated
    """
    now = datetime.now()
    deadline_dt = parse_timestamp(sla_deadline_str)

    # If ticket is already resolved or closed
    if status in ("Resolved", "Closed"):
        # Fall back to "now" if the resolution timestamp was never recorded
        resolved_dt = parse_timestamp(resolved_at_str) if resolved_at_str else now
        if resolved_dt <= deadline_dt:
            return {
                "sla_status": "Completed Within SLA",
                "time_remaining_str": "Resolved on time",
                "is_breached": False,
                "is_escalated": False,
                "minutes_remaining": 0
            }
        else:
            diff = resolved_dt - deadline_dt
            hours_over = round(diff.total_seconds() / 3600, 1)
            return {
                "sla_status": "Completed After SLA",
                "time_remaining_str": f"Breached by {hours_over} hrs",
                "is_breached": True,
                "is_escalated": True,
                "minutes_remaining": -int(diff.total_seconds() / 60)
            }

    # Active Ticket SLA evaluation
    time_diff = deadline_dt - now
    minutes_left = int(time_diff.total_seconds() / 60)

    if minutes_left < 0:
        mins_over = abs(minutes_left)
        hours_over = round(mins_over / 60, 1)
        return {
            "sla_status": "Breached",
            "time_remaining_str": f"Overdue by {hours_over} hrs",
            "is_breached": True,
            "is_escalated": True,
            "minutes_remaining": minutes_left
        }
    elif minutes_left <= 60:
        return {
            "sla_status": "Due Soon",
            "time_remaining_str": f"{minutes_left} mins remaining",
            "is_breached": False,
            "is_escalated": False,
            "minutes_remaining": minutes_left
        }
    else:
        hours_left = round(minutes_left / 60, 1)
        return {
            "sla_status": "Within SLA",
            "time_remaining_str": f"{hours_left} hrs remaining",
            "is_breached": False,
            "is_escalated": False,
            "minutes_remaining": minutes_left
        }
