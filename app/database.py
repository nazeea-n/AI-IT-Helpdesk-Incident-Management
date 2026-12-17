"""
Database module for SQLite operations, schema creation, seeding, parameterized queries, and analytics aggregation.
"""

import sqlite3
import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple

DB_PATH_DEFAULT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "helpdesk.db")


def get_connection(db_path: str = DB_PATH_DEFAULT) -> sqlite3.Connection:
    """Get a thread-safe connection to SQLite database."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_PATH_DEFAULT):
    """Initialize database tables if they do not exist."""
    conn = get_connection(db_path)
    cursor = conn.cursor()

    # Tickets Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_id TEXT UNIQUE NOT NULL,
        employee_name TEXT NOT NULL,
        employee_email TEXT NOT NULL,
        department TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        category TEXT NOT NULL,
        priority TEXT NOT NULL,
        sentiment TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Open',
        assigned_team TEXT NOT NULL DEFAULT 'IT Support',
        assigned_employee TEXT NOT NULL DEFAULT 'Unassigned',
        created_at TEXT NOT NULL,
        sla_deadline TEXT NOT NULL,
        resolved_at TEXT,
        resolution_notes TEXT
    )
    """)

    # Ticket Analysis Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ticket_analysis (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_id TEXT UNIQUE NOT NULL,
        predicted_category TEXT NOT NULL,
        confidence_score REAL NOT NULL,
        detected_priority TEXT NOT NULL,
        priority_reason TEXT NOT NULL,
        detected_sentiment TEXT NOT NULL,
        sentiment_score REAL NOT NULL,
        similar_ticket_ids TEXT,
        suggested_resolution TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
    )
    """)

    # Knowledge Base Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS knowledge_base (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        title TEXT NOT NULL,
        symptoms TEXT NOT NULL,
        troubleshooting_steps TEXT NOT NULL,
        solution TEXT NOT NULL
    )
    """)

    # SLA Records Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sla_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_id TEXT UNIQUE NOT NULL,
        priority TEXT NOT NULL,
        created_at TEXT NOT NULL,
        sla_deadline TEXT NOT NULL,
        sla_hours INTEGER NOT NULL,
        sla_status TEXT NOT NULL,
        is_escalated INTEGER DEFAULT 0,
        escalated_at TEXT,
        FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
    )
    """)

    conn.commit()
    conn.close()

    # Seed knowledge base entries and default sample tickets if empty
    seed_knowledge_base(db_path)


def seed_knowledge_base(db_path: str = DB_PATH_DEFAULT):
    """Seed initial IT Knowledge Base entries if table is empty."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM knowledge_base")
    if cursor.fetchone()[0] == 0:
        kb_data = [
            (
                "Network",
                "VPN Connection Dropping or Access Refused",
                "Cisco AnyConnect or GlobalProtect VPN keeps disconnecting or fails TLS handshake",
                "1. Restart VPN service.\n2. Flush DNS cache via `ipconfig /flushdns`.\n3. Check if password expired in Active Directory.\n4. Clear stored portal credentials in Credential Manager.",
                "Reset user AD credentials or update VPN client to latest enterprise build."
            ),
            (
                "Network",
                "Wi-Fi Dropping in Conference Rooms / Office",
                "Laptops disconnect when switching access points or in crowded rooms",
                "1. Forget network profile 'Enterprise-Corporate'.\n2. Reconnect using 802.1X enterprise credentials.\n3. Update Wi-Fi card wireless network adapter drivers.",
                "Re-register device MAC address on wireless controller network segment."
            ),
            (
                "Email",
                "Microsoft Outlook Crashing or OST Corruption",
                "Outlook opens for 2 seconds and crashes with error 0x8004010F",
                "1. Start Outlook in Safe Mode (`outlook.exe /safe`).\n2. Disable recently installed Outlook add-ins.\n3. Rebuild corrupted OST data file in AppData directory.",
                "Create new Mail profile in Windows Control Panel and resync Exchange mailbox."
            ),
            (
                "Account & Access",
                "Active Directory Account Locked Out",
                "User receives 'Your account has been locked' error on Windows logon screen",
                "1. Verify employee identity via manager or HR system.\n2. Check for saved expired credentials in mobile devices.\n3. Unlock account in AD Users & Computers.",
                "Unlock account in Active Directory administrative console and trigger password reset link."
            ),
            (
                "Software",
                "Application Failing with Missing Runtime DLL Error",
                "Error 'MSVCP140.dll missing' or application crashes instantly on launch",
                "1. Check Windows Event Viewer for Application Crash logs.\n2. Reinstall Visual C++ Redistributable 2015-2022.\n3. Run `sfc /scannow` in Admin Command Prompt.",
                "Install missing runtime libraries and repair application installation via Add/Remove Programs."
            ),
            (
                "Hardware",
                "External Display / Dock Station Resolution Issues",
                "Monitor limited to 1080p instead of 4K or secondary screen undetected",
                "1. Power cycle USB-C / Thunderbolt docking station.\n2. Test direct HDMI connection.\n3. Reinstall Intel/NVIDIA GPU and DisplayLink firmware drivers.",
                "Update USB-C Dock controller firmware and update graphics adapter software."
            ),
            (
                "Database",
                "Database Connection Timeout / Port Unreachable",
                "Application logs show 'Connection refused on port 5432 / 3306'",
                "1. Verify database service daemon status (`systemctl status postgresql`).\n2. Check firewall listening ports.\n3. Verify max connection pool limits in `pg_hba.conf` / `my.cnf`.",
                "Restart database connection pool service and update firewall ingress rules."
            ),
            (
                "Security",
                "Suspicious Phishing Email or Endpoint Security Alert",
                "User reported urgent external email asking for credentials or suspicious download alert",
                "1. Isolate endpoint workstation from local LAN/Wi-Fi.\n2. Block sender domain at Secure Email Gateway.\n3. Run Defender/EDR full system anti-malware scan.",
                "Purge malicious message from organizational mailboxes and revoke user OAuth tokens."
            ),
            (
                "Other",
                "General Workstation Performance Degradation",
                "System running extremely slow with 100% CPU or Memory utilization",
                "1. Inspect Windows Task Manager for runaway background processes.\n2. Clear temporary files in `%temp%` directory.\n3. Verify available disk space on OS drive.",
                "Terminate stuck processes and perform disk cleanup on OS partition."
            )
        ]
        cursor.executemany("""
        INSERT INTO knowledge_base (category, title, symptoms, troubleshooting_steps, solution)
        VALUES (?, ?, ?, ?, ?)
        """, kb_data)
        conn.commit()
    conn.close()


