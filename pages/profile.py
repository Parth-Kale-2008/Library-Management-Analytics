"""
User Profile Management View - Library Management Analytics System.
Modern glassmorphic profile card, credential management, and Admin role governance.
"""

import streamlit as st
import database
import auth
from utils.ui_components import render_header, add_serial_number, get_svg_icon
from config import ROLE_ADMIN, ROLE_LIBRARIAN, DEFAULT_AVATARS


def show():
    user = st.session_state.get("user", {})
    user_id = user.get("user_id")

    # Refresh user info from database
    current_user_data = database.fetch_one("SELECT * FROM Users WHERE user_id = ?", (user_id,))
    if current_user_data:
        user.update(current_user_data)
        st.session_state["user"] = user

    is_admin = user.get("role") == ROLE_ADMIN

    render_header(
        title="Account Profile",
        subtitle="Manage credentials, avatar preferences, and administrative privileges.",
        badge=f"Role: {user.get('role', 'User')}"
    )

    tab_profile, tab_password, tab_admin = st.tabs([
        "Profile Details",
        "Change Password",
        "User Governance"
    ])

    # =========================================================
    # TAB 1: PROFILE DETAILS
    # =========================================================
    with tab_profile:
        col_card, col_form = st.columns([1, 1.8])

        with col_card:
            initials = "".join([part[0].upper() for part in (user.get('full_name') or 'User').split()[:2]]) or "U"
            avatar_title = user.get('avatar', 'Scholar')
            # Strip any legacy emoji from avatar string
            avatar_clean = "".join([c for c in avatar_title if ord(c) < 127]).strip() or "Scholar"
            st.markdown(f"""
                <div style="background: #FFFFFF; border: 1px solid #E9DED0; border-radius: 14px; padding: 2rem; text-align: center; box-shadow: 0 4px 16px rgba(51, 65, 85, 0.04);">
                    <div style="width: 72px; height: 72px; margin: 0 auto 0.75rem auto; background: #477F7A; color: #FFFFFF; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: 700; border: 2px solid #E9DED0;">{initials}</div>
                    <div style="font-size: 1.25rem; font-weight: 700; color: #292D2C; margin-bottom: 0.15rem;">{user.get('full_name')}</div>
                    <div style="color: #77736D; font-size: 0.88rem; margin-bottom: 0.85rem;">@{user.get('username')} &bull; {avatar_clean}</div>
                    <span class="badge-pill badge-teal">{user.get('role')}</span>
                    <hr style="border: 0; border-top: 1px solid #E9DED0; margin: 1.25rem 0;" />
                    <div style="text-align: left; font-size: 0.82rem; color: #77736D; line-height: 1.8;">
                        <div><b>Email:</b> {user.get('email')}</div>
                        <div><b>Member Since:</b> {str(user.get('created_at'))[:10]}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

        with col_form:
            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            with st.form("edit_profile_form"):
                new_name = st.text_input("Full Name", value=user.get("full_name", ""))
                new_email = st.text_input("Email Address", value=user.get("email", ""))

                current_avatar = user.get("avatar", DEFAULT_AVATARS[0])
                avatar_idx = DEFAULT_AVATARS.index(current_avatar) if current_avatar in DEFAULT_AVATARS else 0
                new_avatar = st.selectbox("Profile Avatar", options=DEFAULT_AVATARS, index=avatar_idx)

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                submit_profile = st.form_submit_button("Save Profile Updates", type="primary", use_container_width=True)

                if submit_profile:
                    success, msg = auth.update_profile(
                        user_id=user["user_id"],
                        full_name=new_name,
                        email=new_email,
                        avatar=new_avatar
                    )
                    if success:
                        st.session_state["user"]["full_name"] = new_name
                        st.session_state["user"]["email"] = new_email
                        st.session_state["user"]["avatar"] = new_avatar
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    # =========================================================
    # TAB 2: CHANGE PASSWORD
    # =========================================================
    with tab_password:
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        st.caption("Password must contain at least 6 characters.")

        with st.form("change_pwd_form"):
            old_pwd = st.text_input("Current Password", type="password")
            new_pwd = st.text_input("New Password", type="password")
            confirm_pwd = st.text_input("Confirm New Password", type="password")

            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            submit_pwd = st.form_submit_button("Update Password", type="primary", use_container_width=True)

            if submit_pwd:
                if not old_pwd or not new_pwd:
                    st.error("Please fill in all password fields.")
                elif new_pwd != confirm_pwd:
                    st.error("New password and confirmation do not match.")
                else:
                    success, msg = auth.change_password(
                        user_id=user["user_id"],
                        old_password=old_pwd,
                        new_password=new_pwd
                    )
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)

    # =========================================================
    # TAB 3: ADMIN USER MANAGEMENT (Role governance)
    # =========================================================
    with tab_admin:
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        if not is_admin:
            st.warning("User role governance is restricted to Administrators.")
        else:
            users_df = database.query_df("SELECT user_id, username, email, full_name, role, created_at FROM Users ORDER BY user_id ASC")
            users_df_numbered = add_serial_number(users_df)
            st.dataframe(
                users_df_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "user_id": st.column_config.NumberColumn("User ID", width="small")
                }
            )

            st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)
            all_users = database.fetch_all("SELECT user_id, username, role FROM Users WHERE user_id != ?", (user["user_id"],))

            if all_users:
                col_u1, col_u2, col_u3 = st.columns([2, 1.5, 1])
                user_choices = {f"#{u['user_id']} - @{u['username']} ({u['role']})": u for u in all_users}
                with col_u1:
                    chosen_user_label = st.selectbox("Select User", options=list(user_choices.keys()))
                    target_user = user_choices[chosen_user_label]

                with col_u2:
                    new_role = st.selectbox("Assign Role", options=[ROLE_ADMIN, ROLE_LIBRARIAN], key="role_sel")

                with col_u3:
                    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
                    if st.button("Apply Role", use_container_width=True):
                        success, msg = auth.update_user_role(user["user_id"], target_user["user_id"], new_role)
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
            else:
                st.info("No other user accounts found.")
