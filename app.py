"""
Library Management Analytics System
Main Application Entrypoint.
Redesigned with Warm Ivory & Soft Cream palette, Muted Terracotta accents,
top horizontal navigation bar, glassmorphism, and minimal SaaS aesthetics.
"""

import streamlit as st

# Configure page settings
st.set_page_config(
    page_title="Library Analytics",
    layout="wide",
    initial_sidebar_state="collapsed"
)

import database
import auth
from utils.ui_components import inject_custom_css

# Import configuration safely
try:
    from config import APP_TITLE, APP_SUBTITLE, COLLEGE_NAME, ROLE_ADMIN, ROLE_LIBRARIAN, NAV_ITEMS
except ImportError:
    import config
    import importlib
    importlib.reload(config)
    APP_TITLE = getattr(config, "APP_TITLE", "Library Management Analytics")
    APP_SUBTITLE = getattr(config, "APP_SUBTITLE", "Your library activity at a glance.")
    COLLEGE_NAME = getattr(config, "COLLEGE_NAME", "Apex Institute of Technology & Science")
    ROLE_ADMIN = getattr(config, "ROLE_ADMIN", "Admin")
    ROLE_LIBRARIAN = getattr(config, "ROLE_LIBRARIAN", "Librarian")
    NAV_ITEMS = getattr(config, "NAV_ITEMS", [
        "Dashboard", "Books", "Members", "Transactions", "Analytics", "ETL", "Profile"
    ])

# Import page modules
from pages import dashboard, books, members, transactions, analytics, etl, profile, about

# Inject custom modern theme styles
inject_custom_css()

# Ensure Database and Default Users are initialized
database.init_db()
auth.seed_default_users()

# Initialize Session State
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "user" not in st.session_state:
    st.session_state["user"] = None
if "auth_mode" not in st.session_state:
    st.session_state["auth_mode"] = "login"
if "nav_selection" not in st.session_state:
    st.session_state["nav_selection"] = "Dashboard"
if "show_about_modal" not in st.session_state:
    st.session_state["show_about_modal"] = False