def seed_sample_tickets(db_path: str = DB_PATH_DEFAULT, csv_path: str = None) -> int:
    """Seed initial sample tickets from sample_tickets.csv if tickets table is empty."""
    if csv_path is None:
        csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_tickets.csv")
    
    if not os.path.exists(csv_path):
        return 0

    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM tickets")
    count = cursor.fetchone()[0]

    if count == 0:
        df = pd.read_csv(csv_path).fillna("")
        inserted = 0
        for _, row in df.iterrows():
            cursor.execute("""
            INSERT OR IGNORE INTO tickets (
                ticket_id, employee_name, employee_email, department, title, description,
                category, priority, sentiment, status, assigned_team, assigned_employee,
                created_at, sla_deadline, resolved_at, resolution_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(row.get("ticket_id", "")),
                str(row.get("employee_name", "")),
                str(row.get("employee_email", "")),
                str(row.get("department", "Engineering")),
                str(row.get("title", "")),
                str(row.get("description", "")),
                str(row.get("category", "Other")),
                str(row.get("priority", "Medium")),
                str(row.get("sentiment", "Neutral")),
                str(row.get("status", "Open")),
                str(row.get("assigned_team", "IT Support")),
                str(row.get("assigned_employee", "Unassigned")),
                str(row.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
                str(row.get("sla_deadline", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
                str(row.get("resolved_at", "")) if row.get("resolved_at") else None,
                str(row.get("resolution_notes", "")) if row.get("resolution_notes") else None,
            ))
            inserted += 1
        conn.commit()
        conn.close()
        return inserted
    conn.close()
    return 0


def get_ticket_count(db_path: str = DB_PATH_DEFAULT) -> int:
    """Get total number of tickets in SQLite database."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM tickets")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_all_tickets(filters: Optional[Dict[str, str]] = None, db_path: str = DB_PATH_DEFAULT) -> pd.DataFrame:
    """Fetch all tickets matching optional filters as a pandas DataFrame."""
    conn = get_connection(db_path)
    query = "SELECT * FROM tickets WHERE 1=1"
    params = []

    if filters:
        if filters.get("category") and filters["category"] != "All":
            query += " AND category = ?"
            params.append(filters["category"])
        if filters.get("priority") and filters["priority"] != "All":
            query += " AND priority = ?"
            params.append(filters["priority"])
        if filters.get("status") and filters["status"] != "All":
            query += " AND status = ?"
            params.append(filters["status"])
        if filters.get("department") and filters["department"] != "All":
            query += " AND department = ?"
            params.append(filters["department"])
        if filters.get("search"):
            query += " AND (title LIKE ? OR description LIKE ? OR ticket_id LIKE ? OR employee_name LIKE ?)"
            search_pattern = f"%{filters['search']}%"
            params.extend([search_pattern, search_pattern, search_pattern, search_pattern])

    query += " ORDER BY id DESC"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def get_ticket_by_id(ticket_id: str, db_path: str = DB_PATH_DEFAULT) -> Optional[Dict[str, Any]]:
    """Retrieve a single ticket by ticket_id."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def create_ticket(ticket_dict: Dict[str, Any], db_path: str = DB_PATH_DEFAULT) -> bool:
    """Insert a new ticket using parameterized SQL query."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO tickets (
            ticket_id, employee_name, employee_email, department, title, description,
            category, priority, sentiment, status, assigned_team, assigned_employee,
            created_at, sla_deadline, resolved_at, resolution_notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticket_dict["ticket_id"],
            ticket_dict["employee_name"],
            ticket_dict["employee_email"],
            ticket_dict["department"],
            ticket_dict["title"],
            ticket_dict["description"],
            ticket_dict.get("category", "Other"),
            ticket_dict.get("priority", "Medium"),
            ticket_dict.get("sentiment", "Neutral"),
            ticket_dict.get("status", "Open"),
            ticket_dict.get("assigned_team", "IT Support"),
            ticket_dict.get("assigned_employee", "Unassigned"),
            ticket_dict["created_at"],
            ticket_dict["sla_deadline"],
            ticket_dict.get("resolved_at"),
            ticket_dict.get("resolution_notes"),
        ))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error creating ticket: {e}")
        conn.close()
        return False


