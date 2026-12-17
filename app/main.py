"""
Streamlit Main Application Entry Point for AI-Powered IT Helpdesk & Automated Incident Management System.
Features 9 enterprise-grade tabs: Dashboard, Create Ticket, Ticket Management, AI Assistant,
Similar Incidents, SLA Monitor, Analytics, Reports, and Settings.
"""

import os
import sys
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Ensure app directory and project root are in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import (
    init_db,
    seed_sample_tickets,
    get_dashboard_metrics,
    get_all_tickets,
    get_ticket_by_id,
    create_ticket,
    save_ticket_analysis,
    get_ticket_analysis,
    update_ticket_status,
    get_knowledge_base_for_category,
    import_tickets_from_csv,
    reset_database,
    get_connection,
    DB_PATH_DEFAULT
)
from app.ticket_classifier import TicketClassifier
from app.priority_engine import determine_priority
from app.sentiment_analyzer import analyze_sentiment
from app.similarity_engine import SimilarityEngine
from app.sla_manager import calculate_sla_deadline, evaluate_sla_status
from app import ai_service
from app.report_generator import generate_pdf_report
from app.utils import (
    generate_ticket_id,
    validate_ticket_input,
    format_timestamp,
    get_priority_color,
    get_status_color,
    get_sla_status_color
)