# =============================================================
# REDESIGNED LOGIN & AUTHENTICATION PORTAL (MINIMAL & GLASSMORPHIC)
# =============================================================
def render_auth_portal():
    st.markdown("<div style='height: 2.5rem;'></div>", unsafe_allow_html=True)
    col_l, col_center, col_r = st.columns([1, 1.35, 1])

    with col_center:
        st.markdown(f"""
            <div style="text-align: center; margin-bottom: 1.8rem;">
                <div style="width: 48px; height: 48px; margin: 0 auto 0.75rem auto; background: rgba(71, 127, 122, 0.12); border-radius: 12px; display: flex; align-items: center; justify-content: center; border: 1px solid rgba(71, 127, 122, 0.25);">
                    <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#477F7A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1-2.5-2.5Z"/><path d="M6 6h10"/><path d="M6 10h10"/></svg>
                </div>
                <h2 style="color: #292D2C; font-size: 1.8rem; font-weight: 700; margin: 0; letter-spacing: -0.02em;">Library Analytics</h2>
                <p style="color: #77736D; font-size: 0.92rem; margin-top: 0.25rem;">{COLLEGE_NAME}</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("""
            <div style="background: rgba(255, 255, 255, 0.72); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.85); border-top: 1px solid rgba(255, 255, 255, 0.95); border-radius: 20px; padding: 2rem 2.2rem; box-shadow: 0 10px 30px rgba(41, 44, 43, 0.05);">
        """, unsafe_allow_html=True)

        tab_login, tab_signup, tab_forgot = st.tabs(["Sign In", "Create Account", "Forgot Password"])

        # -----------------------------------------------------
        # 1. SIGN IN TAB
        # -----------------------------------------------------
        with tab_login:
            st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)
            with st.form("login_form"):
                login_user = st.text_input("Username or Email", placeholder="e.g. admin or librarian@college.edu")
                show_pwd = st.checkbox("Show password", key="chk_show_login_pwd")
                pwd_type = "text" if show_pwd else "password"
                login_pwd = st.text_input("Password", type=pwd_type, placeholder="Enter password")

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                login_btn = st.form_submit_button("Sign In", type="primary", use_container_width=True)

                if login_btn:
                    if not login_user.strip() or not login_pwd:
                        st.error("Please enter your credentials.")
                    else:
                        user_obj = auth.authenticate_user(login_user, login_pwd)
                        if user_obj:
                            st.session_state["authenticated"] = True
                            st.session_state["user"] = user_obj
                            st.session_state["nav_selection"] = "Dashboard"
                            st.rerun()
                        else:
                            st.error("Invalid username/email or password.")

            st.markdown("""
                <div style="background: rgba(234, 226, 214, 0.55); border-radius: 10px; padding: 0.65rem 0.85rem; font-size: 0.78rem; color: #77736D; margin-top: 1.2rem; border: 1px solid rgba(41, 44, 43, 0.05);">
                    <b style="color: #292C2B;">Demo Credentials:</b><br>
                    • Admin: <code>admin</code> / <code>Admin@123</code><br>
                    • Librarian: <code>librarian</code> / <code>Lib@123</code>
                </div>
            """, unsafe_allow_html=True)

        # -----------------------------------------------------
        # 2. SIGN UP TAB
        # -----------------------------------------------------
        with tab_signup:
            st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)
            with st.form("signup_form"):
                su_fullname = st.text_input("Full Name", placeholder="e.g. Eleanor Vance")
                su_username = st.text_input("Username", placeholder="e.g. evance")
                su_email = st.text_input("College Email", placeholder="e.g. evance@college.edu")
                su_role = st.selectbox("Role", options=[ROLE_LIBRARIAN, ROLE_ADMIN])
                
                show_reg_pwd = st.checkbox("Show password", key="chk_show_reg_pwd")
                reg_pwd_type = "text" if show_reg_pwd else "password"
                su_pwd = st.text_input("Password (min 6 chars)", type=reg_pwd_type)

                su_sec_q = st.selectbox("Security Recovery Question", options=[
                    "What is your favorite book?",
                    "What was the name of your first school?",
                    "What city were you born in?"
                ])
                su_sec_a = st.text_input("Security Answer", placeholder="Your recovery answer")

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                su_btn = st.form_submit_button("Register Account", type="primary", use_container_width=True)

                if su_btn:
                    success, msg = auth.register_user(
                        username=su_username,
                        email=su_email,
                        password=su_pwd,
                        role=su_role,
                        full_name=su_fullname,
                        security_question=su_sec_q,
                        security_answer=su_sec_a
                    )
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)

        # -----------------------------------------------------
        # 3. FORGOT PASSWORD TAB
        # -----------------------------------------------------
        with tab_forgot:
            st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)
            fp_identity = st.text_input("Username or Email", key="fp_ident", placeholder="Enter username or email")

            if fp_identity:
                user_match = auth.get_user_security_question(fp_identity)
                if user_match:
                    matched_uid, sec_question = user_match
                    st.caption(f"Security Question: **{sec_question}**")

                    with st.form("fp_reset_form"):
                        fp_answer = st.text_input("Your Answer", placeholder="Security answer")
                        fp_new_pwd = st.text_input("New Password", type="password")
                        fp_confirm_pwd = st.text_input("Confirm New Password", type="password")

                        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                        fp_submit = st.form_submit_button("Reset Password", type="primary", use_container_width=True)

                        if fp_submit:
                            if not fp_answer or not fp_new_pwd:
                                st.error("Please fill in all fields.")
                            elif fp_new_pwd != fp_confirm_pwd:
                                st.error("Passwords do not match.")
                            else:
                                success, msg = auth.verify_and_reset_password(matched_uid, fp_answer, fp_new_pwd)
                                if success:
                                    st.success(msg)
                                else:
                                    st.error(msg)
                else:
                    st.error("No account matching that username or email was found.")

        st.markdown("</div>", unsafe_allow_html=True)


# =============================================================
# REDESIGNED MAIN WORKSPACE (HORIZONTAL TOP NAVIGATION)
# =============================================================
def render_main_workspace():
    current_user = st.session_state["user"]
    user_name = current_user.get("full_name", "User")
    first_name = user_name.split()[0] if user_name else "User"

    # ---------------------------------------------------------
    # HORIZONTAL TOP NAVIGATION BAR
    # ---------------------------------------------------------
    nav_container = st.container()
    with nav_container:
        st.markdown('<div class="top-nav-wrapper">', unsafe_allow_html=True)
        col_brand, col_nav, col_profile = st.columns([1.8, 5.8, 2.4], vertical_alignment="center")

        with col_brand:
            st.markdown(f"""
                <div style="display: flex; align-items: center; gap: 0.65rem; cursor: pointer;">
                    <div style="width: 36px; height: 36px; background: rgba(71, 127, 122, 0.12); border-radius: 9px; display: flex; align-items: center; justify-content: center; border: 1px solid rgba(71, 127, 122, 0.2);">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#477F7A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1-2.5-2.5Z"/><path d="M6 6h10"/><path d="M6 10h10"/></svg>
                    </div>
                    <div>
                        <div style="font-weight: 700; color: #292D2C; font-size: 1.02rem; line-height: 1.15; letter-spacing: -0.02em;">Library Analytics</div>
                        <div style="font-size: 0.72rem; color: #77736D;">Apex Institute</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

        with col_nav:
            # Segmented horizontal pills
            default_idx = NAV_ITEMS.index(st.session_state["nav_selection"]) if st.session_state["nav_selection"] in NAV_ITEMS else 0
            chosen_tab = st.segmented_control(
                "Navigation",
                options=NAV_ITEMS,
                default=NAV_ITEMS[default_idx],
                label_visibility="collapsed",
                key="top_segmented_nav"
            )
            if chosen_tab and chosen_tab != st.session_state["nav_selection"]:
                st.session_state["nav_selection"] = chosen_tab
                st.rerun()

        with col_profile:
            p_col1, p_col2 = st.columns([2.8, 1.2], vertical_alignment="center")
            with p_col1:
                st.markdown(f"""
                    <div style="text-align: right; line-height: 1.2; overflow: hidden;">
                        <span style="font-weight: 600; font-size: 0.85rem; color: #292D2C; white-space: nowrap;">{first_name}</span><br>
                        <span class="badge-pill badge-teal" style="font-size: 0.68rem; padding: 0.1rem 0.45rem;">{current_user.get('role')}</span>
                    </div>
                """, unsafe_allow_html=True)
            with p_col2:
                if st.button("Logout", key="btn_quick_logout", help="Sign out of account", use_container_width=True):
                    st.session_state["authenticated"] = False
                    st.session_state["user"] = None
                    st.session_state["nav_selection"] = "Dashboard"
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # ---------------------------------------------------------
    # MAIN CONTENT ROUTER
    # ---------------------------------------------------------
    active_nav = st.session_state.get("nav_selection", "Dashboard")

    if active_nav == "Dashboard":
        dashboard.show()
    elif active_nav == "Books":
        books.show()
    elif active_nav == "Members":
        members.show()
    elif active_nav == "Transactions":
        transactions.show()
    elif active_nav == "Analytics":
        analytics.show()
    elif active_nav == "ETL":
        etl.show()
    elif active_nav == "Profile":
        profile.show()

    # ---------------------------------------------------------
    # ELEGANT MINIMAL FOOTER & ABOUT LINK
    # ---------------------------------------------------------
    st.markdown("""
        <div class="saas-footer">
            <div>
                © 2026 <b>Library Management Analytics System</b> • Built for Academic Excellence
            </div>
            <div>
                <span>SQLite Engine • Python 3.13 • Streamlit SaaS UI</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # About Project expandable in the footer
    with st.expander("About Project & Architecture Documentation", expanded=False):
        about.show()


# =============================================================
# ROOT EXECUTION CONTROLLER
# =============================================================
if __name__ == "__main__":
    if st.session_state.get("authenticated", False):
        render_main_workspace()
    else:
        render_auth_portal()
