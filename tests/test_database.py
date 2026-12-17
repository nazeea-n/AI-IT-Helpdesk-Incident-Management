"""
Unit tests for Database Operations & Parameterized SQL Queries.
"""

import pytest
import tempfile
import os
from app.database import (
    init_db,
    create_ticket,
    get_ticket_by_id,
    get_all_tickets,
    update_ticket_status,
    save_ticket_analysis,
    get_ticket_analysis,
    get_dashboard_metrics
)
from app.utils import generate_ticket_id, format_timestamp


@pytest.fixture
def temp_db():
    with tempfile.TemporaryDirectory() as tmp_dir:
        db_path = os.path.join(tmp_dir, "test_helpdesk.db")
        init_db(db_path)
        yield db_path


def test_create_and_get_ticket(temp_db):
    t_id = generate_ticket_id(100)
    now = format_timestamp()

    ticket_dict = {
        "ticket_id": t_id,
        "employee_name": "Test User",
        "employee_email": "test.user@company.corp",
        "department": "Engineering",
        "title": "Unit Test Issue",
        "description": "This is a detailed unit test description.",
        "category": "Software",
        "priority": "Medium",
        "sentiment": "Neutral",
        "status": "Open",
        "assigned_team": "IT Support",
        "assigned_employee": "Unassigned",
        "created_at": now,
        "sla_deadline": now
    }

    success = create_ticket(ticket_dict, db_path=temp_db)
    assert success is True

    fetched = get_ticket_by_id(t_id, db_path=temp_db)
    assert fetched is not None
    assert fetched["ticket_id"] == t_id
    assert fetched["employee_name"] == "Test User"
    assert fetched["category"] == "Software"


def test_update_ticket_status(temp_db):
    t_id = "TKT-2026-9999"
    now = format_timestamp()

    ticket_dict = {
        "ticket_id": t_id,
        "employee_name": "Test User",
        "employee_email": "test.user@company.corp",
        "department": "Finance",
        "title": "Printer Error",
        "description": "Printer offline on 2nd floor",
        "category": "Hardware",
        "priority": "Low",
        "sentiment": "Neutral",
        "status": "Open",
        "assigned_team": "Hardware Support",
        "assigned_employee": "Unassigned",
        "created_at": now,
        "sla_deadline": now
    }
    create_ticket(ticket_dict, db_path=temp_db)

    update_success = update_ticket_status(
        t_id,
        status="Resolved",
        assigned_team="Hardware Support",
        assigned_employee="Rajesh Khan",
        resolution_notes="Reconnected network cable.",
        db_path=temp_db
    )
    assert update_success is True

    updated = get_ticket_by_id(t_id, db_path=temp_db)
    assert updated["status"] == "Resolved"
    assert updated["assigned_employee"] == "Rajesh Khan"
    assert updated["resolved_at"] is not None


def test_dashboard_metrics(temp_db):
    metrics = get_dashboard_metrics(db_path=temp_db)
    assert "total_tickets" in metrics
    assert "open_tickets" in metrics
    assert "in_progress_tickets" in metrics
    assert "resolved_tickets" in metrics
    assert metrics["total_tickets"] >= 0
