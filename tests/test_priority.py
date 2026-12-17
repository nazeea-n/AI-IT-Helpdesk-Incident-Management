"""
Unit tests for Priority Engine.
"""

import pytest
from app.priority_engine import determine_priority


def test_critical_priority_ransomware():
    priority, reason = determine_priority("Ransomware alert on endpoint", "Files being encrypted")
    assert priority == "Critical"
    assert "ransomware" in reason.lower()


def test_critical_priority_database_outage():
    priority, reason = determine_priority("Production database down", "Prod DB host unreachable", category="Database")
    assert priority == "Critical"
    assert "production database" in reason.lower() or "critical" in reason.lower()


def test_high_priority_vpn():
    priority, reason = determine_priority("VPN connection failing", "Cannot access internal network")
    assert priority == "High"
    assert "High" in priority


def test_high_priority_account_lockout():
    priority, reason = determine_priority("Active Directory account locked", "User locked out after password attempts")
    assert priority == "High"


def test_medium_priority_software():
    priority, reason = determine_priority("Outlook email client crashing", "Error 0x8004010F on startup")
    assert priority == "Medium"


def test_low_priority_request():
    priority, reason = determine_priority("Request for dual monitor setup", "Need second screen for office desk")
    assert priority == "Low"
