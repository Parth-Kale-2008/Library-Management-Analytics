"""
Circulation & Transaction Desk - Library Management Analytics System.
Book issue and return workflows with auto 14-day loan calculation, overdue tracking,
and sequential row numbering (S.No.).
"""

import streamlit as st
import pandas as pd
from datetime import date, timedelta, datetime
import database
from utils.ui_components import render_header, add_serial_number
from config import LOAN_PERIOD_DAYS


def show():
    render_header(
        title="Circulation Desk",
        subtitle="Manage book borrowing, process check-ins, and track overdue volumes."
    )

    tab_options = ["Issue Book", "Return Book", "Active Loans", "Overdue Loans", "Circulation History"]
    target_tab = st.session_state.pop("transactions_target_tab", None)
    if "transactions_active_tab" not in st.session_state:
        st.session_state["transactions_active_tab"] = "Issue Book"
    if target_tab in tab_options:
        st.session_state["transactions_active_tab"] = target_tab

    chosen_tab = st.segmented_control(
        "Circulation Actions",
        options=tab_options,
        default=st.session_state["transactions_active_tab"],
        label_visibility="collapsed",
        key="trans_view_segmented"
    )
    if chosen_tab:
        st.session_state["transactions_active_tab"] = chosen_tab

    active_view = st.session_state["transactions_active_tab"]

    # =========================================================
    # TAB 1: ISSUE BOOK
    # =========================================================
    if active_view == "Issue Book":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("""
            <div style="font-weight: 600; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Issue Book to Registered Patron
            </div>
        """, unsafe_allow_html=True)

        books_avail = database.fetch_all("SELECT book_id, title, author, available_copies, total_copies FROM Books WHERE available_copies > 0 ORDER BY title ASC")
        members_active = database.fetch_all("SELECT member_id, full_name, email, department FROM Members WHERE status = 'Active' ORDER BY full_name ASC")

        if not books_avail:
            st.warning("No copies are currently available in the collection.")
        elif not members_active:
            st.warning("No active patrons registered.")
        else:
            with st.form("issue_book_form"):
                col_i1, col_i2 = st.columns(2)

                with col_i1:
                    book_opts = {f"#{b['book_id']} - {b['title']} ({b['available_copies']} of {b['total_copies']} avail)": b["book_id"] for b in books_avail}
                    selected_book_label = st.selectbox("Select Book *", options=list(book_opts.keys()))
                    chosen_book_id = book_opts[selected_book_label]

                    issue_d = st.date_input("Issue Date *", value=date.today())

                with col_i2:
                    member_opts = {f"#{m['member_id']} - {m['full_name']} ({m['department']})": m["member_id"] for m in members_active}
                    selected_mem_label = st.selectbox("Select Patron *", options=list(member_opts.keys()))
                    chosen_member_id = member_opts[selected_mem_label]

                    computed_due = issue_d + timedelta(days=LOAN_PERIOD_DAYS)
                    st.caption(f"Standard loan duration: **{LOAN_PERIOD_DAYS} days** | Due date: **`{computed_due.strftime('%Y-%m-%d')}`**")

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                col_ib1, col_ib2 = st.columns([1, 1])
                with col_ib1:
                    submit_issue = st.form_submit_button("Issue Book", type="primary", use_container_width=True)

                if submit_issue:
                    success, msg = database.issue_book(
                        book_id=chosen_book_id,
                        member_id=chosen_member_id,
                        issue_date_str=issue_d.strftime("%Y-%m-%d"),
                        due_date_str=computed_due.strftime("%Y-%m-%d")
                    )
                    if success:
                        st.success(msg)
                        st.session_state["transactions_active_tab"] = "Active Loans"
                        st.rerun()
                    else:
                        st.error(msg)

    # =========================================================
    # TAB 2: RETURN BOOK
    # =========================================================
    elif active_view == "Return Book":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("""
            <div style="font-weight: 600; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Process Book Return / Check-In
            </div>
        """, unsafe_allow_html=True)

        active_loans = database.fetch_all("""
            SELECT 
                t.issue_id,
                t.book_id,
                b.title,
                t.member_id,
                m.full_name,
                t.issue_date,
                t.due_date
            FROM Transactions t
            JOIN Books b ON t.book_id = b.book_id
            JOIN Members m ON t.member_id = m.member_id
            WHERE t.return_date IS NULL
            ORDER BY t.due_date ASC
        """)

        if not active_loans:
            st.success("All volumes are currently checked in. Zero active loans.")
        else:
            today_date = date.today()
            loan_opts = {}
            for l in active_loans:
                due_dt = datetime.strptime(l["due_date"], "%Y-%m-%d").date()
                overdue_flag = f" [OVERDUE by {(today_date - due_dt).days}d]" if today_date > due_dt else ""
                label = f"#{l['issue_id']} - '{l['title']}' borrowed by {l['full_name']} (Due: {l['due_date']}){overdue_flag}"
                loan_opts[label] = l

            selected_loan_label = st.selectbox("Select Active Borrowing Record to Check In", options=list(loan_opts.keys()))
            chosen_loan = loan_opts[selected_loan_label]

            with st.form("return_book_form"):
                col_r1, col_r2 = st.columns(2)
                with col_r1:
                    ret_date = st.date_input("Return Date", value=today_date)

                with col_r2:
                    due_dt = datetime.strptime(chosen_loan["due_date"], "%Y-%m-%d").date()
                    diff = (ret_date - due_dt).days
                    if diff > 0:
                        st.warning(f"Returned {diff} day(s) past schedule.")
                    else:
                        st.success("On-time check-in within loan window.")

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                col_rb1, col_rb2 = st.columns([1, 1])
                with col_rb1:
                    submit_return = st.form_submit_button("Complete Check-in", type="primary", use_container_width=True)

                if submit_return:
                    success, msg = database.return_book(
                        issue_id=chosen_loan["issue_id"],
                        return_date_str=ret_date.strftime("%Y-%m-%d")
                    )
                    if success:
                        st.success(msg)
                        st.session_state["transactions_active_tab"] = "Active Loans"
                        st.rerun()
                    else:
                        st.error(msg)

    # =========================================================
    # TAB 3: CURRENTLY ISSUED (Active Loans)
    # =========================================================
    elif active_view == "Active Loans":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        active_df = database.get_transactions_df(filter_type="Currently Issued")

        col_a1, col_a2 = st.columns([3, 1])
        with col_a1:
            st.caption(f"Active loans in circulation: **{len(active_df)}** (Numbered sequentially)")
        with col_a2:
            if st.button("Refresh Loans", key="btn_ref_active", use_container_width=True):
                st.toast("Active loan records reloaded.")
                st.rerun()

        if not active_df.empty:
            display_active = active_df[["issue_id", "book_title", "category", "member_name", "department", "issue_date", "due_date", "status"]]
            display_active_numbered = add_serial_number(display_active)

            st.dataframe(
                display_active_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "issue_id": st.column_config.NumberColumn("Issue ID", width="small"),
                    "book_title": st.column_config.TextColumn("Book Title", width="large"),
                    "category": st.column_config.TextColumn("Category", width="small"),
                    "member_name": st.column_config.TextColumn("Patron Name", width="medium"),
                    "department": st.column_config.TextColumn("Department", width="medium"),
                    "issue_date": st.column_config.DateColumn("Issue Date", width="small"),
                    "due_date": st.column_config.DateColumn("Due Date", width="small"),
                    "status": st.column_config.TextColumn("Status", width="small"),
                }
            )

            col_dx1, col_dx2 = st.columns([1.5, 4])
            with col_dx1:
                csv_active = display_active_numbered.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Export Active Loans CSV",
                    data=csv_active,
                    file_name="library_active_loans.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.info("No active loans recorded.")

    # =========================================================
    # TAB 4: OVERDUE LOANS
    # =========================================================
    elif active_view == "Overdue Loans":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        overdue_df = database.query_df("SELECT * FROM v_overdue_books")

        if not overdue_df.empty:
            st.markdown(f"""
                <div style="background: rgba(245, 158, 11, 0.10); border-left: 3px solid #D97706; padding: 0.85rem 1.1rem; border-radius: 8px; margin-bottom: 1rem; color: #1E293B; font-size: 0.9rem;">
                    <b>{len(overdue_df)}</b> overdue books require circulation action. Books past their due date.
                </div>
            """, unsafe_allow_html=True)

            display_overdue = overdue_df[["issue_id", "book_title", "book_category", "member_name", "member_dept", "member_email", "issue_date", "due_date", "overdue_days"]]
            display_overdue_numbered = add_serial_number(display_overdue)

            st.dataframe(
                display_overdue_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "issue_id": st.column_config.NumberColumn("Issue ID", width="small"),
                    "book_title": st.column_config.TextColumn("Book Title", width="large"),
                    "book_category": st.column_config.TextColumn("Category", width="small"),
                    "member_name": st.column_config.TextColumn("Patron Name", width="medium"),
                    "member_dept": st.column_config.TextColumn("Department", width="medium"),
                    "member_email": st.column_config.TextColumn("Email", width="medium"),
                    "issue_date": st.column_config.DateColumn("Issue Date", width="small"),
                    "due_date": st.column_config.DateColumn("Due Date", width="small"),
                    "overdue_days": st.column_config.NumberColumn("Days Overdue", format="%d days", width="small")
                }
            )

            col_ox1, col_ox2 = st.columns([1.5, 4])
            with col_ox1:
                csv_overdue = display_overdue_numbered.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Export Overdue Action List CSV",
                    data=csv_overdue,
                    file_name="overdue_loans_report.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.success("No overdue volumes currently. All loans are in good standing.")

    # =========================================================
    # TAB 5: CIRCULATION HISTORY
    # =========================================================
    elif active_view == "Circulation History":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        all_trans_df = database.get_transactions_df(filter_type="All")

        col_f1, col_f2, col_f3 = st.columns([2.5, 1.2, 0.8])
        with col_f1:
            search_tx = st.text_input("Filter transaction history", placeholder="Search by book title or patron name...", label_visibility="collapsed")
        with col_f2:
            st.caption(f"Total recorded transactions: **{len(all_trans_df)}**")
        with col_f3:
            if st.button("Refresh History", key="btn_ref_hist", use_container_width=True):
                st.toast("History reloaded.")
                st.rerun()

        if not all_trans_df.empty:
            if search_tx:
                filtered_tx = all_trans_df[
                    all_trans_df["book_title"].str.contains(search_tx, case=False, na=False) |
                    all_trans_df["member_name"].str.contains(search_tx, case=False, na=False) |
                    all_trans_df["status"].str.contains(search_tx, case=False, na=False)
                ]
            else:
                filtered_tx = all_trans_df

            display_tx = filtered_tx[["issue_id", "book_title", "member_name", "department", "issue_date", "due_date", "return_date", "status", "overdue_days"]]
            display_tx_numbered = add_serial_number(display_tx)

            st.dataframe(
                display_tx_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "issue_id": st.column_config.NumberColumn("Issue ID", width="small"),
                    "book_title": st.column_config.TextColumn("Book Title", width="large"),
                    "member_name": st.column_config.TextColumn("Patron Name", width="medium"),
                    "department": st.column_config.TextColumn("Department", width="medium"),
                    "issue_date": st.column_config.DateColumn("Issue Date", width="small"),
                    "due_date": st.column_config.DateColumn("Due Date", width="small"),
                    "return_date": st.column_config.TextColumn("Return Date", width="small"),
                    "status": st.column_config.TextColumn("Status", width="small"),
                    "overdue_days": st.column_config.NumberColumn("Overdue Days", format="%d days", width="small")
                }
            )

            col_hx1, col_hx2 = st.columns([1.5, 4])
            with col_hx1:
                csv_tx = display_tx_numbered.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Export History CSV",
                    data=csv_tx,
                    file_name="library_transactions_history.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.info("No transaction history available.")
