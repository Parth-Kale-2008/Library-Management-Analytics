"""
Members Management View - Library Management Analytics System.
Clean member directory, search, department filters, patron lifecycle management,
and sequential row numbering (S.No.).
"""

import streamlit as st
import pandas as pd
from datetime import date
import database
from utils.ui_components import render_header, add_serial_number
from config import DEPARTMENTS, ROLE_ADMIN


def show():
    user = st.session_state.get("user", {})
    is_admin = user.get("role") == ROLE_ADMIN

    render_header(
        title="Member Directory",
        subtitle="Manage student, faculty, and researcher memberships."
    )

    tab_options = ["Directory Roster", "Register Member", "Update Details", "Remove Member"]
    target_tab = st.session_state.pop("members_target_tab", None)
    if "members_active_tab" not in st.session_state:
        st.session_state["members_active_tab"] = "Directory Roster"
    if target_tab in tab_options:
        st.session_state["members_active_tab"] = target_tab

    chosen_tab = st.segmented_control(
        "Member Views",
        options=tab_options,
        default=st.session_state["members_active_tab"],
        label_visibility="collapsed",
        key="members_view_segmented"
    )
    if chosen_tab:
        st.session_state["members_active_tab"] = chosen_tab

    active_view = st.session_state["members_active_tab"]

    # =========================================================
    # TAB 1: BROWSE & SEARCH MEMBERS
    # =========================================================
    if active_view == "Directory Roster":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        col_m1, col_m2, col_m3, col_m4, col_m5 = st.columns([2.2, 1.3, 1.1, 0.7, 0.7])

        with col_m1:
            search_query = st.text_input("Search member", placeholder="Search by name, email, phone...", label_visibility="collapsed")

        with col_m2:
            dept_opts = ["All Departments"] + DEPARTMENTS
            selected_dept = st.selectbox("Department", options=dept_opts, label_visibility="collapsed")

        with col_m3:
            status_opts = ["All Statuses", "Active", "Suspended", "Inactive"]
            selected_status = st.selectbox("Status", options=status_opts, label_visibility="collapsed")

        with col_m4:
            if st.button("Refresh", key="refresh_members_btn", use_container_width=True):
                st.toast("Member roster reloaded.")
                st.rerun()

        with col_m5:
            if st.button("Register", key="switch_add_member_btn", use_container_width=True):
                st.session_state["members_active_tab"] = "Register Member"
                st.rerun()

        members_df = database.get_all_members(
            search=search_query if search_query else None,
            department=selected_dept if selected_dept != "All Departments" else None,
            status=selected_status if selected_status != "All Statuses" else None
        )

        st.caption(f"Showing **{len(members_df)}** registered patrons (Numbered sequentially)")

        if not members_df.empty:
            members_df_numbered = add_serial_number(members_df)

            st.dataframe(
                members_df_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "member_id": st.column_config.NumberColumn("Member ID", width="small"),
                    "full_name": st.column_config.TextColumn("Full Name", width="medium"),
                    "email": st.column_config.TextColumn("Email", width="medium"),
                    "phone": st.column_config.TextColumn("Phone", width="small"),
                    "department": st.column_config.TextColumn("Department", width="large"),
                    "membership_date": st.column_config.DateColumn("Joined", width="small"),
                    "status": st.column_config.TextColumn("Status", width="small"),
                    "total_borrows": st.column_config.NumberColumn("Lifetime Loans", width="small"),
                    "active_loans": st.column_config.NumberColumn("Active Loans", width="small"),
                }
            )

            col_mx1, col_mx2 = st.columns([1.5, 4])
            with col_mx1:
                csv_data = members_df_numbered.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Export Directory CSV",
                    data=csv_data,
                    file_name="library_members_roster.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.info("No members match the current search filters.")

    # =========================================================
    # TAB 2: REGISTER NEW MEMBER
    # =========================================================
    elif active_view == "Register Member":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("""
            <div style="font-weight: 600; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Register New Patron Account
            </div>
        """, unsafe_allow_html=True)

        with st.form("add_member_form", clear_on_submit=True):
            col_f1, col_f2 = st.columns(2)

            with col_f1:
                name = st.text_input("Full Name *", placeholder="e.g. Maya Lin")
                email = st.text_input("College Email *", placeholder="e.g. maya.lin@college.edu")
                phone = st.text_input("Phone Number *", placeholder="e.g. 9811223344")

            with col_f2:
                dept = st.selectbox("Academic Department *", options=DEPARTMENTS)
                mem_date = st.date_input("Joining Date *", value=date.today())
                status = st.selectbox("Membership Status", options=["Active", "Suspended", "Inactive"], index=0)

            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            col_fb1, col_fb2 = st.columns([1, 1])
            with col_fb1:
                submit_mem = st.form_submit_button("Register Patron", type="primary", use_container_width=True)

            if submit_mem:
                if not name.strip() or not email.strip() or not phone.strip():
                    st.error("Please fill in all mandatory fields marked with *.")
                else:
                    success, msg = database.add_member(
                        full_name=name,
                        email=email,
                        phone=phone,
                        department=dept,
                        membership_date=mem_date.strftime("%Y-%m-%d"),
                        status=status
                    )
                    if success:
                        st.success(msg)
                        st.session_state["members_active_tab"] = "Directory Roster"
                        st.rerun()
                    else:
                        st.error(msg)

    # =========================================================
    # TAB 3: UPDATE MEMBER
    # =========================================================
    elif active_view == "Update Details":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        all_members_raw = database.fetch_all("SELECT member_id, full_name, email, phone, department, status FROM Members ORDER BY full_name ASC")

        if not all_members_raw:
            st.info("No members found in directory.")
        else:
            mem_choices = {f"#{m['member_id']} - {m['full_name']} ({m['email']})": m for m in all_members_raw}
            chosen_mem_label = st.selectbox("Select Member to Update", options=list(mem_choices.keys()), key="edit_mem_sel")
            mem_to_edit = mem_choices[chosen_mem_label]

            with st.form("edit_member_form"):
                col_u1, col_u2 = st.columns(2)
                with col_u1:
                    u_name = st.text_input("Full Name", value=mem_to_edit["full_name"])
                    u_email = st.text_input("Email", value=mem_to_edit["email"])
                    u_phone = st.text_input("Phone", value=mem_to_edit["phone"])

                with col_u2:
                    dept_idx = DEPARTMENTS.index(mem_to_edit["department"]) if mem_to_edit["department"] in DEPARTMENTS else 0
                    u_dept = st.selectbox("Department", options=DEPARTMENTS, index=dept_idx)
                    status_list = ["Active", "Suspended", "Inactive"]
                    stat_idx = status_list.index(mem_to_edit["status"]) if mem_to_edit["status"] in status_list else 0
                    u_status = st.selectbox("Status", options=status_list, index=stat_idx)

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                col_ub1, col_ub2 = st.columns([1, 1])
                with col_ub1:
                    submit_u = st.form_submit_button("Update Patron Record", type="primary", use_container_width=True)

                if submit_u:
                    success, msg = database.update_member(
                        member_id=mem_to_edit["member_id"],
                        full_name=u_name,
                        email=u_email,
                        phone=u_phone,
                        department=u_dept,
                        status=u_status
                    )
                    if success:
                        st.success(msg)
                        st.session_state["members_active_tab"] = "Directory Roster"
                        st.rerun()
                    else:
                        st.error(msg)

    # =========================================================
    # TAB 4: DELETE MEMBER
    # =========================================================
    elif active_view == "Remove Member":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        if not is_admin:
            st.warning("Member deletion is restricted to Administrators.")

        all_members_raw = database.fetch_all("SELECT member_id, full_name, email, status FROM Members ORDER BY full_name ASC")
        if not all_members_raw:
            st.info("No members found.")
        else:
            del_m_choices = {f"#{m['member_id']} - {m['full_name']} ({m['email']})": m for m in all_members_raw}
            chosen_del_m = st.selectbox("Select Member to Remove", options=list(del_m_choices.keys()), key="del_m_select")
            member_del = del_m_choices[chosen_del_m]

            act_res = database.fetch_one("SELECT COUNT(*) AS active_loans FROM Transactions WHERE member_id = ? AND return_date IS NULL", (member_del["member_id"],))
            active_loans = act_res["active_loans"] if act_res else 0

            st.markdown(f"""
                <div style="background: rgba(186, 60, 42, 0.08); border: 1px solid rgba(186, 60, 42, 0.25); padding: 1.1rem; border-radius: 12px; margin: 1rem 0;">
                    <div style="font-weight: 600; color: #BA3C2A; margin-bottom: 0.25rem;">Confirm Patron Removal</div>
                    <div style="color: #292D2C; font-size: 0.92rem;">Permanently remove member <b>{member_del['full_name']}</b> (Member ID: {member_del['member_id']})?</div>
                    <div style="color: #77736D; font-size: 0.82rem; margin-top: 0.25rem;">Active Unreturned Books: <b>{active_loans}</b>. (Deletion is safely blocked if active loans remain outstanding).</div>
                </div>
            """, unsafe_allow_html=True)

            confirm_m = st.checkbox(f"I confirm deletion of member #{member_del['member_id']}", key="chk_del_member")
            col_dmb1, col_dmb2 = st.columns([1, 3])
            with col_dmb1:
                if st.button("Delete Member", type="primary", disabled=not confirm_m or not is_admin, key="btn_exec_del_member", use_container_width=True):
                    success, msg = database.delete_member(member_del["member_id"])
                    if success:
                        st.success(msg)
                        st.session_state["members_active_tab"] = "Directory Roster"
                        st.rerun()
                    else:
                        st.error(msg)
