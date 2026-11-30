"""
Dashboard View - Library Management Analytics System.
Clean, modern SaaS dashboard with 6 KPI cards in cool-warm palette,
functional Lucide-style Quick Operations cards, dynamic charts, and sequential row numbering.
Completely emoji-free.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import database
from utils.ui_components import (
    render_header,
    render_kpi_card,
    get_plotly_layout,
    PLOTLY_COLOR_SCALE,
    add_serial_number,
    get_svg_icon
)
from utils.sample_data import seed_demo_data


def show():
    render_header(
        title="Library Overview",
        subtitle="Analyze library circulation, monitor borrowing activities, and make data-driven decisions."
    )

    # Dynamic KPIs calculated directly from SQLite database
    kpis = database.get_kpis()

    # ---------------------------------------------------------
    # 6 Dynamic KPI Cards (Cool-Warm Palette, Outline SVG Icons)
    # ---------------------------------------------------------
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    render_kpi_card(
        c1,
        title="Total Books",
        value=kpis["total_book_titles"],
        subtitle=f"{kpis['total_physical_copies']} physical copies",
        icon_name="book",
        theme_role="teal"
    )
    render_kpi_card(
        c2,
        title="Registered Members",
        value=kpis["total_members"],
        subtitle=f"{kpis['active_members']} active patrons",
        icon_name="users",
        theme_role="terracotta"
    )
    render_kpi_card(
        c3,
        title="Total Books Issued",
        value=kpis["total_issued"],
        subtitle="All-time circulation cycles",
        icon_name="clipboard",
        theme_role="blue"
    )
    render_kpi_card(
        c4,
        title="Currently Borrowed",
        value=kpis["currently_borrowed"],
        subtitle="Active loans in circulation",
        icon_name="tag",
        theme_role="slate"
    )
    render_kpi_card(
        c5,
        title="Overdue Books",
        value=kpis["overdue_books"],
        subtitle="Books Past Their Due Date",
        icon_name="alert",
        theme_role="copper"
    )
    render_kpi_card(
        c6,
        title="Total Books Returned",
        value=kpis["total_returned"],
        subtitle="Completed check-ins",
        icon_name="check",
        theme_role="sage"
    )

    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # Quick Operations & Navigation Shortcuts (Professional Cards)
    # ---------------------------------------------------------
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.6rem;">
            Quick Operations
        </div>
    """, unsafe_allow_html=True)

    col_q1, col_q2, col_q3, col_q4, col_q5, col_q6 = st.columns(6)

    with col_q1:
        icon_book = get_svg_icon("book", size=18, color="#477F7A")
        st.markdown(f"""
            <div class="quick-op-card">
                <div>
                    <div class="quick-op-header">
                        <div style="background: rgba(71, 127, 122, 0.12); padding: 6px; border-radius: 8px; display: inline-flex;">
                            {icon_book}
                        </div>
                        <div class="quick-op-title">Add Book</div>
                    </div>
                    <div class="quick-op-desc">Register new title into catalog inventory.</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Add Book", key="btn_dash_add_book", use_container_width=True):
            st.session_state["nav_selection"] = "Books"
            st.session_state["books_target_tab"] = "Add Book"
            st.rerun()

    with col_q2:
        icon_user = get_svg_icon("user-plus", size=18, color="#C47C60")
        st.markdown(f"""
            <div class="quick-op-card">
                <div>
                    <div class="quick-op-header">
                        <div style="background: rgba(196, 124, 96, 0.14); padding: 6px; border-radius: 8px; display: inline-flex;">
                            {icon_user}
                        </div>
                        <div class="quick-op-title">Add Member</div>
                    </div>
                    <div class="quick-op-desc">Enrol new student or faculty patron.</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Register", key="btn_dash_add_mem", use_container_width=True):
            st.session_state["nav_selection"] = "Members"
            st.session_state["members_target_tab"] = "Register Member"
            st.rerun()

    with col_q3:
        icon_plus = get_svg_icon("plus", size=18, color="#477F7A")
        st.markdown(f"""
            <div class="quick-op-card">
                <div>
                    <div class="quick-op-header">
                        <div style="background: rgba(71, 127, 122, 0.12); padding: 6px; border-radius: 8px; display: inline-flex;">
                            {icon_plus}
                        </div>
                        <div class="quick-op-title">Issue Book</div>
                    </div>
                    <div class="quick-op-desc">Check out copy with auto 14-day schedule.</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Issue Loan", key="btn_dash_issue", use_container_width=True):
            st.session_state["nav_selection"] = "Transactions"
            st.session_state["transactions_target_tab"] = "Issue Book"
            st.rerun()

    with col_q4:
        icon_ret = get_svg_icon("arrow-down-left", size=18, color="#C47C60")
        st.markdown(f"""
            <div class="quick-op-card">
                <div>
                    <div class="quick-op-header">
                        <div style="background: rgba(196, 124, 96, 0.14); padding: 6px; border-radius: 8px; display: inline-flex;">
                            {icon_ret}
                        </div>
                        <div class="quick-op-title">Return Book</div>
                    </div>
                    <div class="quick-op-desc">Check in borrowed volume and restore copy.</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Check In", key="btn_dash_return", use_container_width=True):
            st.session_state["nav_selection"] = "Transactions"
            st.session_state["transactions_target_tab"] = "Return Book"
            st.rerun()

    with col_q5:
        icon_chart = get_svg_icon("chart", size=18, color="#6689A5")
        st.markdown(f"""
            <div class="quick-op-card">
                <div>
                    <div class="quick-op-header">
                        <div style="background: rgba(102, 137, 165, 0.14); padding: 6px; border-radius: 8px; display: inline-flex;">
                            {icon_chart}
                        </div>
                        <div class="quick-op-title">Analytics</div>
                    </div>
                    <div class="quick-op-desc">Examine borrowing trends and patterns.</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("View Analytics", key="btn_dash_analytics", use_container_width=True):
            st.session_state["nav_selection"] = "Analytics"
            st.rerun()

    with col_q6:
        icon_ref = get_svg_icon("refresh", size=18, color="#334155")
        st.markdown(f"""
            <div class="quick-op-card">
                <div>
                    <div class="quick-op-header">
                        <div style="background: rgba(51, 65, 85, 0.10); padding: 6px; border-radius: 8px; display: inline-flex;">
                            {icon_ref}
                        </div>
                        <div class="quick-op-title">Refresh</div>
                    </div>
                    <div class="quick-op-desc">Reload real-time metrics and charts.</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Reload Data", key="btn_dash_refresh", use_container_width=True):
            database.sync_overdue_statuses()
            st.toast("Dashboard data refreshed from database.")
            st.rerun()

    st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)

    # Expandable Database Management Controls
    with st.expander("Database Management & Maintenance", expanded=False):
        c_db1, c_db2, c_db3 = st.columns([1.5, 1.5, 1])
        with c_db1:
            st.caption("Sync overdue transaction statuses against current system date.")
            if st.button("Synchronize Overdue Statuses", key="btn_force_sync", use_container_width=True):
                database.sync_overdue_statuses()
                st.success("Overdue transaction statuses synchronized successfully.")
                st.rerun()
        with c_db2:
            st.caption("Reset library catalog and transaction data to clean sample demo state.")
            confirm_reset = st.checkbox("Confirm database reset", key="chk_confirm_reset_demo")
            if st.button("Reset Demo Database", key="btn_reset_demo", disabled=not confirm_reset, use_container_width=True):
                success, msg = seed_demo_data(reset=True)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        with c_db3:
            st.caption("Clear ETL anomaly rejection log entries.")
            if st.button("Clear ETL Logs", key="btn_clear_etl_dash", use_container_width=True):
                database.clear_etl_logs()
                st.success("ETL rejection logs cleared.")
                st.rerun()

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # GRID ROW 1: Monthly Trends & Category Usage (Cool-Warm Theme)
    # ---------------------------------------------------------
    col_chart_left, col_chart_right = st.columns([1.4, 1.0])

    with col_chart_left:
        st.markdown("""
            <div style="font-weight: 700; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Monthly Borrowing Trends
            </div>
        """, unsafe_allow_html=True)
        df_monthly = database.query_df("SELECT month_year, total_borrows FROM v_monthly_borrowing ORDER BY month_year ASC")
        if not df_monthly.empty:
            fig_trend = go.Figure()
            fig_trend.add_trace(go.Scatter(
                x=df_monthly["month_year"],
                y=df_monthly["total_borrows"],
                mode="lines+markers",
                line=dict(color="#477F7A", width=2.8, shape="spline"),
                marker=dict(size=7, color="#292D2C", line=dict(color="#FFFFFF", width=1.5)),
                name="Loans Issued"
            ))
            fig_trend.update_layout(get_plotly_layout(height=280))
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            st.info("No borrowing trend data available.")

    with col_chart_right:
        st.markdown("""
            <div style="font-weight: 700; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Category Usage
            </div>
        """, unsafe_allow_html=True)
        df_cat = database.query_df("SELECT category, total_borrows FROM v_category_borrowing LIMIT 6")
        if not df_cat.empty:
            fig_donut = px.pie(
                df_cat,
                values="total_borrows",
                names="category",
                hole=0.6,
                color_discrete_sequence=PLOTLY_COLOR_SCALE
            )
            fig_donut.update_layout(get_plotly_layout(height=280))
            fig_donut.update_traces(textposition="inside", textinfo="percent")
            st.plotly_chart(fig_donut, use_container_width=True)
        else:
            st.info("No category data found.")

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # GRID ROW 2: Most Borrowed Books & Overdue Summary
    # ---------------------------------------------------------
    col_row2_left, col_row2_right = st.columns([1.2, 1.2])

    with col_row2_left:
        st.markdown("""
            <div style="font-weight: 700; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Most Borrowed Books
            </div>
        """, unsafe_allow_html=True)
        df_top_books = database.query_df("SELECT title, borrow_count, category FROM v_most_borrowed_books ORDER BY borrow_count DESC LIMIT 6")
        if not df_top_books.empty:
            fig_bar = px.bar(
                df_top_books,
                x="borrow_count",
                y="title",
                orientation="h",
                text="borrow_count",
                labels={"borrow_count": "Loans", "title": "Title"},
                color_discrete_sequence=["#C47C60"]
            )
            bar_layout = get_plotly_layout(height=260)
            bar_layout["yaxis"]["autorange"] = "reversed"
            bar_layout["yaxis"]["showticklabels"] = True
            fig_bar.update_layout(bar_layout)
            fig_bar.update_traces(textposition="outside", cliponaxis=False)
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("No book borrowing records available.")

    with col_row2_right:
        st.markdown("""
            <div style="font-weight: 700; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Overdue Books Summary
            </div>
        """, unsafe_allow_html=True)
        df_overdue = database.query_df("""
            SELECT 
                book_title AS 'Book Title',
                member_name AS 'Patron',
                due_date AS 'Due Date',
                overdue_days AS 'Days Overdue'
            FROM v_overdue_books 
            LIMIT 5
        """)
        if not df_overdue.empty:
            df_overdue_numbered = add_serial_number(df_overdue)
            st.dataframe(
                df_overdue_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "Days Overdue": st.column_config.NumberColumn(
                        "Overdue",
                        format="%d days"
                    )
                }
            )
            st.caption(f"Showing top 5 of **{kpis['overdue_books']}** active overdue records.")
        else:
            st.success("All books are currently returned or within schedule.")

    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # GRID ROW 3: Recent Transactions (With Sequential S.No.)
    # ---------------------------------------------------------
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
            Recent Transactions
        </div>
    """, unsafe_allow_html=True)
    recent_df = database.query_df("""
        SELECT 
            t.issue_id AS 'Issue ID',
            b.title AS 'Book Title',
            m.full_name AS 'Member',
            m.department AS 'Department',
            t.issue_date AS 'Issued',
            t.due_date AS 'Due',
            COALESCE(t.return_date, 'Active') AS 'Return Date',
            t.status AS 'Status'
        FROM Transactions t
        JOIN Books b ON t.book_id = b.book_id
        JOIN Members m ON t.member_id = m.member_id
        ORDER BY t.issue_id DESC
        LIMIT 6;
    """)

    if not recent_df.empty:
        recent_df_numbered = add_serial_number(recent_df)
        st.dataframe(
            recent_df_numbered,
            use_container_width=True,
            hide_index=True,
            column_config={
                "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                "Issue ID": st.column_config.NumberColumn("Issue ID", width="small")
            }
        )
