"""
Rule-based Priority Engine for transparent, explainable IT ticket priority detection.
Assigns priority levels (Critical, High, Medium, Low) with human-understandable explanations.
"""

from typing import Tuple


def determine_priority(title: str, description: str, category: str = "Other") -> Tuple[str, str]:
    """
    Determine priority level and explainable reason string.
    Returns: (priority_level, reasoning_explanation)
    """
    text = f"{title} {description}".lower()

    # --- CRITICAL PRIORITY CRITERIA ---
    critical_keywords = [
        "ransomware", "security breach", "unauthorized access", "malware",
        "company-wide outage", "production database down", "prod db down",
        "total outage", "internet outage in", "all users lost", "firewall breach"
    ]
    for kw in critical_keywords:
        if kw in text:
            return (
                "Critical",
                f"Assigned CRITICAL priority due to major risk indicator: '{kw}'. High risk of security breach, data loss, or company-wide outage."
            )

    if category == "Security" and any(w in text for w in ["phishing", "breach", "unrecognized login", "russia", "suspicious"]):
        return (
            "Critical",
            "Assigned CRITICAL priority because Security category contains active threat indicators requiring immediate isolation."
        )

    if category == "Database" and any(w in text for w in ["prod", "production", "out of memory", "oom killed", "timeout"]):
        return (
            "Critical",
            "Assigned CRITICAL priority due to production database system failure affecting enterprise application servers."
        )

    # --- HIGH PRIORITY CRITERIA ---
    high_keywords = [
        "vpn connection failing", "vpn unavailable", "cannot connect to vpn",
        "account locked", "active directory", "sap erp", "payroll",
        "jenkins", "battery swelling", "tax calculation", "workday portal"
    ]
    for kw in high_keywords:
        if kw in text:
            return (
                "High",
                f"Assigned HIGH priority due to business-critical service disruption indicator: '{kw}'. Directly blocks employee workflow or core applications."
            )

    if category in ["Account & Access", "Network"] and any(w in text for w in ["locked", "expired", "failed", "offline", "timeout"]):
        return (
            "High",
            f"Assigned HIGH priority because {category} failure prevents employee access to corporate resources."
        )

    # --- MEDIUM PRIORITY CRITERIA ---
    medium_keywords = [
        "outlook", "email", "wi-fi", "wifi", "printer", "excel",
        "software crash", "shared drive", "npm", "license error", "docker"
    ]
    for kw in medium_keywords:
        if kw in text:
            return (
                "Medium",
                f"Assigned MEDIUM priority for standard software/hardware issue indicator: '{kw}'. Affects individual productivity with partial workarounds."
            )

    if category in ["Software", "Email", "Hardware"]:
        return (
            "Medium",
            f"Assigned MEDIUM priority for standard {category} support ticket."
        )

    # --- LOW PRIORITY CRITERIA ---
    low_keywords = [
        "request", "keyboard", "monitor resolution", "vimeo", "dual monitor",
        "barcode scanner", "font", "license activation", "how to", "question"
    ]
    for kw in low_keywords:
        if kw in text:
            return (
                "Low",
                f"Assigned LOW priority for general service request or minor adjustment indicator: '{kw}'. Non-urgent ticket."
            )

    return (
        "Low",
        "Assigned LOW priority as standard baseline ticket with no urgent keywords detected."
    )