# Page configuration
st.set_page_config(
    page_title="AI IT Helpdesk & Incident Management",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database on app startup
init_db()
seed_sample_tickets()

# Initialize ML Classifier and Similarity Engine in session state
if "classifier" not in st.session_state:
    st.session_state.classifier = TicketClassifier()
    # Train classifier if dataset exists
    df_tickets = get_all_tickets()
    if not df_tickets.empty and len(df_tickets) >= 10:
        try:
            st.session_state.classifier.train(df_tickets)
        except Exception:
            pass

if "similarity_threshold" not in st.session_state:
    st.session_state.similarity_threshold = 0.70

# Custom Enterprise CSS Styling
st.markdown("""
<style>
    /* Global Styles & Container padding */
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1250px;
    }
    
    /* Card Component Styling */
    .metric-card {
        background-color: #1E293B;
        color: #F8FAFC;
        border-radius: 8px;
        padding: 18px 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        border: 1px solid #334155;
    }
    .metric-card-title {
        font-size: 13px;
        font-weight: 600;
        text-transform: uppercase;
        color: #94A3B8;
        letter-spacing: 0.5px;
    }
    .metric-card-value {
        font-size: 28px;
        font-weight: 700;
        color: #F8FAFC;
        margin-top: 4px;
    }
    
    /* Status Badges */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
        color: white;
        margin-right: 5px;
    }
    .badge-critical { background-color: #EF4444; }
    .badge-high { background-color: #F97316; }
    .badge-medium { background-color: #3B82F6; }
    .badge-low { background-color: #10B981; }
    
    /* Custom Sidebar styling */
    .css-1d3780d {
        background-color: #0F172A;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR NAVIGATION ---
st.sidebar.markdown("<h1 style='margin:0'>🖥️</h1>", unsafe_allow_html=True)
st.sidebar.title("IT Operations Hub")
st.sidebar.caption("Automated Enterprise Incident Management")

navigation = st.sidebar.radio(
    "Navigation Menu",
    [
        "🏠 Dashboard",
        "🎫 Create Ticket",
        "📋 Ticket Management",
        "🤖 AI Incident Assistant",
        "🔎 Similar Incidents",
        "⏱️ SLA Monitor",
        "📊 Analytics",
        "📄 Reports",
        "⚙️ Settings"
    ]
)

st.sidebar.divider()

# Display Gemini Status in Sidebar
if ai_service.is_gemini_available():
    st.sidebar.success("🟢 Gemini AI Enabled")
else:
    st.sidebar.info("🟡 Local Rule/ML Engine (Gemini Key Unset)")

st.sidebar.caption("Version 1.0.0 | Enterprise Edition")


# ==============================================================================
# 1. 🏠 DASHBOARD PAGE
# ==============================================================================
if navigation == "🏠 Dashboard":
    st.title("🏠 Executive IT Helpdesk Dashboard")
    st.caption("Real-time operational summary computed from SQLite database records")

    metrics = get_dashboard_metrics()
    df_all = get_all_tickets()

    # Calculate SLA breaches dynamically
    breached_count = 0
    if not df_all.empty:
        for _, r in df_all.iterrows():
            eval_res = evaluate_sla_status(r["created_at"], r["sla_deadline"], r["status"], r.get("resolved_at"))
            if eval_res["is_breached"] and r["status"] not in ("Resolved", "Closed"):
                breached_count += 1

    # Key Performance Metric Cards
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-card-title">Total Incidents</div>
            <div class="metric-card-value">{metrics['total_tickets']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-card-title">Open Tickets</div>
            <div class="metric-card-value" style="color:#F59E0B;">{metrics['open_tickets']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-card-title">In Progress</div>
            <div class="metric-card-value" style="color:#3B82F6;">{metrics['in_progress_tickets']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-card-title">Resolved</div>
            <div class="metric-card-value" style="color:#10B981;">{metrics['resolved_tickets']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-card-title">High/Critical</div>
            <div class="metric-card-value" style="color:#EF4444;">{metrics['high_critical_tickets']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c6:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-card-title">SLA Breaches</div>
            <div class="metric-card-value" style="color:#DC2626;">{breached_count}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if df_all.empty:
        st.info("ℹ️ No incident tickets found in database. Use '🎫 Create Ticket' or '⚙️ Settings' to insert sample data.")
    else:
        # Plotly Dashboard Charts
        col_left, col_right = st.columns(2)

        with col_left:
            st.subheader("Tickets by Category")
            cat_counts = df_all["category"].value_counts().reset_index()
            cat_counts.columns = ["Category", "Count"]
            fig_cat = px.bar(
                cat_counts,
                x="Category",
                y="Count",
                color="Category",
                text="Count",
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            fig_cat.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=320, showlegend=False)
            st.plotly_chart(fig_cat, use_container_width=True)

        with col_right:
            st.subheader("Tickets by Priority")
            prio_counts = df_all["priority"].value_counts().reset_index()
            prio_counts.columns = ["Priority", "Count"]
            color_map = {"Critical": "#EF4444", "High": "#F97316", "Medium": "#3B82F6", "Low": "#10B981"}
            fig_prio = px.pie(
                prio_counts,
                names="Priority",
                values="Count",
                color="Priority",
                color_discrete_map=color_map,
                hole=0.4
            )
            fig_prio.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=320)
            st.plotly_chart(fig_prio, use_container_width=True)

        col_trend, col_status = st.columns([2, 1])

        with col_trend:
            st.subheader("Ticket Volume Trend")
            df_all["date"] = pd.to_datetime(df_all["created_at"]).dt.date
            trend_df = df_all.groupby("date").size().reset_index(name="Tickets Created")
            fig_trend = px.line(
                trend_df,
                x="date",
                y="Tickets Created",
                markers=True,
                line_shape="spline"
            )
            fig_trend.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=300)
            st.plotly_chart(fig_trend, use_container_width=True)

        with col_status:
            st.subheader("Tickets by Status")
            status_counts = df_all["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            fig_status = px.bar(
                status_counts,
                x="Count",
                y="Status",
                orientation="h",
                color="Status",
                text="Count",
                color_discrete_map={"Open": "#F59E0B", "In Progress": "#3B82F6", "Resolved": "#10B981", "Closed": "#6B7280"}
            )
            fig_status.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=300, showlegend=False)
            st.plotly_chart(fig_status, use_container_width=True)

        st.subheader("📋 Recent Incidents Log")
        recent_df = df_all[["ticket_id", "title", "category", "priority", "status", "created_at"]].head(10)
        st.dataframe(recent_df, use_container_width=True, hide_index=True)


# ==============================================================================
# 2. 🎫 CREATE TICKET PAGE
# ==============================================================================
elif navigation == "🎫 Create Ticket":
    st.title("🎫 Submit New IT Support Ticket")
    st.caption("Submit an incident request for automated ML classification, SLA assignment, and solution matching.")

    with st.form("create_ticket_form", clear_on_submit=True):
        col_emp1, col_emp2, col_emp3 = st.columns(3)
        with col_emp1:
            emp_name = st.text_input("Employee Name *", placeholder="e.g. Aarav Sharma")
        with col_emp2:
            emp_email = st.text_input("Employee Email *", placeholder="e.g. aarav.sharma@enterprise.corp")
        with col_emp3:
            dept = st.selectbox(
                "Department *",
                ["Engineering", "Finance", "Human Resources", "Marketing", "Sales", "Operations", "DevOps", "Legal", "Product"]
            )

        issue_title = st.text_input("Issue Title *", placeholder="e.g. GlobalProtect VPN drops connection repeatedly")
        issue_desc = st.text_area("Detailed Description *", placeholder="Describe the error messages, steps to reproduce, and impacted work...", height=130)

        submitted = st.form_submit_button("🚀 Submit & Execute AI Pipeline", use_container_width=True)

    if submitted:
        is_valid, err_msg = validate_ticket_input(emp_name, emp_email, issue_title, issue_desc)
        if not is_valid:
            st.error(f"❌ Input Validation Error: {err_msg}")
        else:
            with st.spinner("⚡ Running AI Ticket Analyzer Pipeline..."):
                # 1. Generate Ticket ID
                db_conn = get_connection()
                count = get_dashboard_metrics()["total_tickets"]
                ticket_id = generate_ticket_id(count)

                created_at = format_timestamp()

                # 2. ML Category Classification
                pred_category, confidence = st.session_state.classifier.predict(issue_title, issue_desc)

                # 3. Rule-based Priority Engine
                priority, priority_reason = determine_priority(issue_title, issue_desc, pred_category)

                # 4. Local Sentiment Analysis
                sentiment_label, sentiment_score = analyze_sentiment(issue_title, issue_desc)

                # 5. SLA Deadline Calculation
                sla_deadline, sla_hours = calculate_sla_deadline(created_at, priority)

                # 6. Find Knowledge Base Recommendations
                kb_items = get_knowledge_base_for_category(pred_category)
                kb_solution = kb_items[0]["solution"] if kb_items else "Restart local computer and verify network connection."

                # 7. Find Similar Incidents
                sim_engine = SimilarityEngine(threshold=st.session_state.similarity_threshold)
                similar_tickets = sim_engine.find_similar_tickets(issue_title, issue_desc, top_n=3)
                sim_ids_str = ", ".join([t["ticket_id"] for t in similar_tickets]) if similar_tickets else "None"

                # 8. Save Ticket to SQLite Database
                ticket_dict = {
                    "ticket_id": ticket_id,
                    "employee_name": emp_name.strip(),
                    "employee_email": emp_email.strip(),
                    "department": dept,
                    "title": issue_title.strip(),
                    "description": issue_desc.strip(),
                    "category": pred_category,
                    "priority": priority,
                    "sentiment": sentiment_label,
                    "status": "Open",
                    "assigned_team": "IT Support",
                    "assigned_employee": "Unassigned",
                    "created_at": created_at,
                    "sla_deadline": sla_deadline,
                }
                create_ticket(ticket_dict)

                # 9. Save Analysis Record
                analysis_dict = {
                    "ticket_id": ticket_id,
                    "predicted_category": pred_category,
                    "confidence_score": confidence,
                    "detected_priority": priority,
                    "priority_reason": priority_reason,
                    "detected_sentiment": sentiment_label,
                    "sentiment_score": sentiment_score,
                    "similar_ticket_ids": sim_ids_str,
                    "suggested_resolution": kb_solution,
                    "created_at": created_at,
                }
                save_ticket_analysis(analysis_dict)

            st.success(f"✅ Ticket Created Successfully! Ticket ID: **{ticket_id}**")

            # Display Analysis Summary Cards
            st.subheader("⚡ Automated Incident Analysis Summary")
            a1, a2, a3, a4 = st.columns(4)
            with a1:
                st.metric("Predicted Category", pred_category, f"{confidence*100:.1f}% Confidence")
            with a2:
                st.metric("Detected Priority", priority, delta_color="inverse")
            with a3:
                st.metric("Detected Sentiment", sentiment_label, f"Polarity: {sentiment_score:.2f}")
            with a4:
                st.metric("SLA Resolution Target", f"{sla_hours} Hours", f"Due: {sla_deadline[11:16]}")

            st.info(f"💡 **Why this priority was assigned**: {priority_reason}")

            if similar_tickets:
                st.subheader("🔎 Similar Historical Incidents Detected")
                for st_item in similar_tickets:
                    st.markdown(f"- **{st_item['ticket_id']}** ({st_item['similarity_pct']}% Match): *{st_item['title']}* — **Resolution**: {st_item['resolution_notes']}")


# ==============================================================================
# 3. 📋 TICKET MANAGEMENT PAGE
# ==============================================================================
elif navigation == "📋 Ticket Management":
    st.title("📋 IT Support Ticket Management Grid")
    st.caption("Search, filter, assign, and update ticket resolution status.")

    df_all = get_all_tickets()

    if df_all.empty:
        st.info("No tickets found to manage.")
    else:
        # Filters Section
        col_f1, col_f2, col_f3, col_f4 = st.columns(4)
        with col_f1:
            cats = ["All"] + sorted(list(df_all["category"].unique()))
            sel_cat = st.selectbox("Filter Category", cats)
        with col_f2:
            prios = ["All"] + ["Critical", "High", "Medium", "Low"]
            sel_prio = st.selectbox("Filter Priority", prios)
        with col_f3:
            stats = ["All"] + ["Open", "In Progress", "Resolved", "Closed"]
            sel_stat = st.selectbox("Filter Status", stats)
        with col_f4:
            search_query = st.text_input("🔍 Search Keyword", placeholder="ID, Title, or Name...")

        filtered_df = get_all_tickets(filters={
            "category": sel_cat,
            "priority": sel_prio,
            "status": sel_stat,
            "search": search_query
        })

        st.markdown(f"Displaying **{len(filtered_df)}** matching incidents")
        st.dataframe(
            filtered_df[["ticket_id", "title", "employee_name", "department", "category", "priority", "status", "assigned_team", "created_at"]],
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("🛠️ Incident Action & Resolution Logger")

        ticket_ids = list(filtered_df["ticket_id"].unique()) if not filtered_df.empty else list(df_all["ticket_id"].unique())
        selected_tid = st.selectbox("Select Ticket ID to View & Update", ticket_ids)

        if selected_tid:
            ticket = get_ticket_by_id(selected_tid)
            analysis = get_ticket_analysis(selected_tid)

            if ticket:
                t_col1, t_col2 = st.columns([2, 1])
                with t_col1:
                    st.markdown(f"### Ticket: {ticket['ticket_id']} — {ticket['title']}")
                    st.markdown(f"**Submitted by:** {ticket['employee_name']} ({ticket['employee_email']}) | **Dept:** {ticket['department']}")
                    st.markdown(f"**Description:** {ticket['description']}")
                    if analysis:
                        st.markdown(f"**Priority Reason:** *{analysis['priority_reason']}*")
                with t_col2:
                    st.markdown(f"**Category:** `{ticket['category']}`")
                    st.markdown(f"**Priority:** `{ticket['priority']}`")
                    st.markdown(f"**Current Status:** `{ticket['status']}`")
                    st.markdown(f"**Created At:** `{ticket['created_at']}`")
                    st.markdown(f"**SLA Deadline:** `{ticket['sla_deadline']}`")

                st.divider()

                with st.form("update_ticket_form"):
                    st.subheader("Update Ticket Details")
                    col_u1, col_u2, col_u3 = st.columns(3)
                    with col_u1:
                        new_status = st.selectbox("Status", ["Open", "In Progress", "Resolved", "Closed"], index=["Open", "In Progress", "Resolved", "Closed"].index(ticket["status"]))
                    with col_u2:
                        teams = ["IT Support", "Network Operations", "Identity & Access", "Hardware Support", "Database Admin", "Enterprise Apps", "InfoSec Team", "DevOps Support"]
                        curr_team_idx = teams.index(ticket["assigned_team"]) if ticket["assigned_team"] in teams else 0
                        new_team = st.selectbox("Assigned Team", teams, index=curr_team_idx)
                    with col_u3:
                        new_emp = st.text_input("Assigned Engineer", value=ticket["assigned_employee"] or "Unassigned")

                    res_notes = st.text_area("Resolution Notes / Technical Root Cause", value=ticket["resolution_notes"] or "", height=100)

                    btn_update = st.form_submit_button("💾 Save Ticket Update", use_container_width=True)

                if btn_update:
                    update_ticket_status(selected_tid, new_status, new_team, new_emp, res_notes)
                    st.success(f"✅ Ticket {selected_tid} updated successfully!")
                    st.rerun()


# ==============================================================================
# 4. 🤖 AI INCIDENT ASSISTANT PAGE
# ==============================================================================
elif navigation == "🤖 AI Incident Assistant":
    st.title("🤖 AI Incident Assistant (Google Gemini Powered)")
    st.caption("Generate AI summaries, explanations, employee email responses, and troubleshooting guides.")

    df_all = get_all_tickets()
    if df_all.empty:
        st.info("No tickets available for AI Assistant.")
    else:
        selected_tid = st.selectbox("Select Target Ticket for AI Analysis", list(df_all["ticket_id"]))
        ticket = get_ticket_by_id(selected_tid)
        analysis = get_ticket_analysis(selected_tid)

        if ticket:
            st.markdown(f"### Incident: {ticket['ticket_id']} — {ticket['title']}")
            st.write(f"**Employee:** {ticket['employee_name']} | **Category:** {ticket['category']} | **Priority:** {ticket['priority']}")
            st.info(f"**Issue Details:** {ticket['description']}")

            st.divider()
            st.subheader("⚡ Execute AI Operations")

            btn_col1, btn_col2, btn_col3, btn_col4 = st.columns(4)

            with btn_col1:
                if st.button("📝 Summarize Incident", use_container_width=True):
                    with st.spinner("Generating AI Summary..."):
                        summary = ai_service.summarize_ticket(ticket['title'], ticket['description'])
                        st.markdown("#### 📝 Executive Summary")
                        st.write(summary)

            with btn_col2:
                if st.button("💡 Explain Classification", use_container_width=True):
                    with st.spinner("Generating Classification Explanation..."):
                        reason = analysis['priority_reason'] if analysis else ""
                        expl = ai_service.explain_classification(ticket['title'], ticket['description'], ticket['category'], ticket['priority'], reason)
                        st.markdown("#### 💡 Classification & Priority Rationale")
                        st.markdown(expl)

            with btn_col3:
                if st.button("📧 Employee Response", use_container_width=True):
                    with st.spinner("Drafting Professional Email..."):
                        kb_sol = analysis['suggested_resolution'] if analysis else ""
                        resp = ai_service.generate_employee_response(
                            ticket['employee_name'], ticket['title'], ticket['description'],
                            ticket['category'], ticket['priority'], kb_sol
                        )
                        st.markdown("#### 📧 Generated Employee Response Email")
                        st.code(resp, language="text")

            with btn_col4:
                if st.button("🛠️ Troubleshooting Steps", use_container_width=True):
                    with st.spinner("Generating Support Checklist..."):
                        steps = ai_service.suggest_troubleshooting_steps(ticket['title'], ticket['description'], ticket['category'])
                        st.markdown("#### 🛠️ Technical Support Checklist")
                        st.markdown(steps)


# ==============================================================================
# 5. 🔎 SIMILAR INCIDENTS PAGE
# ==============================================================================
elif navigation == "🔎 Similar Incidents":
    st.title("🔎 Similar Incident & Duplicate Detection Engine")
    st.caption("Uses TF-IDF Vectorization & Cosine Similarity matching over historical ticket resolution records.")

    st.slider(
        "Similarity Threshold Matching Sensitivity (%)",
        min_value=30,
        max_value=95,
        value=int(st.session_state.similarity_threshold * 100),
        step=5,
        key="sim_slider"
    )
    st.session_state.similarity_threshold = st.session_state.sim_slider / 100.0

    st.divider()

    tab1, tab2 = st.tabs(["Select Existing Ticket", "Test Custom Query"])

    with tab1:
        df_all = get_all_tickets()
        if not df_all.empty:
            sel_tid = st.selectbox("Select Ticket to Find Duplicates", list(df_all["ticket_id"]))
            t_obj = get_ticket_by_id(sel_tid)

            if t_obj and st.button("Search Similar Incidents", key="btn_sim_exist"):
                engine = SimilarityEngine(threshold=st.session_state.similarity_threshold)
                results = engine.find_similar_tickets(t_obj["title"], t_obj["description"], exclude_ticket_id=sel_tid)

                if not results:
                    st.warning("No similar historical tickets found above the current threshold.")
                else:
                    st.success(f"Found **{len(results)}** similar incidents!")
                    for res in results:
                        with st.expander(f"📌 {res['ticket_id']} — {res['title']} ({res['similarity_pct']}% Match)"):
                            st.write(f"**Category:** {res['category']} | **Priority:** {res['priority']} | **Status:** {res['status']}")
                            st.write(f"**Resolution Notes:** {res['resolution_notes']}")

    with tab2:
        q_title = st.text_input("Custom Ticket Title", placeholder="e.g. VPN disconnected when accessing server")
        q_desc = st.text_area("Custom Ticket Description", placeholder="e.g. AnyConnect VPN throws error 412...")

        if st.button("Run Cosine Similarity Search", key="btn_sim_custom"):
            if not q_title or not q_desc:
                st.error("Please enter both title and description.")
            else:
                engine = SimilarityEngine(threshold=st.session_state.similarity_threshold)
                results = engine.find_similar_tickets(q_title, q_desc)
                if not results:
                    st.warning("No similar historical tickets found above threshold.")
                else:
                    st.success(f"Found **{len(results)}** similar incidents!")
                    for res in results:
                        with st.expander(f"📌 {res['ticket_id']} — {res['title']} ({res['similarity_pct']}% Match)"):
                            st.write(f"**Category:** {res['category']} | **Priority:** {res['priority']} | **Status:** {res['status']}")
                            st.write(f"**Resolution Notes:** {res['resolution_notes']}")


# ==============================================================================
# 6. ⏱️ SLA MONITOR PAGE
# ==============================================================================
elif navigation == "⏱️ SLA Monitor":
    st.title("⏱️ Real-Time SLA Monitor & Escalations")
    st.caption("Tracks Service Level Agreement deadlines based on priority standards: Critical (2h), High (4h), Medium (8h), Low (24h).")

    df_all = get_all_tickets()

    if df_all.empty:
        st.info("No tickets to monitor.")
    else:
        sla_rows = []
        crit_cnt = 0
        high_cnt = 0
        due_soon_cnt = 0
        breached_cnt = 0

        for _, r in df_all.iterrows():
            eval_res = evaluate_sla_status(r["created_at"], r["sla_deadline"], r["status"], r.get("resolved_at"))

            if r["priority"] == "Critical" and r["status"] not in ("Resolved", "Closed"):
                crit_cnt += 1
            if r["priority"] == "High" and r["status"] not in ("Resolved", "Closed"):
                high_cnt += 1

            if eval_res["sla_status"] == "Due Soon":
                due_soon_cnt += 1
            elif eval_res["sla_status"] == "Breached":
                breached_cnt += 1

            sla_rows.append({
                "Ticket ID": r["ticket_id"],
                "Title": r["title"],
                "Priority": r["priority"],
                "Status": r["status"],
                "Created At": r["created_at"],
                "SLA Deadline": r["sla_deadline"],
                "Time Remaining": eval_res["time_remaining_str"],
                "SLA Status": eval_res["sla_status"],
                "Escalation Required": "⚠️ YES" if eval_res["is_escalated"] else "NO"
            })

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("Critical Active", crit_cnt)
        with c2:
            st.metric("High Active", high_cnt)
        with c3:
            st.metric("Due Soon (< 1h)", due_soon_cnt)
        with c4:
            st.metric("SLA Breached", breached_cnt, delta_color="inverse")

        st.divider()

        sla_df = pd.DataFrame(sla_rows)

        # Style table view
        st.dataframe(sla_df, use_container_width=True, hide_index=True)


# ==============================================================================
# 7. 📊 ANALYTICS PAGE
# ==============================================================================
elif navigation == "📊 Analytics":
    st.title("📊 Operational Analytics & Performance Metrics")
    st.caption("In-depth analytics calculated from actual SQLite incident data.")

    df_all = get_all_tickets()

    if df_all.empty:
        st.info("No tickets available for analytics.")
    else:
        st.subheader("Category & Department Breakdown")
        a_col1, a_col2 = st.columns(2)

        with a_col1:
            dept_counts = df_all.groupby(["department", "priority"]).size().reset_index(name="Count")
            fig_dept = px.bar(dept_counts, x="department", y="Count", color="priority", title="Incidents by Department & Priority")
            st.plotly_chart(fig_dept, use_container_width=True)

        with a_col2:
            sent_counts = df_all["sentiment"].value_counts().reset_index()
            sent_counts.columns = ["Sentiment", "Count"]
            fig_sent = px.pie(sent_counts, names="Sentiment", values="Count", title="Employee Sentiment Distribution", color_discrete_sequence=px.colors.qualitative.Set2)
            st.plotly_chart(fig_sent, use_container_width=True)

        st.subheader("Resolution Performance & SLA Compliance")
        b_col1, b_col2 = st.columns(2)

        with b_col1:
            # Resolution time for resolved tickets
            res_df = df_all[df_all["status"].isin(["Resolved", "Closed"]) & df_all["resolved_at"].notnull()].copy()
            if not res_df.empty:
                res_df["created_dt"] = pd.to_datetime(res_df["created_at"])
                res_df["resolved_dt"] = pd.to_datetime(res_df["resolved_at"])
                res_df["resolution_hrs"] = (res_df["resolved_dt"] - res_df["created_dt"]).dt.total_seconds() / 3600.0
                res_df["resolution_hrs"] = res_df["resolution_hrs"].clip(lower=0.1)

                avg_res = res_df.groupby("priority")["resolution_hrs"].mean().reset_index()
                fig_avg = px.bar(avg_res, x="priority", y="resolution_hrs", color="priority", title="Avg Resolution Time (Hours) by Priority", text_auto=".1f")
                st.plotly_chart(fig_avg, use_container_width=True)
            else:
                st.info("No resolved tickets with valid resolution timestamps yet.")

        with b_col2:
            sla_stats = []
            for _, r in df_all.iterrows():
                ev = evaluate_sla_status(r["created_at"], r["sla_deadline"], r["status"], r.get("resolved_at"))
                sla_stats.append(ev["sla_status"])
            s_counts = pd.Series(sla_stats).value_counts().reset_index()
            s_counts.columns = ["SLA Status", "Count"]
            fig_sla = px.bar(s_counts, x="SLA Status", y="Count", color="SLA Status", title="SLA Status Distribution")
            st.plotly_chart(fig_sla, use_container_width=True)


# ==============================================================================
# 8. 📄 REPORTS PAGE
# ==============================================================================
elif navigation == "📄 Reports":
    st.title("📄 Executive Report Generator")
    st.caption("Generate publication-ready PDF reports using ReportLab with summary metrics and incident breakdowns.")

    st.info("Press the button below to compute real-time metrics and compile an executive PDF report.")

    if st.button("📑 Generate ReportLab PDF Report", use_container_width=True):
        with st.spinner("Compiling PDF Report..."):
            pdf_path, pdf_filename = generate_pdf_report()

        st.success(f"✅ Report Generated Successfully: **{pdf_filename}**")

        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()

        st.download_button(
            label="⬇️ Download Executive PDF Report",
            data=pdf_bytes,
            file_name=pdf_filename,
            mime="application/pdf",
            use_container_width=True
        )


# ==============================================================================
# 9. ⚙️ SETTINGS PAGE
# ==============================================================================
elif navigation == "⚙️ Settings":
    st.title("⚙️ System Settings & Data Administration")
    st.caption("Retrain ML models, import historical CSV tickets, configure thresholds, and reset database.")

    st.subheader("🤖 Machine Learning Model Retraining")
    df_all = get_all_tickets()
    st.write(f"Current Training Dataset Size: **{len(df_all)}** records")

    if st.button("🔄 Retrain TF-IDF + Logistic Regression Model", use_container_width=True):
        if len(df_all) < 10:
            st.error("Insufficient ticket records to train ML model (Minimum 10 required).")
        else:
            with st.spinner("Training Classifier Pipeline..."):
                metrics = st.session_state.classifier.train(df_all)
            st.success("✅ ML Model Retrained Successfully!")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Accuracy", f"{metrics['accuracy']*100:.1f}%")
            c2.metric("Precision", f"{metrics['precision']*100:.1f}%")
            c3.metric("Recall", f"{metrics['recall']*100:.1f}%")
            c4.metric("F1 Score", f"{metrics['f1_score']*100:.1f}%")

            st.caption(f"Note: {metrics['note']}")

    st.divider()

    st.subheader("📥 CSV Historical Ticket Import")
    st.write("Upload custom CSV files containing ticket titles and descriptions to populate SQLite database.")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded_file is not None:
        if st.button("Start CSV Import"):
            with st.spinner("Importing and validating tickets..."):
                imp_cnt, skip_cnt, errs = import_tickets_from_csv(uploaded_file)
            st.success(f"Import Complete: **{imp_cnt}** inserted, **{skip_cnt}** skipped/duplicates.")
            if errs:
                st.warning("Import Errors / Warnings:")
                for e in errs[:5]:
                    st.write(f"- {e}")

    st.divider()

    st.subheader("⚠️ Database Reset & Re-Seed")
    st.warning("Resetting will drop all current SQLite tables and reload initial 50 sample tickets.")
    if st.button("🔥 Reset Database & Reload Sample Tickets"):
        reset_database()
        st.success("✅ Database reset successfully! Reloading session...")
        st.rerun()
