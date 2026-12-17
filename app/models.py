"""
Data models and dataclasses for the AI-Powered IT Helpdesk & Incident Management System.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any


@dataclass
class Ticket:
    ticket_id: str
    employee_name: str
    employee_email: str
    department: str
    title: str
    description: str
    category: str = "Other"
    priority: str = "Medium"
    sentiment: str = "Neutral"
    status: str = "Open"
    assigned_team: str = "IT Support"
    assigned_employee: str = "Unassigned"
    created_at: Optional[str] = None
    sla_deadline: Optional[str] = None
    resolved_at: Optional[str] = None
    resolution_notes: Optional[str] = None
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "ticket_id": self.ticket_id,
            "employee_name": self.employee_name,
            "employee_email": self.employee_email,
            "department": self.department,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "priority": self.priority,
            "sentiment": self.sentiment,
            "status": self.status,
            "assigned_team": self.assigned_team,
            "assigned_employee": self.assigned_employee,
            "created_at": self.created_at,
            "sla_deadline": self.sla_deadline,
            "resolved_at": self.resolved_at,
            "resolution_notes": self.resolution_notes,
        }


@dataclass
class TicketAnalysis:
    ticket_id: str
    predicted_category: str
    confidence_score: float
    detected_priority: str
    priority_reason: str
    detected_sentiment: str
    sentiment_score: float
    similar_ticket_ids: str  # Comma-separated or JSON list
    suggested_kb_id: Optional[int] = None
    suggested_resolution: str = ""
    created_at: Optional[str] = None


@dataclass
class KnowledgeBaseItem:
    id: Optional[int]
    category: str
    title: str
    symptoms: str
    troubleshooting_steps: str
    solution: str


@dataclass
class SLARecord:
    ticket_id: str
    priority: str
    created_at: str
    sla_deadline: str
    sla_hours: int
    sla_status: str  # Within SLA, Due Soon, Breached, Completed Within SLA, Completed After SLA
    is_escalated: bool = False
    escalated_at: Optional[str] = None