def save_ticket_analysis(analysis_dict: Dict[str, Any], db_path: str = DB_PATH_DEFAULT) -> bool:
    """Save or update AI/ML analysis record for a ticket."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT OR REPLACE INTO ticket_analysis (
            ticket_id, predicted_category, confidence_score, detected_priority,
            priority_reason, detected_sentiment, sentiment_score, similar_ticket_ids,
            suggested_resolution, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            analysis_dict["ticket_id"],
            analysis_dict["predicted_category"],
            analysis_dict.get("confidence_score", 1.0),
            analysis_dict["detected_priority"],
            analysis_dict["priority_reason"],
            analysis_dict["detected_sentiment"],
            analysis_dict.get("sentiment_score", 0.0),
            analysis_dict.get("similar_ticket_ids", ""),
            analysis_dict.get("suggested_resolution", ""),
            analysis_dict.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error saving ticket analysis: {e}")
        conn.close()
        return False


def get_ticket_analysis(ticket_id: str, db_path: str = DB_PATH_DEFAULT) -> Optional[Dict[str, Any]]:
    """Fetch analysis result for a ticket."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ticket_analysis WHERE ticket_id = ?", (ticket_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def update_ticket_status(
    ticket_id: str,
    status: str,
    assigned_team: str,
    assigned_employee: str,
    resolution_notes: str,
    db_path: str = DB_PATH_DEFAULT
) -> bool:
    """Update status, assignment, and resolution notes for a ticket."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    resolved_at = None
    if status in ("Resolved", "Closed"):
        resolved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    UPDATE tickets
    SET status = ?, assigned_team = ?, assigned_employee = ?, resolution_notes = ?,
        resolved_at = CASE WHEN ? IS NOT NULL THEN ? ELSE resolved_at END
    WHERE ticket_id = ?
    """, (status, assigned_team, assigned_employee, resolution_notes, resolved_at, resolved_at, ticket_id))

    conn.commit()
    conn.close()
    return True


