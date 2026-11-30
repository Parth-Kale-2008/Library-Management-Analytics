"""
Analytics & Reports View - Library Management Analytics System.
Clean interactive Plotly visualizations in cool-warm palette: Muted Teal, Terracotta, Dusty Blue, Soft Sage.
Structured into 6 beginner-friendly analytical sections (A through F) with 1-line explanations,
underlying data view toggles, sequential row numbering (S.No.), and SQL traceability.
Completely emoji-free.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import database
from utils.ui_components import (
    render_header,
    render_sql_traceability,
    get_plotly_layout,
    PLOTLY_COLOR_SCALE,
    add_serial_number
)
from utils.sql_queries import (
    VIEW_MOST_BORROWED_BOOKS,
    VIEW_OVERDUE_BOOKS,
    VIEW_MONTHLY_BORROWING,
    VIEW_CATEGORY_BORROWING,
    VIEW_MEMBER_BORROWING,
    VIEW_RETURN_STATUS
)


def show():
    render_header(
        title="Circulation Analytics",
        subtitle="Visual borrowing trends, collection usage, patron activity, and return compliance metrics."
    )

    # ---------------------------------------------------------
    # Global Filter Controls
    # ---------------------------------------------------------
    col_f1, col_f2, col_f3 = st.columns([1.2, 1.2, 0.8])
    with col_f1:
        years_df = database.query_df("SELECT DISTINCT strftime('%Y', issue_date) AS yr FROM Transactions WHERE issue_date IS NOT NULL ORDER BY yr DESC")
        available_years = ["All Years"] + [str(row["yr"]) for _, row in years_df.iterrows() if row["yr"]] if not years_df.empty else ["All Years"]
        selected_year = st.selectbox("Transaction Year Filter", options=available_years, index=0)

    with col_f2:
        cats_df = database.query_df("SELECT DISTINCT category FROM Books ORDER BY category ASC")
        available_cats = ["All Categories"] + [row["category"] for _, row in cats_df.iterrows() if row["category"]] if not cats_df.empty else ["All Categories"]
        selected_cat = st.selectbox("Book Category Filter", options=available_cats, index=0)

    with col_f3:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("Refresh Analytics", key="btn_ref_analytics", use_container_width=True):
            st.toast("Analytics synchronized with database.")
            st.rerun()

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    # =========================================================
    # SECTION A: MOST BORROWED BOOKS (Top 10 Horizontal Bar Chart)
    # =========================================================
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.15rem; margin-bottom: 0.3rem;">
            A. Most Borrowed Books
        </div>
    """, unsafe_allow_html=True)

    cat_clause = ""
    params_a = []
    if selected_cat != "All Categories":
        cat_clause = "WHERE category = ?"
        params_a.append(selected_cat)

    sql_a = f"""
        SELECT title, author, category, total_copies, available_copies, borrow_count 
        FROM v_most_borrowed_books 
        {cat_clause}
        ORDER BY borrow_count DESC 
        LIMIT 10
    """
    df_top_books = database.query_df(sql_a, tuple(params_a) if params_a else None)

    if not df_top_books.empty:
        fig_top = px.bar(
            df_top_books,
            x="borrow_count",
            y="title",
            orientation="h",
            text="borrow_count",
            color_discrete_sequence=["#477F7A"],
            labels={"borrow_count": "Borrow Count", "title": "Book Title"}
        )
        top_layout = get_plotly_layout(height=340)
        top_layout["yaxis"]["autorange"] = "reversed"
        fig_top.update_layout(top_layout)
        fig_top.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(fig_top, use_container_width=True)
    else:
        st.info("No borrowing records available for the selected category.")

    st.caption("**Explanation:** Displays the top 10 most frequently borrowed library books to identify reading popularity and demand.")

    with st.expander("View Underlying Data Table (Most Borrowed Books)", expanded=False):
        if not df_top_books.empty:
            df_a_numbered = add_serial_number(df_top_books)
            st.dataframe(df_a_numbered, use_container_width=True, hide_index=True)
        else:
            st.caption("No records.")

    render_sql_traceability("Most Borrowed Books View (v_most_borrowed_books)", VIEW_MOST_BORROWED_BOOKS, "Aggregates total borrow cycles per book title.")

    st.markdown("<div style='height: 1.6rem;'></div>", unsafe_allow_html=True)

    # =========================================================
    # SECTION B: MONTHLY BORROWING TRENDS (Line Chart)
    # =========================================================
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.15rem; margin-bottom: 0.3rem;">
            B. Monthly Borrowing Trends
        </div>
    """, unsafe_allow_html=True)

    year_clause = ""
    params_b = []
    if selected_year != "All Years":
        year_clause = "WHERE issue_year = ?"
        params_b.append(selected_year)

    sql_b = f"""
        SELECT month_year, issue_year, issue_month, total_borrows, unique_books_borrowed, active_borrowers 
        FROM v_monthly_borrowing 
        {year_clause}
        ORDER BY month_year ASC
    """
    df_monthly = database.query_df(sql_b, tuple(params_b) if params_b else None)

    if not df_monthly.empty:
        fig_monthly = go.Figure()
        fig_monthly.add_trace(go.Scatter(
            x=df_monthly["month_year"],
            y=df_monthly["total_borrows"],
            mode="lines+markers",
            line=dict(color="#6689A5", width=3, shape="spline"),
            marker=dict(size=8, color="#292D2C", line=dict(color="#FFFFFF", width=1.5)),
            name="Total Loans Issued"
        ))
        fig_monthly.update_layout(get_plotly_layout(height=300))
        st.plotly_chart(fig_monthly, use_container_width=True)
    else:
        st.info("No borrowing trend data available for the selected filter.")

    st.caption("**Explanation:** Tracks month-over-month book borrowing volume to monitor circulation growth, semester peaks, and quiet exam periods.")

    with st.expander("View Underlying Data Table (Monthly Trends)", expanded=False):
        if not df_monthly.empty:
            df_b_numbered = add_serial_number(df_monthly)
            st.dataframe(df_b_numbered, use_container_width=True, hide_index=True)
        else:
            st.caption("No records.")

    render_sql_traceability("Monthly Borrowing View (v_monthly_borrowing)", VIEW_MONTHLY_BORROWING, "Groups borrowing transactions by Year-Month string.")

    st.markdown("<div style='height: 1.6rem;'></div>", unsafe_allow_html=True)

    # =========================================================
    # SECTION C: CATEGORY-WISE USAGE (Donut Chart)
    # =========================================================
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.15rem; margin-bottom: 0.3rem;">
            C. Category-Wise Usage
        </div>
    """, unsafe_allow_html=True)

    df_cat = database.query_df("SELECT category, total_borrows, distinct_books_circulated FROM v_category_borrowing ORDER BY total_borrows DESC")

    if not df_cat.empty:
        col_c1, col_c2 = st.columns([1.5, 1])
        with col_c1:
            fig_donut = px.pie(
                df_cat,
                values="total_borrows",
                names="category",
                hole=0.55,
                color_discrete_sequence=PLOTLY_COLOR_SCALE
            )
            donut_layout = get_plotly_layout(height=300)
            fig_donut.update_layout(donut_layout)
            fig_donut.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(fig_donut, use_container_width=True)

        with col_c2:
            total_cat_borrows = df_cat["total_borrows"].sum()
            top_cat = df_cat.iloc[0]["category"] if len(df_cat) > 0 else "N/A"
            top_cat_count = df_cat.iloc[0]["total_borrows"] if len(df_cat) > 0 else 0

            st.markdown(f"""
                <div style="background: #FFFFFF; border: 1px solid #E2D9CC; border-radius: 12px; padding: 1.2rem; margin-top: 1rem; box-shadow: 0 2px 8px rgba(41, 45, 44, 0.03);">
                    <div style="font-size: 0.8rem; text-transform: uppercase; color: #77736D; font-weight: 600;">Total Category Circulations</div>
                    <div style="font-size: 2rem; font-weight: 800; color: #477F7A; margin: 0.2rem 0;">{total_cat_borrows:,}</div>
                    <div style="font-size: 0.88rem; color: #292D2C;">
                        • Leading Department: <b>{top_cat}</b> ({top_cat_count} borrows)<br>
                        • Total Active Categories: <b>{len(df_cat)}</b>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No category borrowing data found.")

    st.caption("**Explanation:** Shows the proportion of total book loans across academic subjects and genre categories to guide collection procurement.")

    with st.expander("View Underlying Data Table (Category Usage)", expanded=False):
        if not df_cat.empty:
            df_c_numbered = add_serial_number(df_cat)
            st.dataframe(df_c_numbered, use_container_width=True, hide_index=True)
        else:
            st.caption("No records.")

    render_sql_traceability("Category Borrowing View (v_category_borrowing)", VIEW_CATEGORY_BORROWING, "Aggregates total borrow transactions per subject area.")

    st.markdown("<div style='height: 1.6rem;'></div>", unsafe_allow_html=True)

    # =========================================================
    # SECTION D: OVERDUE BOOKS (Simple Table with Sequential S.No.)
    # =========================================================
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.15rem; margin-bottom: 0.3rem;">
            D. Overdue Books
        </div>
    """, unsafe_allow_html=True)

    df_overdue = database.query_df("""
        SELECT 
            member_name AS 'Patron Name',
            book_title AS 'Book Title',
            book_category AS 'Category',
            due_date AS 'Due Date',
            overdue_days AS 'Days Overdue',
            member_dept AS 'Department',
            member_email AS 'Email'
        FROM v_overdue_books 
        ORDER BY overdue_days DESC
    """)

    if not df_overdue.empty:
        df_d_numbered = add_serial_number(df_overdue)
        st.dataframe(
            df_d_numbered,
            use_container_width=True,
            hide_index=True,
            column_config={
                "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                "Patron Name": st.column_config.TextColumn("Patron Name", width="medium"),
                "Book Title": st.column_config.TextColumn("Book Title", width="large"),
                "Due Date": st.column_config.DateColumn("Due Date", width="small"),
                "Days Overdue": st.column_config.NumberColumn("Days Overdue", format="%d days", width="small"),
                "Department": st.column_config.TextColumn("Department", width="medium"),
                "Email": st.column_config.TextColumn("Email", width="medium"),
            }
        )

        col_d_csv, _ = st.columns([1.5, 4])
        with col_d_csv:
            csv_d = df_d_numbered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Export Overdue Report CSV",
                data=csv_d,
                file_name="overdue_books_analytics.csv",
                mime="text/csv",
                use_container_width=True
            )
    else:
        st.success("Zero overdue books. All currently issued volumes are within their scheduled loan window.")

    st.caption("**Explanation:** Lists all currently unreturned books past their scheduled 14-day due date with student name, book name, and exact days overdue.")

    render_sql_traceability("Overdue Books View (v_overdue_books)", VIEW_OVERDUE_BOOKS, "Calculates overdue days when return_date IS NULL and current date exceeds due_date.")

    st.markdown("<div style='height: 1.6rem;'></div>", unsafe_allow_html=True)

    # =========================================================
    # SECTION E: MOST ACTIVE MEMBERS (Bar Chart)
    # =========================================================
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.15rem; margin-bottom: 0.3rem;">
            E. Most Active Members
        </div>
    """, unsafe_allow_html=True)

    df_active_members = database.query_df("""
        SELECT full_name, department, total_borrows, currently_borrowed, overdue_count 
        FROM v_member_borrowing 
        ORDER BY total_borrows DESC 
        LIMIT 10
    """)

    if not df_active_members.empty:
        fig_members = px.bar(
            df_active_members,
            x="total_borrows",
            y="full_name",
            orientation="h",
            text="total_borrows",
            color_discrete_sequence=["#C47C60"],
            labels={"total_borrows": "Lifetime Loans", "full_name": "Patron Name"}
        )
        mem_layout = get_plotly_layout(height=320)
        mem_layout["yaxis"]["autorange"] = "reversed"
        fig_members.update_layout(mem_layout)
        fig_members.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(fig_members, use_container_width=True)
    else:
        st.info("No member activity data available.")

    st.caption("**Explanation:** Highlights the top 10 most active library patrons ranked by lifetime book borrowing volume across departments.")

    with st.expander("View Underlying Data Table (Most Active Members)", expanded=False):
        if not df_active_members.empty:
            df_e_numbered = add_serial_number(df_active_members)
            st.dataframe(df_e_numbered, use_container_width=True, hide_index=True)
        else:
            st.caption("No records.")

    render_sql_traceability("Member Borrowing View (v_member_borrowing)", VIEW_MEMBER_BORROWING, "Aggregates lifetime loan counts and currently borrowed books per patron.")

    st.markdown("<div style='height: 1.6rem;'></div>", unsafe_allow_html=True)

    # =========================================================
    # SECTION F: RETURN ANALYSIS (Punctuality & Circulation State)
    # =========================================================
    st.markdown("""
        <div style="font-weight: 700; color: #292D2C; font-size: 1.15rem; margin-bottom: 0.3rem;">
            F. Return Analysis
        </div>
    """, unsafe_allow_html=True)

    df_returns = database.query_df("SELECT circulation_status, COUNT(*) AS count FROM v_return_status GROUP BY circulation_status")

    if not df_returns.empty:
        col_f_chart, col_f_metrics = st.columns([1.5, 1])

        with col_f_chart:
            fig_ret = px.bar(
                df_returns,
                x="circulation_status",
                y="count",
                text="count",
                color="circulation_status",
                color_discrete_map={
                    "Returned On-Time": "#A3B7A3",
                    "Returned Late": "#B87355",
                    "Currently Borrowed": "#477F7A",
                    "Overdue": "#BA3C2A"
                },
                labels={"circulation_status": "Status", "count": "Transactions"}
            )
            ret_layout = get_plotly_layout(height=280)
            ret_layout["showlegend"] = False
            fig_ret.update_layout(ret_layout)
            fig_ret.update_traces(textposition="outside", cliponaxis=False)
            st.plotly_chart(fig_ret, use_container_width=True)

        with col_f_metrics:
            on_time = int(df_returns[df_returns["circulation_status"] == "Returned On-Time"]["count"].sum()) if "Returned On-Time" in df_returns["circulation_status"].values else 0
            late = int(df_returns[df_returns["circulation_status"] == "Returned Late"]["count"].sum()) if "Returned Late" in df_returns["circulation_status"].values else 0
            active_loans = int(df_returns[df_returns["circulation_status"] == "Currently Borrowed"]["count"].sum()) if "Currently Borrowed" in df_returns["circulation_status"].values else 0
            overdue_cnt = int(df_returns[df_returns["circulation_status"] == "Overdue"]["count"].sum()) if "Overdue" in df_returns["circulation_status"].values else 0
            total_ret = on_time + late
            compliance_rate = round((on_time / total_ret * 100), 1) if total_ret > 0 else 0

            st.markdown(f"""
                <div style="background: #FFFFFF; border: 1px solid #E2D9CC; border-radius: 12px; padding: 1.2rem; box-shadow: 0 2px 8px rgba(41, 45, 44, 0.03);">
                    <div style="font-size: 0.8rem; text-transform: uppercase; color: #77736D; font-weight: 600;">On-Time Return Rate</div>
                    <div style="font-size: 2.1rem; font-weight: 800; color: #477F7A; margin: 0.2rem 0;">{compliance_rate}%</div>
                    <div style="font-size: 0.85rem; color: #292D2C; line-height: 1.7;">
                        • Returned On-Time: <b>{on_time}</b><br>
                        • Returned Late: <b>{late}</b><br>
                        • Active Normal Loans: <b>{active_loans}</b><br>
                        • Active Overdue Loans: <b>{overdue_cnt}</b>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No transaction circulation status records found.")

    st.caption("**Explanation:** Compares returned books (on-time vs. late) against currently borrowed and overdue items to evaluate patron compliance.")

    with st.expander("View Underlying Data Table (Return Analysis)", expanded=False):
        if not df_returns.empty:
            df_f_numbered = add_serial_number(df_returns)
            st.dataframe(df_f_numbered, use_container_width=True, hide_index=True)
        else:
            st.caption("No records.")

    render_sql_traceability("Circulation Return View (v_return_status)", VIEW_RETURN_STATUS, "Categorizes each transaction as Returned On-Time, Returned Late, Currently Borrowed, or Overdue.")