def get_dashboard_metrics(db_path: str = DB_PATH_DEFAULT) -> Dict[str, Any]:
    """Calculate REAL summary metrics from SQLite database without fake numbers."""
    conn = get_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tickets")
    total_tickets = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status = 'Open'")
    open_tickets = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status = 'In Progress'")
    in_progress_tickets = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status IN ('Resolved', 'Closed')")
    resolved_tickets = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE priority IN ('High', 'Critical')")
    high_critical_tickets = cursor.fetchone()[0]

    conn.close()

    return {
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress_tickets": in_progress_tickets,
        "resolved_tickets": resolved_tickets,
        "high_critical_tickets": high_critical_tickets,
    }


def get_knowledge_base(db_path: str = DB_PATH_DEFAULT) -> List[Dict[str, Any]]:
    """Retrieve all knowledge base articles."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM knowledge_base ORDER BY category, title")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_knowledge_base_for_category(category: str, db_path: str = DB_PATH_DEFAULT) -> List[Dict[str, Any]]:
    """Retrieve knowledge base articles for a given category."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM knowledge_base WHERE category = ? OR category = 'Other'", (category,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def import_tickets_from_csv(file_obj, db_path: str = DB_PATH_DEFAULT) -> Tuple[int, int, List[str]]:
    """
    Import historical tickets from CSV with validation and duplicate detection.
    Returns: (imported_count, skipped_count, error_messages)
    """
    errors = []
    imported = 0
    skipped = 0

    try:
        df = pd.read_csv(file_obj).fillna("")
    except Exception as e:
        return 0, 0, [f"Failed to parse CSV file: {str(e)}"]

    required_cols = {"title", "description"}
    if not required_cols.issubset(set(df.columns)):
        missing = required_cols - set(df.columns)
        return 0, 0, [f"Missing required CSV columns: {', '.join(missing)}"]

    conn = get_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tickets")
    last_id = cursor.fetchone()[0]

    for idx, row in df.iterrows():
        title = str(row.get("title", "")).strip()
        description = str(row.get("description", "")).strip()

        if not title or not description:
            skipped += 1
            errors.append(f"Row {idx+1}: Missing title or description.")
            continue

        # Check for existing duplicate title/description
        cursor.execute("SELECT COUNT(*) FROM tickets WHERE title = ? AND description = ?", (title, description))
        if cursor.fetchone()[0] > 0:
            skipped += 1
            continue

        last_id += 1
        t_id = f"TKT-{datetime.now().year}-{last_id:04d}"

        employee_name = str(row.get("employee_name", "CSV User")).strip() or "CSV User"
        employee_email = str(row.get("employee_email", "import@company.corp")).strip() or "import@company.corp"
        department = str(row.get("department", "Operations")).strip() or "Operations"
        category = str(row.get("category", "Other")).strip() or "Other"
        priority = str(row.get("priority", "Medium")).strip() or "Medium"
        status = str(row.get("status", "Open")).strip() or "Open"
        created_at = str(row.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))).strip()

        cursor.execute("""
        INSERT INTO tickets (
            ticket_id, employee_name, employee_email, department, title, description,
            category, priority, sentiment, status, assigned_team, assigned_employee,
            created_at, sla_deadline
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            t_id, employee_name, employee_email, department, title, description,
            category, priority, "Neutral", status, "IT Support", "Unassigned",
            created_at, created_at
        ))
        imported += 1

    conn.commit()
    conn.close()
    return imported, skipped, errors


def reset_database(db_path: str = DB_PATH_DEFAULT):
    """Drop tables and re-initialize with fresh schema and sample data."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS tickets")
    cursor.execute("DROP TABLE IF EXISTS ticket_analysis")
    cursor.execute("DROP TABLE IF EXISTS knowledge_base")
    cursor.execute("DROP TABLE IF EXISTS sla_records")
    conn.commit()
    conn.close()
    init_db(db_path)
    seed_sample_tickets(db_path)
